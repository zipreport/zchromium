package zchromium

import (
	"archive/tar"
	"compress/gzip"
	"context"
	"crypto/sha256"
	"encoding/hex"
	"errors"
	"fmt"
	"io"
	"net/http"
	"os"
	"path/filepath"
	"runtime"

	"github.com/go-rod/rod/lib/launcher"
)

// Version is the version of Chromium that the browser is made from.
const Version = "159.0.8154.112"

// release is the tag of the build: the version, and a number that grows with each build of it.
const release = Version + "-1"

const (
	archive = "zchromium-" + Version + "-linux-x64"
	source  = "https://github.com/zipreport/zchromium/releases/download/" + release + "/" + archive + ".tar.gz"
)

// checksum is the SHA-256 of the archive.
var checksum = "aef95d61631a1d143510db1ed15ef721c8589ffb64dc76fc30a690f169b15793"

// Path returns the browser, and downloads it when it is not there yet.
//
// ZCHROMIUM_BIN names a browser to use instead. ZCHROMIUM_URL names another place to download the same archive from.
// The browser is kept in the cache folder of rod.
func Path(ctx context.Context) (string, error) {
	if bin := os.Getenv("ZCHROMIUM_BIN"); bin != "" {
		return bin, nil
	}
	if runtime.GOOS != "linux" || runtime.GOARCH != "amd64" {
		return "", fmt.Errorf("zchromium: no browser for %s/%s, set ZCHROMIUM_BIN", runtime.GOOS, runtime.GOARCH)
	}
	dir := filepath.Join(launcher.DefaultBrowserDir, archive+"-"+checksum[:12])
	bin := filepath.Join(dir, "headless_shell")
	if _, err := os.Stat(bin); err == nil {
		return bin, nil
	}
	url := source
	if u := os.Getenv("ZCHROMIUM_URL"); u != "" {
		url = u
	}
	if err := download(ctx, url, dir); err != nil {
		return "", fmt.Errorf("zchromium: download %s: %w", url, err)
	}
	return bin, nil
}

func download(ctx context.Context, url, dir string) error {
	if err := os.MkdirAll(filepath.Dir(dir), 0o755); err != nil {
		return err
	}
	tmp, err := os.MkdirTemp(filepath.Dir(dir), "zchromium-*")
	if err != nil {
		return err
	}
	defer os.RemoveAll(tmp)

	file, err := os.Create(filepath.Join(tmp, "archive"))
	if err != nil {
		return err
	}
	defer file.Close()
	if err := fetch(ctx, url, file); err != nil {
		return err
	}
	if _, err := file.Seek(0, io.SeekStart); err != nil {
		return err
	}
	if err := extract(file, tmp); err != nil {
		return err
	}
	// Another process can have put it there in the meantime.
	if err := os.Rename(filepath.Join(tmp, archive), dir); err != nil && !errors.Is(err, os.ErrExist) {
		return err
	}
	return nil
}

// fetch writes the archive to the file, and fails when it is not the one of this version.
func fetch(ctx context.Context, url string, file io.Writer) error {
	req, err := http.NewRequestWithContext(ctx, http.MethodGet, url, nil)
	if err != nil {
		return err
	}
	resp, err := http.DefaultClient.Do(req)
	if err != nil {
		return err
	}
	defer resp.Body.Close()
	if resp.StatusCode != http.StatusOK {
		return errors.New(resp.Status)
	}
	sum := sha256.New()
	if _, err := io.Copy(io.MultiWriter(file, sum), resp.Body); err != nil {
		return err
	}
	if s := hex.EncodeToString(sum.Sum(nil)); s != checksum {
		return fmt.Errorf("the SHA-256 is %s, not %s", s, checksum)
	}
	return nil
}

func extract(r io.Reader, dir string) error {
	z, err := gzip.NewReader(r)
	if err != nil {
		return err
	}
	for t := tar.NewReader(z); ; {
		h, err := t.Next()
		if err == io.EOF {
			return nil
		}
		if err != nil {
			return err
		}
		if !filepath.IsLocal(h.Name) {
			return fmt.Errorf("%q is outside the archive", h.Name)
		}
		path := filepath.Join(dir, h.Name)
		switch h.Typeflag {
		case tar.TypeDir:
			err = os.MkdirAll(path, 0o755)
		case tar.TypeReg:
			err = write(path, t, h.FileInfo().Mode().Perm())
		default:
			err = fmt.Errorf("%q is not a file or a folder", h.Name)
		}
		if err != nil {
			return err
		}
	}
}

func write(path string, r io.Reader, mode os.FileMode) error {
	if err := os.MkdirAll(filepath.Dir(path), 0o755); err != nil {
		return err
	}
	f, err := os.OpenFile(path, os.O_CREATE|os.O_EXCL|os.O_WRONLY, mode)
	if err != nil {
		return err
	}
	if _, err := io.Copy(f, r); err != nil {
		f.Close()
		return err
	}
	return f.Close()
}
