#!/usr/bin/env python3
"""Write a list of components (SBOM) as SPDX 2.3.

  sbom.py browser SRC OUT   what is built into headless_shell. SRC is a checkout that gn has configured in out/release.
  sbom.py go OUT            the Go package and the command. Needs Go.

Chromium's own tools/licenses/licenses.py writes SPDX too, but without versions. The versions come from its README.chromium
files and from DEPS.
"""
import datetime, hashlib, json, os, re, subprocess, sys, uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
REPO = "https://github.com/zipreport/zchromium"
# Names of licences in README.chromium that SPDX has too. The others get a LicenseRef.
SPDX = """Apache-2.0 MIT BSD-2-Clause BSD-3-Clause BSD-Source-Code Unicode-3.0 Unicode-DFS-2015 Unicode-TOU MPL-1.1 MPL-2.0 ISC Zlib
NCSA BSL-1.0 SunPro FTL HPND-sell-variant MIT-Modern-Variant MIT-0 LGPL-2.0 LGPL-2.1 CC-BY-3.0 CC-BY-4.0 FSFAP Unlicense ICU NAIST-2003
IJG SGI-B-2.0 X11 blessing dtoa Libpng libpng-2.0""".split()
SPDX = {name.lower(): name for name in SPDX} | {"apache-with-llvm-exception": "Apache-2.0 WITH LLVM-exception"}


