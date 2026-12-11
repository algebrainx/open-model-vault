import hashlib, json, os, sys, tempfile, threading, unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from vault import catalog, fetch
from vault.__main__ import main

BLOB = os.urandom(300_000)
SMALL = b"{}"


def sha(b):
    return hashlib.sha256(b).hexdigest()


class Handler(BaseHTTPRequestHandler):
    bad = False

    def log_message(self, *a):
        pass

    def do_GET(self):
        if self.path.startswith("/api/models/org/model/tree/main"):
            body = json.dumps([
                {"type": "file", "path": "config.json", "size": len(SMALL)},
                {"type": "file", "path": "sub/model.gguf", "size": len(BLOB), "lfs": {"oid": sha(BLOB), "size": len(BLOB)}},
                {"type": "directory", "path": "sub"},
            ]).encode()
            self.send_response(200); self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body); return
        data = {"/org/model/resolve/main/config.json": SMALL, "/org/model/resolve/main/sub/model.gguf": BLOB}.get(self.path)
        if data is None:
            self.send_response(404); self.end_headers(); return
        if Handler.bad and self.path.endswith(".gguf"):
            data = b"x" * len(data)
        start = 0
        rng = self.headers.get("Range")
        if rng:
            start = int(rng.split("=")[1].split("-")[0])
        part = data[start:]
        self.send_response(206 if start else 200)
        self.send_header("Content-Length", str(len(part)))
        self.end_headers()
        self.wfile.write(part)


class Base(unittest.TestCase):
    def setUp(self):
        Handler.bad = False
        self.srv = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.ep = "http://127.0.0.1:%d" % self.srv.server_address[1]
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        self.srv.shutdown()


class CatalogT(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(catalog.validate(catalog.load()), [])

    def test_size_estimates(self):
        self.assertAlmostEqual(catalog.size_gb(8, "q8_0"), 8.5, places=1)
        self.assertTrue(catalog.fits(7.6, "q4_k_m", 8))
        self.assertFalse(catalog.fits(32.5, "q4_k_m", 16))

    def test_catalog_doc_in_sync(self):
        path = os.path.join(catalog.ROOT, "docs", "catalog.md")
        self.assertEqual(open(path, encoding="utf-8").read(), catalog.render(catalog.load()))

    def test_validate_errors(self):
        d = catalog.load()
        d["models"].append(dict(d["models"][0], tags=["nope"], hf="bad"))
        errs = catalog.validate(d)
        self.assertTrue(any("duplicate" in e for e in errs))
        self.assertTrue(any("unknown tag" in e for e in errs))


class FetchT(Base):
    def test_list_select(self):
        files = fetch.list_files("org/model", self.ep)
        self.assertEqual([f["path"] for f in files], ["config.json", "sub/model.gguf"])
        self.assertEqual([f["path"] for f in fetch.select(files, ["*.gguf"])], ["sub/model.gguf"])

    def test_pull_verify_and_skip(self):
        files = fetch.list_files("org/model", self.ep)
        res = dict(fetch.pull("org/model", self.tmp, [self.ep], files))
        self.assertEqual(res, {"config.json": "ok", "sub/model.gguf": "ok"})
        self.assertEqual(fetch.write_manifest(self.tmp, files), 2)
        self.assertEqual(fetch.verify(self.tmp), (["config.json", "sub/model.gguf"], [], []))
        again = dict(fetch.pull("org/model", self.tmp, [self.ep], files))
        self.assertEqual(again["sub/model.gguf"], "skipped")

    def test_resume(self):
        dest = os.path.join(self.tmp, "m.gguf")
        open(dest + ".part", "wb").write(BLOB[:100_000])
        fetch.download(self.ep + "/org/model/resolve/main/sub/model.gguf", dest, len(BLOB))
        self.assertEqual(open(dest, "rb").read(), BLOB)

    def test_checksum_mismatch_removes_file(self):
        Handler.bad = True
        files = fetch.list_files("org/model", self.ep)
        res = dict(fetch.pull("org/model", self.tmp, [self.ep], files))
        self.assertIn("mismatch", res["sub/model.gguf"])
        self.assertFalse(os.path.exists(os.path.join(self.tmp, "sub", "model.gguf")))

    def test_mirror_fallback(self):
        files = fetch.list_files("org/model", self.ep)
        res = dict(fetch.pull("org/model", self.tmp, ["http://127.0.0.1:1", self.ep], files))
        self.assertEqual(res["sub/model.gguf"], "ok")

    def test_verify_detects_corruption_and_missing(self):
        files = fetch.list_files("org/model", self.ep)
        fetch.pull("org/model", self.tmp, [self.ep], files)
        fetch.write_manifest(self.tmp, files)
        open(os.path.join(self.tmp, "sub", "model.gguf"), "ab").write(b"x")
        os.remove(os.path.join(self.tmp, "config.json"))
        ok, bad, missing = fetch.verify(self.tmp)
        self.assertEqual((bad, missing), (["sub/model.gguf"], ["config.json"]))


class CliT(Base):
    def test_pull_requires_yes_and_downloads(self):
        out = os.path.join(self.tmp, "out")
        self.assertEqual(main(["pull", "org/model", "--repo", "--out", out, "--endpoint", self.ep]), 0)
        self.assertFalse(os.path.exists(out))
        self.assertEqual(main(["pull", "org/model", "--repo", "--out", out, "--endpoint", self.ep, "--yes"]), 0)
        folder = os.path.join(out, "org__model")
        self.assertEqual(main(["verify", folder]), 0)
        open(os.path.join(folder, "config.json"), "w").write("changed")
        self.assertEqual(main(["verify", folder]), 1)

    def test_unknown_model_and_list_fit(self):
        self.assertEqual(main(["pull", "nope"]), 2)
        self.assertEqual(main(["list", "--tag", "code"]), 0)
        self.assertEqual(main(["fit", "--memory", "8"]), 0)

    def test_search(self):
        data = catalog.load()
        ids = [m["id"] for m in catalog.search(data, "CODE")]
        self.assertTrue(ids and all("code" in " ".join(catalog.find(data, i)["tags"] + [i, catalog.find(data, i)["name"], catalog.find(data, i)["note"], catalog.find(data, i)["family"]]).lower() for i in ids))
        self.assertEqual(catalog.search(data, "no-such-model-xyz"), [])
        self.assertEqual(main(["search", "code"]), 0)
        self.assertEqual(main(["search", "no-such-model-xyz"]), 1)


if __name__ == "__main__":
    unittest.main()
