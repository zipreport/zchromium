package main

import (
	"fmt"
	"image/color"
	"math"
	"net/http"
	"net/http/httptest"
	"os"
	"os/exec"
	"path/filepath"
	"regexp"
	"slices"
	"strconv"
	"strings"
	"testing"

	"github.com/go-rod/rod"
	"github.com/go-rod/rod/lib/launcher"
)

// example is one document of tests/battery. The README there describes the files.
type example struct {
	group, name, known, html string
	covers, expect           []string
}

func examples(t *testing.T) []example {
	files, err := filepath.Glob("../battery/*.txt")
	if err != nil || len(files) == 0 {
		t.Fatal("no examples", err)
	}
	var list []example
	seen := map[string]bool{}
	for _, f := range files {
		b, err := os.ReadFile(f)
		if err != nil {
			t.Fatal(err)
		}
		for _, part := range strings.Split("\n"+string(b), "\n# ")[1:] {
			name, body, _ := strings.Cut(part, "\n")
			e := example{group: strings.TrimSuffix(filepath.Base(f), ".txt"), name: name}
			for {
				line, rest, _ := strings.Cut(body, "\n")
				if v, ok := strings.CutPrefix(line, "covers: "); ok {
					e.covers = append(e.covers, v)
				} else if v, ok := strings.CutPrefix(line, "known: "); ok {
					e.known = v
				} else {
					break
				}
				body = rest
			}
			html, expect, ok := strings.Cut(body, "\n--\n")
			e.html, e.expect = html, strings.FieldsFunc(expect, func(r rune) bool { return r == '\n' })
			if id := e.group + "/" + name; !ok || len(e.expect) == 0 || seen[id] {
				t.Fatalf("%s: nothing is expected, or the name is there twice", id)
			} else {
				seen[id] = true
			}
			list = append(list, e)
		}
	}
	return list
}

// TestBatteryCovers looks for features that COMPATIBILITY.md promises and no example shows.
func TestBatteryCovers(t *testing.T) {
	b, err := os.ReadFile("../../COMPATIBILITY.md")
	if err != nil {
		t.Fatal(err)
	}
	rows := map[string]bool{}
	for _, line := range strings.Split(string(b), "\n") {
		if c := strings.Split(line, " | "); len(c) >= 4 && (c[3] == "yes" || c[3] == "partly") {
			rows[strings.TrimPrefix(c[0], "| ")] = false
		}
	}
	for _, e := range examples(t) {
		for _, c := range e.covers {
			if _, ok := rows[c]; !ok {
				t.Errorf("%s/%s covers a feature that is not in COMPATIBILITY.md: %s", e.group, e.name, c)
			}
			rows[c] = true
		}
	}
	for r, ok := range rows {
		if !ok {
			t.Errorf("no example covers: %s", r)
		}
	}
}

func TestBattery(t *testing.T) {
	bin := os.Getenv("ZCHROMIUM_BIN")
	if bin == "" {
		t.Skip("ZCHROMIUM_BIN is not set")
	}
	base, err := os.ReadFile("../battery/base.html")
	if err != nil {
		t.Fatal(err)
	}
	out := "../../out/battery"
	if err := os.MkdirAll(out, 0o755); err != nil {
		t.Fatal(err)
	}
	files := http.FileServer(http.Dir("../.."))
	srv := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if r.URL.Path == "/standin/paged.js" { // the name under which the stand-in waits for the template
			r.URL.Path = "/standin/paged.polyfill.js"
		}
		files.ServeHTTP(w, r)
	}))
	t.Cleanup(srv.Close)
	b := rod.New().ControlURL(launcher.New().Bin(bin).NoSandbox(true).Set("disable-gpu").MustLaunch()).MustConnect()
	t.Cleanup(func() { b.Close() })
	for _, e := range examples(t) {
		t.Run(e.group+"/"+e.name, func(t *testing.T) {
			t.Parallel()
			file := e.group + "-" + strings.Trim(regexp.MustCompile(`[^a-z0-9]+`).ReplaceAllString(strings.ToLower(e.name), "-"), "-")
			pdf := filepath.Join(out, file+".pdf")
			if err := os.WriteFile(filepath.Join(out, file+".html"), []byte(string(base)+e.html+"\n"), 0o644); err != nil {
				t.Fatal(err)
			}
			if err := printOne(b, srv.URL+"/out/battery/"+file+".html", pdf, a4); err != nil {
				t.Fatal(err)
			}
			d, err := read(pdf)
			if err != nil {
				t.Fatal(err)
			}
			faults := e.faults(d, pdf)
			switch {
			case e.known != "" && len(faults) == 0:
				t.Errorf("this works now: remove the line \"known: %s\"", e.known)
			case e.known != "":
				t.Skipf("known, %s:\n%s", e.known, strings.Join(faults, "\n"))
			case len(faults) > 0:
				t.Errorf("out/battery/%s.html\n%s", file, strings.Join(faults, "\n"))
			}
		})
	}
}

