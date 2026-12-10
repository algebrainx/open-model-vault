"""Download model repositories with resume, mirrors and SHA-256 verification (stdlib only)."""
import fnmatch, hashlib, json, os, urllib.error, urllib.parse, urllib.request

DEFAULT_ENDPOINT = "https://huggingface.co"
CHUNK = 1 << 20


def _req(url, token=None, headers=None):
    h = {"User-Agent": "open-model-vault"}
    if token:
        h["Authorization"] = "Bearer " + token
    h.update(headers or {})
    return urllib.request.Request(url, headers=h)


def list_files(repo, endpoint=DEFAULT_ENDPOINT, token=None, revision="main"):
    """Return [{path, size, sha256}] for all files in a repo (sha256 only for LFS files)."""
    out = []
    url = "%s/api/models/%s/tree/%s?recursive=true" % (endpoint.rstrip("/"), repo, revision)
    with urllib.request.urlopen(_req(url, token), timeout=30) as r:
        for e in json.load(r):
            if e.get("type") != "file":
                continue
            lfs = e.get("lfs") or {}
            out.append({"path": e["path"], "size": lfs.get("size", e.get("size", 0)), "sha256": lfs.get("oid")})
    return out


def select(files, include=None, exclude=None):
    inc = include or ["*"]
    exc = exclude or []
    return [f for f in files if any(fnmatch.fnmatch(f["path"], p) for p in inc)
            and not any(fnmatch.fnmatch(f["path"], p) for p in exc)]


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(CHUNK), b""):
            h.update(b)
    return h.hexdigest()


def download(url, dest, size=None, token=None, progress=None):
    """Download url to dest, resuming a partial '.part' file if the server supports ranges."""
    os.makedirs(os.path.dirname(dest) or ".", exist_ok=True)
    part = dest + ".part"
    have = os.path.getsize(part) if os.path.exists(part) else 0
    if size is not None and have > size:
        os.remove(part)
        have = 0
    headers = {"Range": "bytes=%d-" % have} if have else None
    try:
        resp = urllib.request.urlopen(_req(url, token, headers), timeout=60)
    except urllib.error.HTTPError as e:
        if e.code == 416 and size is not None and have == size:
            os.replace(part, dest)
            return
        raise
    with resp:
        mode = "ab" if have and resp.status == 206 else "wb"
        if mode == "wb":
            have = 0
        with open(part, mode) as f:
            while True:
                b = resp.read(CHUNK)
                if not b:
                    break
                f.write(b)
                have += len(b)
                if progress:
                    progress(have)
    os.replace(part, dest)


def pull(repo, outdir, endpoints, files, token=None, progress=None, revision="main"):
    """Download selected files from the first endpoint that works. Returns a list of results."""
    results = []
    for f in files:
        dest = os.path.join(outdir, *f["path"].split("/"))
        if os.path.exists(dest) and (f["sha256"] is None or sha256_file(dest) == f["sha256"]):
            results.append((f["path"], "skipped"))
            continue
        last = None
        for ep in endpoints:
            url = "%s/%s/resolve/%s/%s" % (ep.rstrip("/"), repo, revision, urllib.parse.quote(f["path"]))
            try:
                download(url, dest, f["size"], token, progress)
                last = None
                break
            except (urllib.error.URLError, OSError) as e:
                last = e
        if last is not None:
            results.append((f["path"], "failed: %s" % last))
            continue
        digest = sha256_file(dest)
        if f["sha256"] and digest != f["sha256"]:
            os.remove(dest)
            results.append((f["path"], "checksum mismatch, file removed"))
        else:
            f["sha256"] = f["sha256"] or digest
            results.append((f["path"], "ok"))
    return results


def write_manifest(outdir, files):
    """Write SHA256SUMS (compatible with `sha256sum -c`) for all files that exist."""
    lines = []
    for f in sorted(files, key=lambda x: x["path"]):
        p = os.path.join(outdir, *f["path"].split("/"))
        if os.path.exists(p):
            lines.append("%s  %s" % (f["sha256"] or sha256_file(p), f["path"]))
    with open(os.path.join(outdir, "SHA256SUMS"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines) + "\n")
    return len(lines)


def verify(outdir):
    """Check a directory against its SHA256SUMS. Returns (ok, bad, missing) lists."""
    ok, bad, missing = [], [], []
    with open(os.path.join(outdir, "SHA256SUMS"), encoding="utf-8") as fh:
        for line in fh:
            if not line.strip():
                continue
            digest, name = line.rstrip("\n").split("  ", 1)
            p = os.path.join(outdir, *name.split("/"))
            if not os.path.exists(p):
                missing.append(name)
            elif sha256_file(p) == digest:
                ok.append(name)
            else:
                bad.append(name)
    return ok, bad, missing
