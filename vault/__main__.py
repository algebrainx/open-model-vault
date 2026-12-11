import argparse, os, sys

from . import __version__, catalog, fetch


def human(n):
    for u in ("B", "KB", "MB", "GB", "TB"):
        if n < 1000 or u == "TB":
            return "%.1f %s" % (n, u) if u != "B" else "%d B" % n
        n /= 1000.0


def main(argv=None):
    p = argparse.ArgumentParser(prog="vault", description="Catalog, download, verify and back up open-weight models.")
    p.add_argument("--version", action="version", version=__version__)
    sub = p.add_subparsers(dest="cmd", required=True)

    l = sub.add_parser("list", help="list catalog models")
    l.add_argument("--tag")
    l.add_argument("--max-params", type=float)

    q = sub.add_parser("search", help="search the catalog by id, name, family, license, tag or note")
    q.add_argument("query", nargs="+", help="words; all must match")

    f = sub.add_parser("fit", help="which models fit into your memory")
    f.add_argument("--memory", type=float, required=True, help="VRAM or free RAM in GB")
    f.add_argument("--quant", default="q4_k_m", choices=list(catalog.QUANTS))

    c = sub.add_parser("catalog", help="render docs/catalog.md from the catalog")
    c.add_argument("--write", action="store_true")
    c.add_argument("--check", action="store_true")

    d = sub.add_parser("pull", help="download a model repository (needs --yes after you saw the size)")
    d.add_argument("model", help="catalog id, or owner/name with --repo")
    d.add_argument("--repo", action="store_true", help="treat 'model' as a Hugging Face repo id")
    d.add_argument("--out", default="models")
    d.add_argument("--include", action="append", help="glob, e.g. '*Q4_K_M*.gguf' (repeatable)")
    d.add_argument("--exclude", action="append")
    d.add_argument("--endpoint", action="append", help="mirror base URL, repeatable; first is used for the file list")
    d.add_argument("--yes", action="store_true", help="really download")

    v = sub.add_parser("verify", help="check a folder against its SHA256SUMS")
    v.add_argument("dir")

    a = p.parse_args(argv)

    if a.cmd == "list":
        for m in sorted(catalog.load()["models"], key=lambda m: m["params_b"]):
            if a.tag and a.tag not in m["tags"]:
                continue
            if a.max_params and m["params_b"] > a.max_params:
                continue
            print("%-22s %6gB  %-12s ~%.1f GB (Q4)  %s" % (m["id"], m["params_b"], m["license"], catalog.size_gb(m["params_b"], "q4_k_m"), ",".join(m["tags"])))
        return 0

    if a.cmd == "search":
        hits = catalog.search(catalog.load(), " ".join(a.query))
        print("%d match(es):" % len(hits))
        for m in hits:
            print("%-22s %6gB  %-12s %s" % (m["id"], m["params_b"], m["license"], m["hf"]))
        return 0 if hits else 1

    if a.cmd == "fit":
        ok = [m for m in catalog.load()["models"] if catalog.fits(m["params_b"], a.quant, a.memory)]
        print("%d model(s) fit into %g GB at %s:" % (len(ok), a.memory, a.quant))
        for m in sorted(ok, key=lambda m: -m["params_b"]):
            print("  %-22s needs ~%.1f GB" % (m["id"], catalog.memory_gb(m["params_b"], a.quant)))
        return 0

    if a.cmd == "catalog":
        text = catalog.render(catalog.load())
        path = os.path.join(catalog.ROOT, "docs", "catalog.md")
        if a.check:
            cur = open(path, encoding="utf-8").read() if os.path.exists(path) else None
            if cur != text:
                print("docs/catalog.md is out of date")
                return 1
            return 0
        if a.write:
            os.makedirs(os.path.dirname(path), exist_ok=True)
            open(path, "w", encoding="utf-8", newline="\n").write(text)
            print("wrote", path)
        else:
            print(text)
        return 0

    if a.cmd == "pull":
        data = catalog.load()
        repo = a.model if a.repo else None
        if repo is None:
            try:
                m = catalog.find(data, a.model)
            except KeyError:
                print("unknown model id: %s (see `vault list`)" % a.model, file=sys.stderr)
                return 2
            repo = m["hf"]
        endpoints = a.endpoint or [fetch.DEFAULT_ENDPOINT]
        token = os.environ.get("HF_TOKEN")
        try:
            files = fetch.select(fetch.list_files(repo, endpoints[0], token), a.include, a.exclude)
        except Exception as e:
            print("could not list %s: %s" % (repo, e), file=sys.stderr)
            return 2
        total = sum(x["size"] for x in files)
        print("%s: %d file(s), %s" % (repo, len(files), human(total)))
        if not a.yes:
            for x in files[:20]:
                print("  %-60s %s" % (x["path"], human(x["size"])))
            print("Nothing downloaded. Re-run with --yes to start (check your disk space and the model license first).")
            return 0
        out = os.path.join(a.out, repo.replace("/", "__"))
        for path, status in fetch.pull(repo, out, endpoints, files, token):
            print("  %-60s %s" % (path, status))
        n = fetch.write_manifest(out, files)
        print("wrote SHA256SUMS with %d entries in %s" % (n, out))
        return 0

    if a.cmd == "verify":
        try:
            ok, bad, missing = fetch.verify(a.dir)
        except OSError as e:
            print("cannot read SHA256SUMS: %s" % e, file=sys.stderr)
            return 2
        print("ok: %d  corrupt: %d  missing: %d" % (len(ok), len(bad), len(missing)))
        for n in bad:
            print("  CORRUPT", n)
        for n in missing:
            print("  MISSING", n)
        return 1 if (bad or missing) else 0


if __name__ == "__main__":
    sys.exit(main())