var expected = regexp.MustCompile(`^(?:([a-z]+)(?: (\d+))?|(\d+))(:|~) ?(.*)$`)

func (e example) faults(d document, pdf string) []string {
	var faults []string
	fault := func(line, format string, a ...any) {
		faults = append(faults, fmt.Sprintf("  want %s\n   got ", line)+fmt.Sprintf(format, a...))
	}
	last := 0
	for _, line := range e.expect {
		m := expected.FindStringSubmatch(line)
		if m == nil {
			fault(line, "a line that the test does not understand")
			continue
		}
		page, _ := strconv.Atoi(m[2] + m[3])
		if page > len(d.pages) || m[2]+m[3] != "" && page < 1 {
			fault(line, "%d pages", len(d.pages))
			last = max(last, page)
			continue
		}
		args := strings.Fields(m[5])
		var n []float64 // the numbers at the end of the line
		for _, a := range args {
			if v, err := strconv.ParseFloat(a, 64); err == nil {
				n = append(n, v)
			}
		}
		switch m[1] {
		case "": // the whole text of the page
			last = max(last, page)
			got := collapse(d.pages[page-1])
			if ok := got == m[5]; m[4] == "~" {
				if !regexp.MustCompile(m[5]).MatchString(got) {
					fault(line, "%s", got)
				}
			} else if !ok {
				fault(line, "%s", got)
			}
		case "size":
			if s := d.sizes[page-1]; math.Abs(s[0]-n[0]) > 0.5 || math.Abs(s[1]-n[1]) > 0.5 {
				fault(line, "%.1f %.1f", s[0], s[1])
			}
		case "at", "right": // the left or right edge of a word, and its top
			i := slices.IndexFunc(d.words[page-1], func(w word) bool { return w.text == args[0] })
			if i < 0 {
				fault(line, "no such word")
				continue
			}
			w, n := d.words[page-1][i], n[len(n)-2:]
			if x := map[string]float64{"at": w.box[0], "right": w.box[2]}[m[1]]; math.Abs(x-n[0]) > 1 || math.Abs(w.box[1]-n[1]) > 1 {
				fault(line, "%.1f %.1f", x, w.box[1])
			}
		case "color", "ink", "blank": // a point, or an area with something or nothing dark in it
			img, err := d.image(page - 1)
			if err != nil {
				fault(line, "%v", err)
				continue
			}
			at := func(x, y float64) color.NRGBA {
				return color.NRGBAModel.Convert(img.At(int(x/25.4*96), int(y/25.4*96))).(color.NRGBA)
			}
			if m[1] == "color" {
				x, _ := strconv.ParseFloat(args[0], 64)
				y, _ := strconv.ParseFloat(args[1], 64)
				c := at(x, y)
				want, _ := strconv.ParseUint(args[2], 16, 32)
				near := func(a uint8, b uint64) bool { return math.Abs(float64(a)-float64(b&255)) <= 12 }
				if !near(c.R, want>>16) || !near(c.G, want>>8) || !near(c.B, want) {
					fault(line, "%02x%02x%02x", c.R, c.G, c.B)
				}
				continue
			}
			dark := false
			for x := n[0]; x < n[0]+n[2]; x += 0.2 {
				for y := n[1]; y < n[1]+n[3]; y += 0.2 {
					c := at(x, y)
					dark = dark || int(c.R)+int(c.G)+int(c.B) < 500
				}
			}
			if dark != (m[1] == "ink") {
				fault(line, "dark: %v", dark)
			}
		case "outline":
			if got := strings.Join(d.outline, " | "); got != m[5] {
				fault(line, "%s", got)
			}
		case "tags":
			if !regexp.MustCompile(m[5]).MatchString(collapse(d.tags)) {
				fault(line, "%s", collapse(d.tags))
			}
		case "raw": // the text as it is copied
			if got := collapse(d.raw[page-1]); got != m[5] {
				fault(line, "%s", got)
			}
		case "font":
			b, err := exec.Command("pdffonts", pdf).Output()
			if err != nil || !strings.Contains(string(b), m[5]) || len(unembeddedFonts(string(b))) > 0 {
				fault(line, "%v\n%s", err, b)
			}
		case "link": // a text, and the page or the address it leads to
			b, err := exec.Command("pdftohtml", "-xml", "-i", "-stdout", pdf).Output()
			pages := strings.Split(string(b), "<page ")
			to := regexp.QuoteMeta(args[len(args)-1])
			text := regexp.QuoteMeta(strings.Join(args[:len(args)-1], " "))
			if err != nil || !regexp.MustCompile(`<a href="(?:[^"]*#)?`+to+`"[^>]*>(?:<b>)?`+text).MatchString(pages[page]) {
				fault(line, "%v\n%s", err, pages[page])
			}
		default:
			fault(line, "a check that does not exist")
		}
	}
	if last > 0 && last != len(d.pages) {
		fault(fmt.Sprintf("%d pages", last), "%d: %s", len(d.pages), collapse(strings.Join(d.pages[min(last, len(d.pages)):], " / ")))
	}
	return faults
}
