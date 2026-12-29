// Prints the print tests of web-platform-tests and Blink with one browser, compares each with its
// reference, and compares the results of two browsers.
//
//	print run   -browser BIN [-features A,B] -suite wpt|blink|pagedjs|pagedjs-plain|dir -root DIR -out DIR [-j N]
//	print check -suite wpt|blink -root DIR -out DIR          writes DIR/result.json
//	print features -browser BIN -root ../features -out DIR   our own cases, with the checks in case.json
//	print words OUT_A OUT_B                                  page counts and the words on each page
//	print against BASELINE OUT                               fails when a test that passed now fails
//	print diff  OUT_A OUT_B                                  results and pages that differ
package main

import (
	"bufio"
	"bytes"
	"encoding/json"
	"flag"
	"fmt"
	"io"
	"io/fs"
	"net"
	"net/http"
	"os"
	"os/exec"
	"path"
	"path/filepath"
	"regexp"
	"sort"
	"strconv"
	"strings"
	"sync"
	"time"

	"github.com/go-rod/rod"
	"github.com/go-rod/rod/lib/launcher"
	"github.com/go-rod/rod/lib/proto"
)

type ref struct {
	Match bool
	File  string
}

type test struct {
	File  string
	Refs  []ref
	Pages string
}

var (
	linkRe  = regexp.MustCompile(`(?is)<link\b[^>]*>`)
	relRe   = regexp.MustCompile(`(?i)\brel\s*=\s*["']?(mismatch|match)\b`)
	hrefRe  = regexp.MustCompile(`(?i)\bhref\s*=\s*["']?([^"'\s>]+)`)
	pagesRe = regexp.MustCompile(`(?i)name=["']?reftest-pages["']?\s+content=["']([^"']+)`)
)

func must(err error) {
	if err != nil {
		fmt.Fprintln(os.Stderr, err)
		os.Exit(1)
	}
}

// find lists the tests of a suite, with their references.
func find(suite, root string) []test {
	var ts []test
	must(filepath.WalkDir(root, func(p string, d fs.DirEntry, err error) error {
		if err != nil || d.IsDir() {
			return err
		}
		rel, _ := filepath.Rel(root, p)
		ext := path.Ext(rel)
		if ext != ".html" && ext != ".xht" && ext != ".xhtml" {
			return nil
		}
		stem := strings.TrimSuffix(rel, ext)
		switch suite {
		case "wpt":
			if !strings.HasSuffix(stem, "-print") || strings.Contains(rel, ".sub.") {
				return nil
			}
			b, err := os.ReadFile(p)
			if err != nil {
				return err
			}
			t := test{File: rel}
			for _, l := range linkRe.FindAll(b, -1) {
				r, h := relRe.FindSubmatch(l), hrefRe.FindSubmatch(l)
				if r == nil || h == nil {
					continue
				}
				f := string(h[1])
				if strings.HasPrefix(f, "/") {
					f = f[1:]
				} else {
					f = path.Join(path.Dir(rel), f)
				}
				t.Refs = append(t.Refs, ref{strings.EqualFold(string(r[1]), "match"), f})
			}
			if m := pagesRe.FindSubmatch(b); m != nil {
				t.Pages = string(m[1])
			}
			ts = append(ts, t)
		case "blink":
			if !strings.HasPrefix(rel, "printing/") {
				return nil
			}
			e := stem + "-expected" + ext
			if _, err := os.Stat(filepath.Join(root, e)); err == nil {
				ts = append(ts, test{File: rel, Refs: []ref{{true, e}}})
			}
		default:
			ts = append(ts, test{File: rel})
		}
		return nil
	}))
	return ts
}

func pdfName(out, file string) string {
	return filepath.Join(out, strings.ReplaceAll(file, "/", "__")+".pdf")
}

func run(bin, features, suite, root, out string, jobs int) {
	must(os.MkdirAll(out, 0o755))
	files := map[string]bool{}
	for _, t := range find(suite, root) {
		files[t.File] = true
		for _, r := range t.Refs {
			files[r.File] = true
		}
	}
	ln, err := net.Listen("tcp", "127.0.0.1:0")
	must(err)
	h := http.FileServer(http.Dir(root))
	if suite == "pagedjs-plain" {
		h = withoutPolyfill(root)
	}
	go http.Serve(ln, h)
	base := "http://" + ln.Addr().String() + "/"

	pp := wptPage
	if strings.HasPrefix(suite, "pagedjs") {
		pp = a4
	}
	work := make(chan string)
	var wg sync.WaitGroup
	for i := 0; i < jobs; i++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			var b *rod.Browser
			defer func() {
				if b != nil {
					b.Close()
				}
			}()
			for f := range work {
				if b == nil {
					l := launcher.New().Bin(bin).NoSandbox(true).Set("disable-gpu")
					if features != "" {
						l.Set("enable-blink-features", features)
					}
					b = rod.New().ControlURL(l.MustLaunch()).MustConnect()
				}
				if err := printOne(b, base+f, pdfName(out, f), pp); err != nil {
					os.WriteFile(pdfName(out, f)+".err", []byte(err.Error()), 0o644)
					b.Close()
					b = nil
				}
			}
		}()
	}
	t0, n := time.Now(), 0
	for f := range files {
		if _, err := os.Stat(pdfName(out, f)); err != nil {
			os.Remove(pdfName(out, f) + ".err")
			work <- f
			n++
		}
	}
	close(work)
	wg.Wait()
	fmt.Printf("printed %d of %d files in %s\n", n, len(files), time.Since(t0).Round(time.Second))
}