def git(*args):
    r = subprocess.run(["git", "-c", "safe.directory=*", "-C", HERE, *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


class Document:
    def __init__(self, name, version, comment):
        self.ids, self.refs = {}, set()
        when = datetime.datetime.fromtimestamp(int(os.environ.get("SOURCE_DATE_EPOCH", datetime.datetime.now().timestamp())), datetime.timezone.utc)
        self.doc = {
            "spdxVersion": "SPDX-2.3", "dataLicense": "CC0-1.0", "SPDXID": "SPDXRef-DOCUMENT", "name": f"{name}-{version}",
            "creationInfo": {"created": when.strftime("%Y-%m-%dT%H:%M:%SZ"), "creators": ["Organization: The zchromium Authors", "Tool: zchromium-sbom.py"]},
            "comment": comment, "packages": [], "relationships": [],
        }
        commit = git("rev-parse", "HEAD")
        self.root = self.add(name, version, "BSD-3-Clause", REPO, f"git+{REPO}@{commit}" if commit else None)
        self.relate("SPDXRef-DOCUMENT", "DESCRIBES", self.root)

    def id(self, name):
        base = "SPDXRef-" + (re.sub(r"[^A-Za-z0-9.]+", "-", name).strip("-") or "x")
        n = self.ids[base.lower()] = self.ids.get(base.lower(), 0) + 1
        return base if n == 1 else f"{base}--{n}"

    def licence(self, names):
        out = []
        for n in filter(None, (n.strip() for n in names.split(","))):
            known = SPDX.get(n.lower())
            if not known:
                known = n if n.startswith("LicenseRef-") else "LicenseRef-" + re.sub(r"[^A-Za-z0-9.-]+", "-", n)
                self.refs.add(known)
            out.append(known)
        return " AND ".join(dict.fromkeys(out)) or "NOASSERTION"

    def add(self, name, version, licence, home=None, source=None, refs=(), comment=None):
        p = {"SPDXID": self.id(name), "name": name, "downloadLocation": source or "NOASSERTION", "filesAnalyzed": False,
             "licenseConcluded": "NOASSERTION", "licenseDeclared": self.licence(licence), "copyrightText": "NOASSERTION"}
        if version: p["versionInfo"] = version
        if home and re.match(r"https?://\S+$", home): p["homepage"] = home
        if comment: p["comment"] = comment
        if refs: p["externalRefs"] = [{"referenceCategory": "PACKAGE-MANAGER" if kind == "purl" else "SECURITY", "referenceType": kind, "referenceLocator": ref} for kind, ref in refs]
        self.doc["packages"].append(p)
        return p["SPDXID"]

    def relate(self, a, kind, b):
        self.doc["relationships"].append({"spdxElementId": a, "relationshipType": kind, "relatedSpdxElement": b})

    def write(self, out):
        if self.refs:
            self.doc["hasExtractedLicensingInfos"] = [{"licenseId": r, "name": r.removeprefix("LicenseRef-"), "extractedText": "The text is in LICENSES.html of the package."} for r in sorted(self.refs)]
        self.doc["documentNamespace"] = f"{REPO}/spdx/{self.doc['name']}-{uuid.uuid5(uuid.NAMESPACE_URL, json.dumps(self.doc, sort_keys=True))}"
        Path(out).write_text(json.dumps(self.doc, indent=1, ensure_ascii=False) + "\n")
        n = self.doc["packages"]
        print(f"{out}: {len(n)} components, {sum('versionInfo' in p for p in n)} with a version, {sum(bool(p.get('externalRefs')) for p in n)} with an identifier")


def pinned(src):
    """The repositories in DEPS: path without src/ -> (address, revision)."""
    scope = {"Var": lambda name: scope["vars"][name], "Str": str}
    exec((src / "DEPS").read_text(), scope)
    out = {}
    for path, dep in scope["deps"].items():
        url = dep if isinstance(dep, str) else dep.get("url", "")
        url, at, rev = (url or "").format(**scope["vars"]).rpartition("@")
        if at: out[path.removeprefix("src/")] = (url, rev)
    return out


def identifiers(url, version, rev, cpe):
    refs = []
    if not re.fullmatch(r"[A-Za-z0-9._/+-]*", version): version = ""
    if m := re.match(r"https://crates\.io/crates/([^/]+)", url): refs.append(("purl", f"pkg:cargo/{m[1]}@{version}"))
    elif (m := re.match(r"https://www\.npmjs\.com/package/((?:@[^/]+/)?[^/]+)", url)) and version: refs.append(("purl", f"pkg:npm/{m[1].replace('@', '%40')}@{version}"))
    elif (m := re.match(r"https://github\.com/([^/]+)/([^/]+?)(?:\.git)?(?:/|$)", url)) and (rev or version): refs.append(("purl", f"pkg:github/{m[1]}/{m[2]}@{rev or version}".lower()))
    # Without a version it would stand for all of them, and scanners would report every old problem.
    if not re.match(r"cpe:(/|2\.3:)[aho]:[^:]+:[^:]+:[0-9]", cpe): return refs
    if cpe.startswith("cpe:2.3:"): refs.append(("cpe23Type", cpe))
    else: refs.append(("cpe22Type", cpe))
    return refs


def browser(src, out):
    src = Path(src).resolve()
    chromium = (HERE / "CHROMIUM_VERSION").read_text().strip()
    release = re.search(r'const release = Version \+ "(-\d+)"', (HERE / "download.go").read_text())[1]
    os.chdir(src)
    sys.path.insert(0, str(src / "tools/licenses"))
    sys.dont_write_bytecode = True
    import licenses
    deps = pinned(src)
    d = Document("zchromium", chromium + release, "Components built into headless_shell, with the versions that Chromium records. A component with several licences "
                 "lists all of them. Chromium's own version is what its security fixes are published for.")
    main = d.add("Chromium", chromium, "BSD-3-Clause", "https://www.chromium.org", f"git+https://chromium.googlesource.com/chromium/src.git@{chromium}",
                 [("cpe23Type", f"cpe:2.3:a:google:chrome:{chromium}:*:*:*:*:*:*:*"), ("purl", f"pkg:github/chromium/chromium@{chromium}")])
    d.relate(d.root, "CONTAINS", main)

    v8 = ".".join(re.search(rf"#define V8_{k} (\d+)", (src / "v8/include/v8-version.h").read_text())[1] for k in ("MAJOR_VERSION", "MINOR_VERSION", "BUILD_NUMBER", "PATCH_LEVEL"))
    url, rev = deps["v8"]
    d.relate(main, "CONTAINS", d.add("V8", v8, "BSD-3-Clause", "https://v8.dev", f"git+{url}@{rev}"))
    url, rev = deps["third_party/skia"]
    skia = d.add("Skia", rev, "BSD-3-Clause", "https://skia.org", f"git+{url}@{rev}")
    d.relate(main, "CONTAINS", skia)

    dirs = licenses.FindThirdPartyDeps("out/release", "//headless:headless_shell", str(src), None, None, None, exclude_build_tool_deps=True)
    for path in sorted(set(dirs) - {"third_party/skia"}):
        try:
            found, _ = licenses.ParseDir(path, str(src), require_license_file=False, optional_keys=["Version", "Revision", "CPEPrefix"])
        except licenses.LicenseError:
            continue  # A folder without a description: a part of the one above it.
        # The repository of the folder, or the only one inside it, such as dav1d/libdav1d.
        inside = [deps[path]] if path in deps else [v for k, v in deps.items() if k.startswith(path + "/") and "/" not in k[len(path) + 1:]]
        for m in found:
            if m["Shipped"].lower() != "yes": continue
            version, rev, cpe = (m.get(k, "").strip() for k in ("Version", "Revision", "CPEPrefix"))
            if not re.fullmatch(r"[0-9a-f]{7,40}", rev): rev = ""
            if not re.search(r"\d", version): version = ""  # N/A, git, master, DEPS
            source, mirror = None, False  # The revision of a mirror means nothing in the repository of the project itself.
            if not rev and len(inside) == 1 and len(found) == 1:
                url, rev = inside[0]
                source, mirror = f"git+{url}@{rev}", True
            if not source and rev and (g := re.match(r"https://(?:github\.com/[^/]+/[^/]+?|[a-z-]+\.googlesource\.com/.*?)(?=/?$|\.git$|/tree/)", m["URL"])):
                source = f"git+{g[0]}@{rev}"
            d.relate(main, "CONTAINS", d.add(m["Name"], version or rev, m["License"], m["URL"], source, identifiers(m["URL"], version, "" if mirror else rev, cpe), f"In {path}" + (f", revision {rev}" if rev and version else "")))

    d.doc["files"] = []
    for patch in sorted((HERE / "patches").glob("*/*.patch")):
        data, name = patch.read_bytes(), str(patch.relative_to(HERE))
        f = {"SPDXID": d.id(name), "fileName": "./" + name, "fileTypes": ["SOURCE"], "licenseConcluded": "NOASSERTION", "copyrightText": "NOASSERTION",
             "checksums": [{"algorithm": "SHA1", "checksumValue": hashlib.sha1(data).hexdigest()}, {"algorithm": "SHA256", "checksumValue": hashlib.sha256(data).hexdigest()}]}
        d.doc["files"].append(f)
        d.relate(f["SPDXID"], "PATCH_FOR", skia if patch.parent.name == "skia" else main)

    names = {p["name"] for p in d.doc["packages"] if "versionInfo" in p}
    lost = {"Chromium", "V8", "Skia", "ffmpeg", "sqlite", "libxml", "FreeType", "PDFium", "BoringSSL", "ANGLE", "icu", "zlib", "serde"} - names
    if lost or len(names) < 200: sys.exit(f"sbom: components without a version, or not found: {sorted(lost)}; {len(names)} in all")
    d.write(out)


def go(out):
    out = Path(out).resolve()
    listed = subprocess.run(["go", "list", "-buildvcs=false", "-deps", "-f", "{{with .Module}}{{.Path}}\t{{.Version}}\t{{.Dir}}\t{{.Main}}{{end}}", ".", "./cmd/..."], cwd=HERE, capture_output=True, text=True, check=True).stdout
    d = Document("github.com/zipreport/zchromium", git("describe", "--tags", "--match", "v*") or git("rev-parse", "HEAD") or "unknown",
                 "Modules built into the Go package and the command. The browser has a list of its own.")
    for path, version, folder, is_main in sorted({tuple(l.split("\t")) for l in listed.splitlines() if l}):
        if is_main == "true": continue
        text = next((f.read_text() for f in sorted(Path(folder).glob("LICENSE*"))), "")
        licence = "MIT" if "Permission is hereby granted, free of charge" in text else ""
        home = "https://" + path
        d.relate(d.root, "DEPENDS_ON", d.add(path, version, licence, home, f"https://proxy.golang.org/{path}/@v/{version}.zip", [("purl", f"pkg:golang/{path}@{version}")]))
    d.write(out)


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "browser": browser(sys.argv[2], sys.argv[3])
    elif len(sys.argv) == 3 and sys.argv[1] == "go": go(sys.argv[2])
    else: sys.exit(__doc__)
