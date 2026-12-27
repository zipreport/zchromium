package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
	"regexp"
	"slices"
	"sort"
	"strings"
)

var (
	polyfillRe = regexp.MustCompile(`(?is)<script[^>]*paged\.polyfill\.js[^>]*>\s*</script>`)
)

// withoutPolyfill serves the documents of paged.js without its script.
func withoutPolyfill(root string) http.Handler {
	files := http.FileServer(http.Dir(root))
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if strings.HasSuffix(r.URL.Path, ".html") {
			if b, err := os.ReadFile(filepath.Join(root, filepath.Clean(r.URL.Path))); err == nil {
				w.Header().Set("Content-Type", "text/html; charset=utf-8")
				w.Write(polyfillRe.ReplaceAll(b, nil))
				return
			}
		}
		files.ServeHTTP(w, r)
	})
}

func pageWords(pdf string) ([][]string, error) {
	d, err := exec.Command("pdftotext", "-layout", pdf, "-").Output()
	if err != nil {
		return nil, err
	}
	var ps [][]string
	for _, p := range bytes.Split(bytes.TrimSuffix(d, []byte("\f")), []byte("\f")) {
		w := strings.Fields(string(p))
		sort.Strings(w)
		ps = append(ps, w)
	}
	return ps, nil
}

// words compares two folders of PDF files by the number of pages and the words on each page.
func words(a, b string) {
	fs, err := filepath.Glob(filepath.Join(a, "*.pdf"))
	must(err)
	res := map[string]string{}
	count, same := 0, 0
	for _, f := range fs {
		n := filepath.Base(f)
		x, err := pageWords(f)
		y, err2 := pageWords(filepath.Join(b, n))
		r := ""
		switch {
		case err != nil || err2 != nil:
			r = "not printed"
		case len(x) != len(y):
			r = fmt.Sprintf("%d pages, not %d", len(y), len(x))
		default:
			count++
			for i := range x {
				if !slices.Equal(x[i], y[i]) {
					r = fmt.Sprintf("page %d has other words", i+1)
					break
				}
			}
		}
		if r == "" {
			same++
		} else {
			fmt.Println(n, "|", r)
		}
		res[n] = r
	}
	j, _ := json.MarshalIndent(res, "", " ")
	must(os.WriteFile(filepath.Join(b, "result.json"), j, 0o644))
	fmt.Printf("%d of %d have the same number of pages, %d the same words on each page\n", count, len(fs), same)
}