type paper struct{ w, h, margin float64 } // inches

var (
	wptPage = paper{5, 3, .5} // the page of web-platform-tests
	a4      = paper{210 / 25.4, 297 / 25.4, .4}
)

func printOne(b *rod.Browser, url, dst string, pp paper) error {
	p, err := b.Timeout(20 * time.Second).Page(proto.TargetCreateTarget{URL: "about:blank"})
	if err != nil {
		return err
	}
	defer p.Close()
	// lets the wait below see the end of paged.js
	if _, err := p.EvalOnNewDocument(`window.PagedConfig = {after: () => { window.pagedDone = true }}`); err != nil {
		return err
	}
	if err := p.Navigate(url); err != nil {
		return err
	}
	if err := p.WaitLoad(); err != nil {
		return err
	}
	_, err = p.Eval(`async () => {
		await document.fonts.ready
		for (let i = 0; i < 100 && /\b(reftest|print)-wait\b/.test(document.documentElement?.className); i++)
			await new Promise(r => setTimeout(r, 50))
		for (let i = 0; i < 160 && window.Paged && !window.pagedDone; i++)
			await new Promise(r => setTimeout(r, 50))
	}`)
	if err != nil {
		return err
	}
	r, err := p.PDF(&proto.PagePrintToPDF{PreferCSSPageSize: true, PrintBackground: true, GenerateDocumentOutline: true, PaperWidth: &pp.w, PaperHeight: &pp.h,
		MarginTop: &pp.margin, MarginBottom: &pp.margin, MarginLeft: &pp.margin, MarginRight: &pp.margin})
	if err != nil {
		return err
	}
	d, err := io.ReadAll(r)
	if err != nil {
		return err
	}
	return os.WriteFile(dst, d, 0o644)
}

type page struct {
	w, h int
	px   []byte
}

func pages(pdf string) ([]page, error) {
	if _, err := os.Stat(pdf); err != nil {
		return nil, err
	}
	d, err := exec.Command("pdftoppm", "-r", "72", pdf).Output()
	if err != nil {
		return nil, err
	}
	var ps []page
	r := bufio.NewReader(bytes.NewReader(d))
	for {
		var g page
		var max int
		if _, err := fmt.Fscanf(r, "P6\n%d %d\n%d\n", &g.w, &g.h, &max); err != nil {
			return ps, nil
		}
		g.px = make([]byte, g.w*g.h*3)
		if _, err := io.ReadFull(r, g.px); err != nil {
			return nil, err
		}
		ps = append(ps, g)
	}
}

// differs tells whether the pixel of a at i and that of b at j have another colour.
func differs(a, b page, i, j int) bool {
	s := 0
	for k := range 3 {
		if v := int(a.px[i+k]) - int(b.px[j+k]); v < 0 {
			s -= v
		} else {
			s += v
		}
	}
	return s >= 210
}

// isNear tells whether b has the colour of the pixel of a at i in a pixel beside it, above it or below it.
func isNear(a, b page, i int) bool {
	x, y := i/3%a.w, i/3/a.w
	return x > 0 && !differs(a, b, i, i-3) || x < a.w-1 && !differs(a, b, i, i+3) ||
		y > 0 && !differs(a, b, i, i-3*a.w) || y < a.h-1 && !differs(a, b, i, i+3*a.w)
}

// compare says how two printed files differ, or nothing.
func compare(a, b []page) string {
	if len(a) != len(b) {
		return fmt.Sprintf("%d pages, not %d", len(a), len(b))
	}
	worst := 0.0
	for i := range a {
		if a[i].w != b[i].w || a[i].h != b[i].h {
			return fmt.Sprintf("page %d is %dx%d, not %dx%d", i+1, a[i].w, a[i].h, b[i].w, b[i].h)
		}
		n := 0
		for j := 0; j < len(a[i].px); j += 3 {
			// An edge can be one pixel off: pdftoppm rounds clips and fills in different ways.
			if differs(a[i], b[i], j, j) && (!isNear(a[i], b[i], j) || !isNear(b[i], a[i], j)) {
				n++
			}
		}
		if f := float64(n) / float64(a[i].w*a[i].h); f > worst {
			worst = f
		}
	}
	if worst < .0015 {
		return ""
	}
	return fmt.Sprintf("%.2f%% of a page", worst*100)
}

func pick(ps []page, spec string) []page {
	if spec == "" {
		return ps
	}
	var o []page
	for _, s := range strings.Split(spec, ",") {
		from, to, isRange := strings.Cut(strings.TrimSpace(s), "-")
		a, _ := strconv.Atoi(from)
		b := a
		if isRange {
			if b, _ = strconv.Atoi(to); b == 0 {
				b = len(ps)
			}
		}
		for i := max(a, 1); i <= b && i <= len(ps); i++ {
			o = append(o, ps[i-1])
		}
	}
	return o
}

