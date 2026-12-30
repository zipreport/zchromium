// Command zchromium converts an HTML page to PDF.
//
//	zchromium [flags] PAGE OUT.pdf
//
// PAGE is a file or an address. OUT can be "-" for the standard output. The first call downloads the browser.
// Errors of the scripts of the page, and pictures that are missing, go to the standard error.
package main

import (
	"context"
	"errors"
	"flag"
	"fmt"
	"io"
	"net/url"
	"os"
	"os/signal"
	"path/filepath"
	"strconv"
	"strings"
	"syscall"
	"time"

	"github.com/go-rod/rod"
	"github.com/go-rod/rod/lib/proto"

	"github.com/zipreport/zchromium"
)

type options struct {
	timeout          time.Duration
	wait             string
	dpi              int
	webgl, noSandbox bool
}

func main() {
	var o options
	f := flag.NewFlagSet("zchromium", flag.ExitOnError) // without the flag that rod adds to the usual set
	f.DurationVar(&o.timeout, "timeout", time.Minute, "how long the page may take")
	f.StringVar(&o.wait, "wait", "", "wait until this JavaScript expression is true, such as window.done")
	f.IntVar(&o.dpi, "dpi", 300, "resolution of what cannot stay a vector, 72 to 1200")
	f.BoolVar(&o.webgl, "webgl", false, "WebGL without a graphics card, for pages that you trust")
	f.BoolVar(&o.noSandbox, "no-sandbox", false, "for pages that you trust, where Linux does not allow the sandbox")
	version := f.Bool("version", false, "print the version of Chromium")
	f.Usage = func() {
		fmt.Fprintln(f.Output(), "usage: zchromium [flags] PAGE OUT.pdf")
		f.PrintDefaults()
	}
	f.Parse(os.Args[1:])
	if *version {
		fmt.Println(zchromium.Version)
		return
	}
	if f.NArg() != 2 || o.dpi < 72 || o.dpi > 1200 {
		f.Usage()
		os.Exit(2)
	}
	ctx, stop := signal.NotifyContext(context.Background(), os.Interrupt, syscall.SIGTERM)
	err := convert(ctx, f.Arg(0), f.Arg(1), o, os.Stderr)
	stop()
	if err != nil {
		fmt.Fprintln(os.Stderr, "zchromium:", err)
		os.Exit(1)
	}
}

func convert(ctx context.Context, in, out string, o options, messages io.Writer) error {
	address, err := locate(in)
	if err != nil {
		return err
	}
	l, err := zchromium.NewLauncher(ctx)
	if err != nil {
		return err
	}
	l.NoSandbox(o.noSandbox).Set("pdf-raster-dpi", strconv.Itoa(o.dpi))
	if o.webgl {
		l.Set("enable-unsafe-swiftshader")
	}
	control, err := l.Context(ctx).Launch()
	if err != nil {
		return err
	}
	defer l.Cleanup()
	defer l.Kill()
	browser := rod.New().Context(ctx).ControlURL(control)
	if err := browser.Connect(); err != nil {
		return err
	}
	page, err := browser.Page(proto.TargetCreateTarget{})
	if err != nil {
		return err
	}
	pdf, err := print(page.Timeout(o.timeout), address, o.wait, messages)
	if errors.Is(err, context.DeadlineExceeded) {
		return fmt.Errorf("%s was not ready after %s", in, o.timeout)
	}
	if err != nil {
		return err
	}
	if out == "-" {
		_, err = os.Stdout.Write(pdf)
		return err
	}
	return os.WriteFile(out, pdf, 0o644)
}

// locate returns the address of a file, and leaves other addresses as they are.
func locate(in string) (string, error) {
	if strings.Contains(in, "://") {
		return in, nil
	}
	path, err := filepath.Abs(in)
	if err != nil {
		return "", err
	}
	if _, err := os.Stat(path); err != nil {
		return "", err
	}
	return (&url.URL{Scheme: "file", Path: path}).String(), nil
}

func print(page *rod.Page, address, wait string, messages io.Writer) ([]byte, error) {
	status := 0
	go page.EachEvent(func(e *proto.RuntimeExceptionThrown) {
		d := e.ExceptionDetails
		text := d.Text
		if d.Exception != nil && d.Exception.Description != "" {
			text = d.Exception.Description
		}
		fmt.Fprintf(messages, "script error: %s (%s:%d)\n", text, d.URL, d.LineNumber+1)
	})()
	document := page.EachEvent(func(e *proto.NetworkResponseReceived) bool {
		if e.Type != proto.NetworkResourceTypeDocument {
			return false
		}
		status = e.Response.Status
		return true
	})
	if err := page.Navigate(address); err != nil {
		return nil, err
	}
	document()
	if status >= 400 {
		return nil, fmt.Errorf("%s: status %d", address, status)
	}
	if wait != "" {
		if err := page.Wait(rod.Eval("() => !!(" + wait + ")")); err != nil {
			return nil, err
		}
	}
	r, err := zchromium.PDF(page, &proto.PagePrintToPDF{
		PreferCSSPageSize: true, PrintBackground: true, GenerateTaggedPDF: true, GenerateDocumentOutline: true,
	})
	if err != nil {
		return nil, err
	}
	pdf, err := io.ReadAll(r)
	if err != nil {
		return nil, err
	}
	missing, err := page.Eval(`() => [...document.images].filter(i => i.src && !i.naturalWidth).map(i => i.src)`)
	if err != nil {
		return nil, err
	}
	for _, m := range missing.Value.Arr() {
		fmt.Fprintln(messages, "missing picture:", m.Str())
	}
	return pdf, nil
}
