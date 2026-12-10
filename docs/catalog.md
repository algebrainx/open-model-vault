# Model catalog

Generated from `data/models.json` (`python -m vault catalog --write`). Sizes are **estimates** from parameter count; the real file list and checksums are read from the source when you pull.

Memory = weights + ~1.5 GB for context and runtime (rough).

| Model | Params | License | Tags | ~Q4 file | ~Q4 memory | ~Q8 memory | Source | Note |
|---|---|---|---|---|---|---|---|---|
| Qwen2.5 1.5B Instruct | 1.5B | Apache-2.0 | chat, small | 0.9 GB | 2.4 GB | 3.1 GB | [Qwen/Qwen2.5-1.5B-Instruct](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct) | Runs on almost any laptop or single-board computer. |
| Phi-3.5 mini Instruct | 3.8B | MIT | chat, small, reasoning | 2.3 GB | 3.8 GB | 5.5 GB | [microsoft/Phi-3.5-mini-instruct](https://huggingface.co/microsoft/Phi-3.5-mini-instruct) | Small model with a permissive license. |
| Mistral 7B Instruct v0.3 | 7.25B | Apache-2.0 | chat | 4.3 GB | 5.8 GB | 9.2 GB | [mistralai/Mistral-7B-Instruct-v0.3](https://huggingface.co/mistralai/Mistral-7B-Instruct-v0.3) | European model, supports tool calling. |
| DeepSeek-R1 Distill Qwen 7B | 7.6B | MIT | reasoning | 4.6 GB | 6.1 GB | 9.6 GB | [deepseek-ai/DeepSeek-R1-Distill-Qwen-7B](https://huggingface.co/deepseek-ai/DeepSeek-R1-Distill-Qwen-7B) | Distilled reasoning model, writes out its thinking. |
| Qwen2.5 7B Instruct | 7.6B | Apache-2.0 | chat | 4.6 GB | 6.1 GB | 9.6 GB | [Qwen/Qwen2.5-7B-Instruct](https://huggingface.co/Qwen/Qwen2.5-7B-Instruct) | Good all-rounder for 8 GB GPUs at 4-bit. |
| Qwen2.5 Coder 7B Instruct | 7.6B | Apache-2.0 | code | 4.6 GB | 6.1 GB | 9.6 GB | [Qwen/Qwen2.5-Coder-7B-Instruct](https://huggingface.co/Qwen/Qwen2.5-Coder-7B-Instruct) | Code-focused variant. |
| Llama 3.1 8B Instruct | 8B | Llama 3.1 Community License (gated) | chat | 4.8 GB | 6.3 GB | 10.0 GB | [meta-llama/Llama-3.1-8B-Instruct](https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct) | Needs an accepted license and HF_TOKEN. Read the redistribution terms. |
| Gemma 2 9B it | 9.2B | Gemma Terms of Use (gated) | chat | 5.5 GB | 7.0 GB | 11.3 GB | [google/gemma-2-9b-it](https://huggingface.co/google/gemma-2-9b-it) | Needs an accepted license and HF_TOKEN. |
| Qwen2.5 14B Instruct | 14.7B | Apache-2.0 | chat | 8.8 GB | 10.3 GB | 17.1 GB | [Qwen/Qwen2.5-14B-Instruct](https://huggingface.co/Qwen/Qwen2.5-14B-Instruct) | Fits 12 to 16 GB GPUs at 4-bit. |
| Qwen2.5 32B Instruct | 32.5B | Apache-2.0 | chat, reasoning | 19.5 GB | 21.0 GB | 36.0 GB | [Qwen/Qwen2.5-32B-Instruct](https://huggingface.co/Qwen/Qwen2.5-32B-Instruct) | Needs about 24 GB at 4-bit. |
