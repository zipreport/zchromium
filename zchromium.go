// Package zchromium runs zchromium, a Chromium that prints CSS paged media, with rod.
//
//	l, err := zchromium.NewLauncher(ctx) // a *launcher.Launcher of rod; all its options still work
//	browser := rod.New().ControlURL(l.MustLaunch()).MustConnect()
//	pdf, err := zchromium.PDF(browser.MustPage(url), nil)
package zchromium

import (
	"context"

	"github.com/go-rod/rod"
	"github.com/go-rod/rod/lib/launcher"
	"github.com/go-rod/rod/lib/proto"
)

// NewLauncher returns a launcher of rod that starts the browser that Path finds.
func NewLauncher(ctx context.Context) (*launcher.Launcher, error) {
	bin, err := Path(ctx)
	if err != nil {
		return nil, err
	}
	return launcher.New().Bin(bin), nil
}

// Supported tells whether the browser of the page prints paged media.
// When it does not, a program can print with paged.js.
func Supported(page *rod.Page) (bool, error) {
	r, err := page.Eval(`() => CSS.supports('float', 'footnote')`)
	if err != nil {
		return false, err
	}
	return r.Value.Bool(), nil
}

// PDF prints the page when it is loaded, with its fonts and images, and when the stand-in for paged.js is done.
// Without options, it prints backgrounds, and takes the size of the pages from the style sheets.
//
// It waits as long as the context of the page allows: see [rod.Page.Timeout].
// It does not know when other scripts are done; wait for them first.
func PDF(page *rod.Page, options *proto.PagePrintToPDF) (*rod.StreamReader, error) {
	if options == nil {
		options = &proto.PagePrintToPDF{PreferCSSPageSize: true, PrintBackground: true}
	}
	if err := page.WaitLoad(); err != nil {
		return nil, err
	}
	if _, err := page.Eval(ready); err != nil {
		return nil, err
	}
	return page.PDF(options)
}

const ready = `async () => {
	for (let done; done !== window.Paged?.ready;) await (done = window.Paged.ready);
	await Promise.all([...document.images].map(image => {
		image.loading = 'eager';
		return image.decode().catch(() => {});  // A missing image does not stop the report.
	}));
	await document.fonts.ready;
}`