func checkSuite(suite, root, out string) {
	res := map[string]string{}
	var mu sync.Mutex
	var wg sync.WaitGroup
	slots := make(chan struct{}, 2)
	for _, t := range find(suite, root) {
		if len(t.Refs) == 0 {
			continue
		}
		wg.Add(1)
		slots <- struct{}{}
		go func() {
			defer func() { <-slots; wg.Done() }()
			r := "not printed"
			if a, err := pages(pdfName(out, t.File)); err == nil {
				a, r = pick(a, t.Pages), ""
				anyMatch, matched := false, false
				for _, x := range t.Refs {
					b, err := pages(pdfName(out, x.File))
					d := "reference not printed"
					if err == nil {
						d = compare(a, b)
					}
					if x.Match {
						anyMatch = true
						if d == "" {
							matched = true
						} else {
							r = d
						}
					} else if d == "" {
						r = "same as " + x.File
					}
				}
				if anyMatch && matched {
					r = ""
				}
			}
			mu.Lock()
			res[t.File] = r
			mu.Unlock()
		}()
	}
	wg.Wait()
	j, _ := json.MarshalIndent(res, "", " ")
	must(os.WriteFile(filepath.Join(out, "result.json"), j, 0o644))
	pass := 0
	for _, r := range res {
		if r == "" {
			pass++
		}
	}
	fmt.Printf("%d of %d pass\n", pass, len(res))
}

// against compares the results in out with a baseline: one file of results for each suite.
func against(base, out string) {
	files, err := filepath.Glob(filepath.Join(base, "*.json"))
	must(err)
	lost := 0
	for _, f := range files {
		suite := strings.TrimSuffix(filepath.Base(f), ".json")
		was := map[string]string{}
		b, err := os.ReadFile(f)
		must(err)
		must(json.Unmarshal(b, &was))
		now := load(filepath.Join(out, suite))
		var lines []string
		for t, w := range was {
			n, ok := now[t]
			if !ok {
				n = "not run"
			}
			if w == "" && n != "" {
				lost++
				lines = append(lines, "LOST "+suite+" "+t+" | "+n)
			} else if w != "" && n == "" {
				lines = append(lines, "WON  "+suite+" "+t)
			}
		}
		sort.Strings(lines)
		for _, l := range lines {
			fmt.Println(l)
		}
	}
	if len(files) == 0 || lost > 0 {
		must(fmt.Errorf("%d tests lost, %d suites compared", lost, len(files)))
	}
}

func load(dir string) map[string]string {
	m := map[string]string{}
	if b, err := os.ReadFile(filepath.Join(dir, "result.json")); err == nil {
		must(json.Unmarshal(b, &m))
	}
	return m
}

func diff(a, b string) {
	ra, rb := load(a), load(b)
	fs, err := filepath.Glob(filepath.Join(a, "*.pdf"))
	must(err)
	sort.Strings(fs)
	same := 0
	for _, f := range fs {
		n := filepath.Base(f)
		pa, _ := pages(f)
		pb, err := pages(filepath.Join(b, n))
		d := "not printed"
		if err == nil {
			d = compare(pa, pb)
		}
		if d == "" {
			same++
			continue
		}
		t := strings.ReplaceAll(strings.TrimSuffix(n, ".pdf"), "__", "/")
		state := "        "
		if x, ok := ra[t]; ok {
			switch y := rb[t]; {
			case x == "" && y != "":
				state = "NOW FAIL"
			case x != "" && y == "":
				state = "NOW PASS"
			}
		}
		fmt.Println(state, t, "|", d)
	}
	fmt.Printf("%d of %d files print the same\n", same, len(fs))
}

func main() {
	if len(os.Args) < 2 {
		must(fmt.Errorf("usage: print run|check|features|words|against|diff ..."))
	}
	fl := flag.NewFlagSet(os.Args[1], flag.ExitOnError)
	bin := fl.String("browser", "", "browser to start")
	blink := fl.String("features", "", "Blink features to turn on")
	suite := fl.String("suite", "dir", "wpt, blink, pagedjs, pagedjs-plain (without its script) or dir")
	root := fl.String("root", ".", "folder with the tests")
	out := fl.String("out", "out", "folder for the PDF files")
	jobs := fl.Int("j", 2, "browsers at the same time")
	fl.Parse(os.Args[2:])
	switch os.Args[1] {
	case "run":
		run(*bin, *blink, *suite, *root, *out, *jobs)
	case "check":
		checkSuite(*suite, *root, *out)
	case "features":
		features(*bin, *blink, *root, *out, *jobs)
	case "against":
		against(fl.Arg(0), fl.Arg(1))
	case "words":
		words(fl.Arg(0), fl.Arg(1))
	case "diff":
		diff(fl.Arg(0), fl.Arg(1))
	default:
		must(fmt.Errorf("unknown command %s", os.Args[1]))
	}
}
