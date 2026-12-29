package zchromium

import (
	"archive/tar"
	"bytes"
	"compress/gzip"
	"context"
	"crypto/sha256"
	"encoding/hex"
	"io"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"regexp"
	"strconv"
	"strings"
	"sync"
	"sync/atomic"
	"testing"
	"time"

	"github.com/go-rod/rod"
	"github.com/go-rod/rod/lib/launcher"
	"github.com/go-rod/rod/lib/proto"
)

func pack(t *testing.T, name string) []byte {
	t.Helper()
	var b bytes.Buffer
	z := gzip.NewWriter(&b)
	w := tar.NewWriter(z)
	if err := w.WriteHeader(&tar.Header{Name: name, Mode: 0o755, Size: 4, Typeflag: tar.TypeReg}); err != nil {
		t.Fatal(err)
	}
	io.WriteString(w, "test")
	w.Close()
	z.Close()
	return b.Bytes()
}

// serve offers the archive for download, into an empty cache folder.
func serve(t *testing.T, data []byte, sum string) *atomic.Int32 {
	t.Helper()
	var count atomic.Int32
	s := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		count.Add(1)
		w.Write(data)
	}))
	oldDir, oldSum := launcher.DefaultBrowserDir, checksum
	launcher.DefaultBrowserDir, checksum = filepath.Join(t.TempDir(), "browser"), sum
	t.Cleanup(func() {
		s.Close()
		launcher.DefaultBrowserDir, checksum = oldDir, oldSum
	})
	t.Setenv("ZCHROMIUM_BIN", "")
	t.Setenv("ZCHROMIUM_URL", s.URL)
	return &count
}

func sum(data []byte) string {
	s := sha256.Sum256(data)
	return hex.EncodeToString(s[:])
}

func left(t *testing.T) []string {
	t.Helper()
	fs, err := filepath.Glob(filepath.Join(launcher.DefaultBrowserDir, "*"))
	if err != nil {
		t.Fatal(err)
	}
	return fs
}

func TestDownloadOnce(t *testing.T) {
	data := pack(t, archive+"/headless_shell")
	count := serve(t, data, sum(data))
	for range 2 {
		bin, err := Path(context.Background())
		if err != nil {
			t.Fatal(err)
		}
		if i, err := os.Stat(bin); err != nil || i.Mode().Perm()&0o100 == 0 {
			t.Fatalf("not a program: %v %v", i, err)
		}
	}
	if count.Load() != 1 || len(left(t)) != 1 {
		t.Fatalf("%d downloads, in the cache: %v", count.Load(), left(t))
	}
}

func TestDownloadAtTheSameTime(t *testing.T) {
	data := pack(t, archive+"/headless_shell")
	serve(t, data, sum(data))
	var wg sync.WaitGroup
	for range 8 {
		wg.Add(1)
		go func() {
			defer wg.Done()
			if _, err := Path(context.Background()); err != nil {
				t.Error(err)
			}
		}()
	}
	wg.Wait()
	if len(left(t)) != 1 {
		t.Fatalf("in the cache: %v", left(t))
	}
}

func TestDownloadRefused(t *testing.T) {
	good, outside := pack(t, archive+"/headless_shell"), pack(t, "../headless_shell")
	for name, c := range map[string]struct {
		data []byte
		sum  string
		want string
	}{
		"other file":   {good, sum(outside), "SHA-256"},
		"outside path": {outside, sum(outside), "outside"},
	} {
		t.Run(name, func(t *testing.T) {
			serve(t, c.data, c.sum)
			if _, err := Path(context.Background()); err == nil || !strings.Contains(err.Error(), c.want) {
				t.Fatalf("error: %v", err)
			}
			if len(left(t)) != 0 {
				t.Fatalf("in the cache: %v", left(t))
			}
		})
	}
}

func TestVersion(t *testing.T) {
	b, err := os.ReadFile("CHROMIUM_VERSION")
	if err != nil {
		t.Fatal(err)
	}
	if strings.TrimSpace(string(b)) != Version {
		t.Fatalf("CHROMIUM_VERSION is %s, Version is %s", b, Version)
	}
}

func open(t *testing.T, dpi ...string) *rod.Browser {
	t.Helper()
	if os.Getenv("ZCHROMIUM_BIN") == "" {
		t.Skip("ZCHROMIUM_BIN is not set")
	}
	l, err := NewLauncher(context.Background())
	if err != nil {
		t.Fatal(err)
	}
	if len(dpi) > 0 {
		l.Set("pdf-raster-dpi", dpi...)
	}
	u, err := l.NoSandbox(os.Geteuid() == 0).Launch()
	if err != nil {
		t.Fatal(err)
	}
	t.Cleanup(l.Cleanup)
	b := rod.New().ControlURL(u)
	if err := b.Connect(); err != nil {
		t.Fatal(err)
	}
	t.Cleanup(func() { b.Close() })
	return b
}

