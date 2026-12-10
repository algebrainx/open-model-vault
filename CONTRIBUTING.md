# Contributing

Add a model to `data/models.json` (id, name, family, params_b, license, gated, hf, tags, note), then run:

```
python -m vault catalog --write
python -m unittest discover -s tests
```

Only add models you have checked yourself: the Hugging Face repo exists, the license is stated correctly, and gated is accurate. Do not add file sizes or checksums by hand; they are read at pull time.
