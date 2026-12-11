"""Model catalog: load, validate, estimate memory, render Markdown."""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Approximate bits per weight, including quantization scales.
QUANTS = {"q4_k_m": 4.8, "q5_k_m": 5.7, "q8_0": 8.5, "fp16": 16.0}
TAGS = {"chat", "code", "reasoning", "small"}


def load(path=None):
    with open(path or os.path.join(ROOT, "data", "models.json"), encoding="utf-8") as f:
        return json.load(f)


def validate(data):
    errs, ids = [], set()
    for m in data["models"]:
        mid = m.get("id", "?")
        if mid in ids:
            errs.append("duplicate id " + mid)
        ids.add(mid)
        for k in ("id", "name", "family", "params_b", "license", "gated", "hf", "tags", "note"):
            if k not in m:
                errs.append("%s: missing %s" % (mid, k))
        if not isinstance(m.get("params_b"), (int, float)) or m.get("params_b", 0) <= 0:
            errs.append(mid + ": params_b must be a positive number")
        for t in m.get("tags", []):
            if t not in TAGS:
                errs.append("%s: unknown tag %s" % (mid, t))
        if "/" not in str(m.get("hf", "")):
            errs.append(mid + ": hf must be 'owner/name'")
    return errs


def size_gb(params_b, quant):
    """Estimated file size in GB (decimal) for a quantization."""
    return params_b * QUANTS[quant] / 8


def memory_gb(params_b, quant, overhead=1.5):
    """Rough memory to run: weights plus a fixed allowance for context and runtime."""
    return size_gb(params_b, quant) + overhead


def fits(params_b, quant, memory):
    return memory_gb(params_b, quant) <= memory


def find(data, mid):
    for m in data["models"]:
        if m["id"] == mid:
            return m
    raise KeyError(mid)


def search(data, query):
    """Models whose id, name, family, license, tags or note contain every word of query."""
    words = query.lower().split()
    out = []
    for m in data["models"]:
        hay = " ".join([m["id"], m["name"], m["family"], m["license"], m["note"]] + list(m["tags"])).lower()
        if all(w in hay for w in words):
            out.append(m)
    return sorted(out, key=lambda m: (m["params_b"], m["name"].lower()))


def render(data):
    ms = sorted(data["models"], key=lambda m: (m["params_b"], m["name"].lower()))
    out = ["# Model catalog\n",
           "Generated from `data/models.json` (`python -m vault catalog --write`). Sizes are **estimates** from parameter count; the real file list and checksums are read from the source when you pull.\n",
           "Memory = weights + ~1.5 GB for context and runtime (rough).\n",
           "| Model | Params | License | Tags | ~Q4 file | ~Q4 memory | ~Q8 memory | Source | Note |",
           "|---|---|---|---|---|---|---|---|---|"]
    for m in ms:
        lic = m["license"] + (" (gated)" if m["gated"] else "")
        out.append("| %s | %gB | %s | %s | %.1f GB | %.1f GB | %.1f GB | [%s](https://huggingface.co/%s) | %s |" % (
            m["name"], m["params_b"], lic, ", ".join(m["tags"]), size_gb(m["params_b"], "q4_k_m"),
            memory_gb(m["params_b"], "q4_k_m"), memory_gb(m["params_b"], "q8_0"), m["hf"], m["hf"], m["note"]))
    return "\n".join(out) + "\n"