func pages(t *testing.T, r io.Reader) int {
	t.Helper()
	b, err := io.ReadAll(r)
	if err != nil {
		t.Fatal(err)
	}
	return len(regexp.MustCompile(`/Type\s*/Page\b`).FindAll(b, -1))
}

func TestPrint(t *testing.T) {
	b := open(t)
	standin, err := os.ReadFile("standin/paged.polyfill.js")
	if err != nil {
		t.Fatal(err)
	}
	const slow = `await new Promise(r => setTimeout(r, 500)); document.body.insertAdjacentHTML('beforeend', '<p style="break-before:page">B')`
	files := map[string]string{
		"/plain":   `<style>@page{size:A5}</style><p>A<p style="break-before:page">B`,
		"/standin": `<script src="/paged.polyfill.js"></script><script>Paged.registerHandlers(class extends Paged.Handler{async beforeParsed(content){` + strings.Replace(slow, "document.body.insertAdjacentHTML('beforeend', '<p style=\"break-before:page\">B')", "content.append(Object.assign(document.createElement('p'), {textContent: 'B', style: 'break-before:page'}))", 1) + `}})</script><p>A`,
		"/after":   `<script>PagedConfig={after:async()=>{` + slow + `}}</script><script src="/paged.polyfill.js"></script><p>A`,
		"/manual":  `<script src="/paged.js"></script><p>A<script>Paged.registerHandlers(class extends Paged.Handler{async afterPreview(){` + slow + `}});new Paged.Previewer().preview()</script>`,
		"/image":   `<p>A<img src="/missing.png" loading="lazy"><p style="break-before:page">B`,
		"/failed":  `<script src="/paged.polyfill.js"></script><script>Paged.registerHandlers(class extends Paged.Handler{beforeParsed(){throw new Error('wrong hook')}})</script><p>A`,
	}
	s := httptest.NewServer(http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if strings.HasSuffix(r.URL.Path, ".js") {
			w.Header().Set("Content-Type", "text/javascript")
			w.Write(standin)
		} else if f, ok := files[r.URL.Path]; ok {
			w.Header().Set("Content-Type", "text/html")
			io.WriteString(w, "<!DOCTYPE html><body>"+f)
		} else {
			http.NotFound(w, r)
		}
	}))
	defer s.Close()
	for name := range files {
		t.Run(name[1:], func(t *testing.T) {
			p, err := b.Page(proto.TargetCreateTarget{URL: s.URL + name})
			if err != nil {
				t.Fatal(err)
			}
			defer p.Close()
			p = p.Timeout(20 * time.Second)
			if ok, err := Supported(p); err != nil || !ok {
				t.Fatalf("supported: %v %v", ok, err)
			}
			r, err := PDF(p, nil)
			if name == "/failed" {
				if err == nil || !strings.Contains(err.Error(), "wrong hook") {
					t.Fatalf("error: %v", err)
				}
				return
			}
			if err != nil {
				t.Fatal(err)
			}
			if n := pages(t, r); n != 2 {
				t.Fatalf("%d pages, not 2", n)
			}
		})
	}
}

// A blurred box, an inch wide with its blur, is an image as wide as the resolution.
func TestRasterDPI(t *testing.T) {
	width := func(dpi ...string) int {
		p, err := open(t, dpi...).Page(proto.TargetCreateTarget{URL: "data:text/html,<div style='width:1in;height:1in;background:red;filter:blur(1px)'>"})
		if err != nil {
			t.Fatal(err)
		}
		r, err := PDF(p.Timeout(20*time.Second), nil)
		if err != nil {
			t.Fatal(err)
		}
		b, err := io.ReadAll(r)
		if err != nil {
			t.Fatal(err)
		}
		m := regexp.MustCompile(`/Width (\d+)`).FindSubmatch(b)
		if m == nil {
			t.Fatal("no image")
		}
		w, _ := strconv.Atoi(string(m[1]))
		return w
	}
	normal := width()
	if normal < 300 || normal > 330 {
		t.Fatalf("%d pixels without the switch", normal)
	}
	for dpi, want := range map[string]int{"150": normal / 2, "600": normal * 2, "x": normal} {
		if w := width(dpi); w < want-4 || w > want+4 {
			t.Errorf("%s: %d pixels, not about %d", dpi, w, want)
		}
	}
}
