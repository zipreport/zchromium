package main

import (
	"bytes"
	"context"
	"net/http"
	"net/http/httptest"
	"os"
	"path/filepath"
	"regexp"
	"strings"
	"testing"
	"time"
)

func TestConvert(t *testing.T) {
	if os.Getenv("ZCHROMIUM_BIN") == "" {
		t.Skip("ZCHROMIUM_BIN is not set")
	}
	s := httptest.NewServer(http.NotFoundHandler())
	defer s.Close()
	const late = `<script>setTimeout(() => { document.body.insertAdjacentHTML('beforeend', '<p style="break-before:page">B'); window.done = true }, 700)</script>`
	for name, c := range map[string]struct {
		html, address, wait string
		pages               int
		message, err        string
	}{
		"plain":       {html: `<h1>A</h1><p style="break-before:page">B`, pages: 2},
		"late":        {html: `<p>A` + late, wait: "window.done", pages: 2},
		"not waited":  {html: `<p>A` + late, pages: 1},
		"never ready": {html: `<p>A`, wait: "window.done", err: "was not ready after"},
		"script":      {html: `<p>A<script>throw new Error('oh no')</script>`, pages: 1, message: "oh no"},
		"picture":     {html: `<p>A<img src="none.png">`, pages: 1, message: "none.png"},
		"no file":     {address: "none.html", err: "no such file"},
		"status":      {address: s.URL, err: "status 404"},
		"no server":   {address: "http://127.0.0.1:1/", err: "ERR_"},
	} {
		t.Run(name, func(t *testing.T) {
			dir := t.TempDir()
			in, out := c.address, filepath.Join(dir, "out.pdf")
			if in == "" {
				in = filepath.Join(dir, "a page #1 100%.html")
				if err := os.WriteFile(in, []byte("<!DOCTYPE html><title>T</title><body>"+c.html), 0o644); err != nil {
					t.Fatal(err)
				}
			}
			var messages bytes.Buffer
			o := options{timeout: 20 * time.Second, wait: c.wait, dpi: 300, noSandbox: os.Geteuid() == 0}
			if name == "never ready" {
				o.timeout = 2 * time.Second
			}
			err := convert(context.Background(), in, out, o, &messages)
			if c.err != "" {
				if err == nil || !strings.Contains(err.Error(), c.err) {
					t.Fatalf("error: %v", err)
				}
				if _, err := os.Stat(out); err == nil {
					t.Fatal("there is a file")
				}
				return
			}
			if err != nil {
				t.Fatal(err)
			}
			b, err := os.ReadFile(out)
			if err != nil {
				t.Fatal(err)
			}
			if n := len(regexp.MustCompile(`/Type\s*/Page\b`).FindAll(b, -1)); n != c.pages {
				t.Errorf("%d pages, not %d", n, c.pages)
			}
			if !strings.Contains(messages.String(), c.message) || c.message == "" && messages.Len() > 0 {
				t.Errorf("messages: %q", messages.String())
			}
		})
	}
}
