package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"image"
	"image/png"
	"net"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
	"sort"
	"strings"
	"sync"

	"github.com/go-rod/rod"
	"github.com/go-rod/rod/lib/launcher"
)

// features prints the cases in root and runs their checks. A case is a folder with report.html and case.json.
func features(bin, blink, root, out string, jobs int) {
	must(os.MkdirAll(out, 0o755))
	cases, err := filepath.Glob(filepath.Join(root, "*", "case.json"))
	must(err)
	ln, err := net.Listen("tcp", "127.0.0.1:0")
	must(err)
	fsrv := http.FileServer(http.Dir(root))
	go http.Serve(ln, http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		// the cases share one folder of fonts
		if i := strings.Index(r.URL.Path, "/fonts/"); i > 0 {
			r.URL.Path = r.URL.Path[i:]
		}
		fsrv.ServeHTTP(w, r)
	}))

	res := map[string]string{}
	var mu sync.Mutex
	var wg sync.WaitGroup
	work := make(chan string)
	for i := 0; i < jobs; i++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			l := launcher.New().Bin(bin).NoSandbox(true).Set("disable-gpu")
			if blink != "" {
				l.Set("enable-blink-features", blink)
			}
			b := rod.New().ControlURL(l.MustLaunch()).MustConnect()
			defer b.Close()
			for c := range work {
				name := filepath.Base(filepath.Dir(c))
				r := oneCase(b, "http://"+ln.Addr().String()+"/"+name+"/report.html", c, filepath.Join(out, name+".pdf"))
				mu.Lock()
				for k, v := range r {
					res[name+": "+k] = v
				}
				mu.Unlock()
			}
		}()
	}
	for _, c := range cases {
		work <- c
	}
	close(work)
	wg.Wait()
	j, _ := json.MarshalIndent(res, "", " ")
	must(os.WriteFile(filepath.Join(out, "result.json"), j, 0o644))
	var names []string
	pass := 0
	for k, v := range res {
		if v == "" {
			pass++
		} else {
			names = append(names, k+" | "+v)
		}
	}
	sort.Strings(names)
	fmt.Println(strings.Join(names, "\n"))
	fmt.Printf("%d of %d pass\n", pass, len(res))
}

func oneCase(b *rod.Browser, url, file, pdf string) map[string]string {
	var c struct {
		Assert []assertion `json:"assert"`
	}
	res := map[string]string{}
	j, err := os.ReadFile(file)
	must(err)
	must(json.Unmarshal(j, &c))
	var d document
	if err = printOne(b, url, pdf, a4); err == nil {
		d, err = read(pdf)
	}
	for i, a := range c.Assert {
		k := fmt.Sprintf("%d %s", i+1, describeAssertion(a))
		if err != nil {
			res[k] = "not printed: " + err.Error()
		} else if ok, detail := check(a, d); !ok {
			res[k] = "fails: " + detail
		} else {
			res[k] = ""
		}
	}
	return res
}

func read(pdf string) (document, error) {
	var d document
	text, err := exec.Command("pdftotext", "-layout", pdf, "-").Output()
	if err != nil {
		return d, err
	}
	raw, err := exec.Command("pdftotext", "-raw", pdf, "-").Output()
	if err != nil {
		return d, err
	}
	info, err := exec.Command("pdfinfo", "-f", "1", "-l", "100000", pdf).Output()
	if err != nil {
		return d, err
	}
	box, err := exec.Command("pdftotext", "-bbox", pdf, "-").Output()
	if err != nil {
		return d, err
	}
	d = document{pages: parsePdftotext(string(text)), raw: parsePdftotext(string(raw)), sizes: parsePdfinfo(string(info)), words: parseBBox(string(box))}
	xml, err := exec.Command("pdftohtml", "-xml", "-i", "-stdout", pdf).Output()
	if err != nil {
		return d, err
	}
	tags, err := exec.Command("pdfinfo", "-struct-text", pdf).Output()
	if err != nil {
		return d, err
	}
	d.outline, d.tags = parseOutline(string(xml)), string(tags)
	d.image = func(page int) (image.Image, error) {
		n := fmt.Sprint(page + 1) // the first page is 0 here, and 1 for pdftoppm
		b, err := exec.Command("pdftoppm", "-r", "96", "-png", "-f", n, "-l", n, pdf).Output()
		if err != nil {
			return nil, err
		}
		return png.Decode(bytes.NewReader(b))
	}
	return d, nil
}
