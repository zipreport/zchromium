// Prints the example documents to PDF.
//
//	go run ./examples [-out DIR] [-pages] [-no-sandbox] [NAME ...]
//
// Without names it prints all of them. With -pages it also lists the elements that have an id, with their pages.
package main

import (
	"context"
	"flag"
	"fmt"
	"io"
	"log"
	"os"
	"path/filepath"
	"time"

	"github.com/go-rod/rod"
	"github.com/go-rod/rod/lib/proto"

	"github.com/zipreport/zchromium"
)

func main() {
	dir := flag.String("dir", "examples", "folder of the examples")
	out := flag.String("out", "out/examples", "folder for the PDF files")
	pages := flag.Bool("pages", false, "list the elements with an id, and their pages")
	noSandbox := flag.Bool("no-sandbox", false, "for systems that do not let the browser make its sandbox")
	flag.Parse()
	if err := run(*dir, *out, flag.Args(), *pages, *noSandbox); err != nil {
		log.Fatal(err)
	}
}

func run(dir, out string, names []string, pages, noSandbox bool) error {
	if len(names) == 0 {
		found, err := filepath.Glob(filepath.Join(dir, "*", "index.html"))
		if err != nil {
			return err
		}
		for _, f := range found {
			names = append(names, filepath.Base(filepath.Dir(f)))
		}
	}
	if err := os.MkdirAll(out, 0o755); err != nil {
		return err
	}
	l, err := zchromium.NewLauncher(context.Background())
	if err != nil {
		return err
	}
	l.Set("enable-unsafe-swiftshader") // WebGL without a graphics card, for the pictures of the brochure.
	u, err := l.NoSandbox(noSandbox).Launch()
	if err != nil {
		return err
	}
	defer l.Cleanup()
	defer l.Kill()
	browser := rod.New().ControlURL(u)
	if err := browser.Connect(); err != nil {
		return err
	}
	for _, name := range names {
		file := filepath.Join(out, name+".pdf")
		if err := printOne(browser, filepath.Join(dir, name, "index.html"), file, pages); err != nil {
			return fmt.Errorf("%s: %w", name, err)
		}
	}
	return nil
}

func printOne(browser *rod.Browser, source, file string, pages bool) error {
	path, err := filepath.Abs(source)
	if err != nil {
		return err
	}
	if _, err := os.Stat(path); err != nil {
		return err
	}
	start := time.Now()
	page, err := browser.Page(proto.TargetCreateTarget{URL: "file://" + path})
	if err != nil {
		return err
	}
	defer page.Close()
	page = page.Timeout(time.Minute)
	if pages {
		// The event gives the page of each element: see "Dynamic indexes" in FEATURES.md.
		if _, err := page.Eval(`() => addEventListener('pagelayout', e => {
			window.idPages = [...document.querySelectorAll('[id]')]
				.filter(x => e.detail.pages.has(x)).map(x => x.id + ' ' + e.detail.pages.get(x));
		})`); err != nil {
			return err
		}
	}
	r, err := zchromium.PDF(page, &proto.PagePrintToPDF{
		PreferCSSPageSize:       true,
		PrintBackground:         true,
		GenerateTaggedPDF:       true,
		GenerateDocumentOutline: true, // Bookmarks, also those of bookmark-level.
	})
	if err != nil {
		return err
	}
	b, err := io.ReadAll(r)
	if err != nil {
		return err
	}
	if err := os.WriteFile(file, b, 0o644); err != nil {
		return err
	}
	fmt.Printf("%s: %d KB in %d ms\n", file, len(b)/1024, time.Since(start).Milliseconds())
	if pages {
		ids, err := page.Eval(`() => window.idPages`)
		if err != nil {
			return err
		}
		for _, id := range ids.Value.Arr() {
			fmt.Println("  " + id.Str())
		}
	}
	return nil
}
