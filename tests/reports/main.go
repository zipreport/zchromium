// Prints the example reports of zipreport-go with paged.js and with zchromium.
//
//	reports collect DIR                     takes the place of zipreport-server, and keeps what the examples send
//	reports print DIR pagedjs BIN SCRIPT    prints them to DIR/NAME.pagedjs.pdf, with SCRIPT as paged.polyfill.js
//	reports print DIR zchromium BIN SCRIPT  the same to DIR/NAME.zchromium.pdf
//	reports time DIR ROUNDS KIND BIN SCRIPT [KIND BIN SCRIPT ...]
//	                                        prints each report once per round with each browser, and gives the
//	                                        median, the shortest and the longest time
//
// The kind that starts with "pagedjs" waits for paged.js. "none" as SCRIPT takes the script out of the report.
//
// Run each example with ZIPREPORT_URL=http://127.0.0.1:6543/NAME. Compare the two with "print words".
package main

import (
	"archive/zip"
	"bytes"
	"context"
	"fmt"
	"io"
	"log"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"regexp"
	"slices"
	"strconv"
	"strings"
	"time"

	"github.com/go-rod/rod"
	"github.com/go-rod/rod/lib/proto"

	"github.com/zipreport/zchromium"
)

var pagedjs = regexp.MustCompile(`src="[^"]*paged\.polyfill\.js"`)

func main() {
	var err error
	switch {
	case len(os.Args) == 3 && os.Args[1] == "collect":
		err = collect(os.Args[2])
	case len(os.Args) == 6 && os.Args[1] == "print":
		err = printAll(os.Args[2], os.Args[3], os.Args[4], os.Args[5])
	case len(os.Args) >= 7 && len(os.Args)%3 == 1 && os.Args[1] == "time":
		err = timeAll(os.Args[2], os.Args[3], os.Args[4:])
	default:
		err = fmt.Errorf("usage: see the top of main.go")
	}
	if err != nil {
		log.Fatal(err)
	}
}

func collect(dir string) error {
	http.HandleFunc("POST /{name}/v2/render", func(w http.ResponseWriter, r *http.Request) {
		if err := keep(r, filepath.Join(dir, filepath.Base(r.PathValue("name")))); err != nil {
			http.Error(w, err.Error(), http.StatusInternalServerError)
			return
		}
		w.Header().Set("Content-Type", "application/pdf")
	})
	return http.ListenAndServe("127.0.0.1:6543", nil)
}

func keep(r *http.Request, dir string) error {
	f, _, err := r.FormFile("report")
	if err != nil {
		return err
	}
	b, err := io.ReadAll(f)
	if err != nil {
		return err
	}
	z, err := zip.NewReader(bytes.NewReader(b), int64(len(b)))
	if err != nil {
		return err
	}
	return os.CopyFS(dir, z)
}

func start(bin string) (*rod.Browser, func(), error) {
	os.Setenv("ZCHROMIUM_BIN", bin)
	l, err := zchromium.NewLauncher(context.Background())
	if err != nil {
		return nil, nil, err
	}
	stop := func() {
		l.Kill()
		l.Cleanup()
	}
	u, err := l.NoSandbox(os.Geteuid() == 0).Launch()
	if err != nil {
		return nil, nil, err
	}
	b := rod.New().ControlURL(u)
	if err := b.Connect(); err != nil {
		stop()
		return nil, nil, err
	}
	return b, stop, nil
}

func timeAll(dir, rounds string, args []string) error {
	n, err := strconv.Atoi(rounds)
	if err != nil {
		return err
	}
	reports, err := filepath.Glob(filepath.Join(dir, "*", "report.html"))
	if err != nil {
		return err
	}
	var bs []*rod.Browser
	for i := 0; i < len(args); i += 3 {
		b, stop, err := start(args[i+1])
		if err != nil {
			return err
		}
		defer stop()
		bs = append(bs, b)
	}
	for _, r := range reports {
		root := filepath.Dir(r)
		times := make([][]int, len(bs))
		// The first round fills the caches and does not count.
		for round := range n + 1 {
			for k := range bs {
				i := (k + round) % len(bs)
				begin := time.Now()
				if err := printOne(bs[i], root, args[3*i], args[3*i+2]); err != nil {
					return fmt.Errorf("%s, %s: %w", root, args[3*i], err)
				}
				if round > 0 {
					times[i] = append(times[i], int(time.Since(begin).Milliseconds()))
				}
			}
		}
		for i, t := range times {
			slices.Sort(t)
			fmt.Printf("%-22s %-18s %6d ms  (%d to %d)\n", filepath.Base(root), args[3*i], t[len(t)/2], t[0], t[len(t)-1])
		}
	}
	return nil
}

func printAll(dir, kind, bin, script string) error {
	b, stop, err := start(bin)
	if err != nil {
		return err
	}
	defer stop()
	reports, err := filepath.Glob(filepath.Join(dir, "*", "report.html"))
	if err != nil {
		return err
	}
	for _, r := range reports {
		begin := time.Now()
		root := filepath.Dir(r)
		if err := printOne(b, root, kind, script); err != nil {
			return fmt.Errorf("%s: %w", root, err)
		}
		fmt.Printf("%-22s %-10s %4d ms\n", filepath.Base(root), kind, time.Since(begin).Milliseconds())
	}
	return nil
}

func printOne(b *rod.Browser, root, kind, script string) error {
	files := http.FileServer(http.Dir(root))
	s := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		switch r.URL.Path {
		case "/report.html":
			h, err := os.ReadFile(filepath.Join(root, "report.html"))
			if err != nil {
				http.Error(w, err.Error(), http.StatusInternalServerError)
				return
			}
			w.Header().Set("Content-Type", "text/html; charset=utf-8")
			src := `src="/paged.polyfill.js"`
			if script == "none" {
				src = ""
			}
			w.Write(pagedjs.ReplaceAll(h, []byte(src)))
		case "/paged.polyfill.js":
			http.ServeFile(w, r, script)
		default:
			files.ServeHTTP(w, r)
		}
	}))
	defer s.Close()

	p, err := b.Page(proto.TargetCreateTarget{})
	if err != nil {
		return err
	}
	defer p.Close()
	p = p.Timeout(5 * time.Minute)
	// The examples tell zipreport-server with this text that paged.js is done.
	done := p.EachEvent(func(e *proto.RuntimeConsoleAPICalled) bool {
		return len(e.Args) > 0 && strings.Contains(e.Args[0].Value.String(), "zpt-view-ready")
	})
	h, err := os.ReadFile(filepath.Join(root, "report.html"))
	if err != nil {
		return err
	}
	if err := p.Navigate(s.URL + "/report.html"); err != nil {
		return err
	}
	if strings.HasPrefix(kind, "pagedjs") && pagedjs.Match(h) {
		done()
		if err := p.GetContext().Err(); err != nil {
			return err
		}
	}
	pdf, err := zchromium.PDF(p, nil)
	if err != nil {
		return err
	}
	f, err := os.Create(root + "." + kind + ".pdf")
	if err != nil {
		return err
	}
	if _, err := io.Copy(f, pdf); err != nil {
		f.Close()
		return err
	}
	return f.Close()
}
