# Open Model Vault

**A catalog of open-weight models plus a small tool to download, verify and back them up, so you keep what you rely on even if a platform changes.**

🇬🇧 English · [🇩🇪 Deutsch](README.de.md)

![python](https://img.shields.io/badge/python-3.8%2B-1d1d1f?style=flat-square) ![dependencies](https://img.shields.io/badge/dependencies-0-1d1d1f?style=flat-square) ![license](https://img.shields.io/badge/license-MIT-1d1d1f?style=flat-square)

## The idea

Model weights are far too big for a Git repository (GitHub rejects files over 100 MB; a 7B model at 4-bit is about 4.5 GB, a 70B model about 40 GB). So this repo does **not** contain weights. It contains:

1. **A catalog** ([docs/catalog.md](docs/catalog.md)) with license, size and memory estimates per model.
2. **A downloader** that lists a model's files first, downloads with resume, tries mirror endpoints, and verifies SHA-256 checksums.
3. **A verifier** that checks your backup folder later against its `SHA256SUMS` (compatible with `sha256sum -c`).
4. **A fit check** that tells you what runs on your GPU or RAM.

Your backup lives on **your** disk: an external drive or a NAS. Stdlib only, no `pip install`.

## Quick start

```bash
git clone https://github.com/algebrainx/open-model-vault && cd open-model-vault
python -m vault list                       # all catalog models
python -m vault list --tag code --max-params 8
python -m vault search apache              # find models by word (id, name, license, tag, note)
python -m vault fit --memory 8             # what fits into 8 GB of VRAM/RAM (4-bit)
python -m vault pull qwen2.5-7b-instruct   # shows files and total size, downloads NOTHING yet
python -m vault pull qwen2.5-7b-instruct --yes --out /mnt/backup/models
python -m vault verify /mnt/backup/models/Qwen__Qwen2.5-7B-Instruct
```

- `pull` always prints the total size first and needs `--yes` to start. Check disk space and the **license** before you do.
- Any repo works: `python -m vault pull someuser/some-model-GGUF --repo --include "*Q4_K_M*.gguf"`.
- Gated models (Llama, Gemma) need an accepted license on the source site and `HF_TOKEN` in your environment.
- Mirrors: `--endpoint https://mirror.example --endpoint https://huggingface.co` (the first one is used for the file list; each file falls back to the next endpoint on failure).
- Interrupted downloads resume. A file with a wrong checksum is deleted, never kept.

## Backup advice

- Keep **two copies on two different media** (for example external SSD and NAS), plus one off-site if the models matter to you.
- Back up the weights **and** the tokenizer/config files; `pull` takes the whole repo unless you narrow it with `--include`.
- Run `vault verify` every few months. Disks rot silently.
- Keep the license text of each model next to its files.

## Honest limits

- The starter catalog has ten well-known models that I could describe with confidence. **It does not claim to be "the best models"**: that changes every few weeks. Add newer ones by editing `data/models.json` and running `python -m vault catalog --write` (see [CONTRIBUTING.md](CONTRIBUTING.md)).
- File sizes in the catalog are **estimates** from the parameter count. The real sizes and checksums come from the source when you pull.
- Checksums are only as trustworthy as the source that publishes them; they detect corruption, not a malicious upload.
- Whether you may copy or redistribute a model depends on its license. This tool downloads for **your own** use. It is not legal advice.
- Tested against a local fake server; large real downloads depend on your network and the source's rate limits.

## Tests

```bash
python -m unittest discover -s tests
```

## License

MIT for the code. Every model has its own license.
