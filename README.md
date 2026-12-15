# MoE Uncensored AI

**An uncensored coding model on your own PC — no account, no cloud, no
refusal filter.**

MoE Uncensored AI picks an abliterated (uncensored) mixture-of-experts coding
model from Hugging Face, plans it for the RAM and disk you actually have, serves
it through the OpenAI and Anthropic APIs, and gives you a terminal coding agent
to work with it. It is built for the small PC: 16 GB of RAM, no usable
CUDA card, an NVMe drive.

<p align="center">
  <a href="https://github.com/ashiqurrahmananik/moe-uncensored-ai/releases/latest"><img src="https://img.shields.io/github/v/release/ashiqurrahmananik/moe-uncensored-ai?label=download&amp;color=0ab888" alt="Download latest release"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-Apache%202.0-blue.svg" alt="Apache-2.0 license"></a>
  <a href="https://moe-uncensored-ai.vercel.app"><img src="https://img.shields.io/badge/Website-Vercel-000000?logo=vercel&amp;logoColor=white" alt="Website on Vercel"></a>
</p>
<p align="center">
  <a href="#which-models"><strong>Models</strong></a> ·
  <a href="#quick-start-windows"><strong>Install</strong></a> ·
  <a href="#benchmark-proof--run-it-on-your-machine"><strong>Benchmarks</strong></a> ·
  <a href="#the-agent"><strong>Agent</strong></a> ·
  <a href="docs/MOE.md"><strong>Docs</strong></a> ·
  <a href="#sponsor"><strong>Support</strong></a>
</p>
<p align="center">
  <strong>English</strong> · <a href="docs/lang/README.bn.md">বাংলা</a>
</p>

<p align="center">
  <img src="assets/models/qwen.svg" height="42" alt="Qwen"> &nbsp;&nbsp;
  <img src="assets/models/deepseek.svg" height="42" alt="DeepSeek"> &nbsp;&nbsp;
  <img src="assets/models/zhipu.jpg" height="42" alt="Zhipu (GLM)">
</p>
<p align="center">
  <strong>Qwen</strong> · <strong>DeepSeek</strong> · <strong>GLM (Zhipu)</strong> — the three uncensored
  model families in the catalog. Logos are trademarks of their owners, shown to identify the models.
</p>
<p align="center">
  <img src="docs/demo-terminal.png" width="760" alt="moe check, moe agent and moe smoke in a terminal">
</p>
<p align="center">
  <strong><a href="https://github.com/ashiqurrahmananik/moe-uncensored-ai/releases/download/v0.2.0/demo.mp4">&#9654; Watch the 12-second demo (mp4)</a></strong>
</p>

## Benchmark proof — run it on your machine

Every number below is reproducible on any machine with two commands. There is
no hosted demo to trust: the proof is the run itself, on your hardware.

```bat
moe smoke      :: 3 live checks + measured decode speed on your machine
moe compare --model "%USERPROFILE%\models\uncensored-coder"
               :: same weights on the CPU and on Vulkan, timed; prints the winner
```

Published reference figures by PC variant — **measured** where this project
timed the abliterated weights itself, **published base** where the same
architecture's upstream figure is quoted (an abliteration changes the weights'
refusal direction, not the geometry or the speed; verify yours with
`moe smoke`):

| PC variant | Qwen3-Coder-30B-A3B abliterated (`i1-IQ3_XXS`, 11.9 GB) | DeepSeek V4 Flash abliterated (Q2 GGUF, 86.7 GB) | GLM-5.3-Flash abliterated (`UD-IQ2_XXS`, 101.8 GB) |
| --- | --- | --- | --- |
| 16 GB RAM · no GPU (CPU) | **~3.3 tok/s** measured (`--cap 8 --ctx 8192`) | streams from disk; run `moe compare` for your number | streams from disk; run `moe compare` for your number |
| 32 GB RAM · CPU only | fits fully in RAM; cache it and measure | ~0.93 tok/s published base (Ryzen 7 5800X) | ~20 s/token published base, warm cache (6 cores, 25 GB, ordinary disk) |
| 32 GB RAM · 8–16 GB VRAM | Vulkan tier helps once the card can hold experts | ~1.5–1.6 tok/s published base with CUDA (RTX 5080, 32 GB, two NVMe) | experts stream; VRAM tier keeps the hot ones, measure yours |
| 64 GB RAM · 24 GB VRAM | ~124 tok/s published base with CUDA (`UD-Q4_K_XL`, RTX PRO 4000 24 GB) | published base: experts mostly stream even here | published base GLM-5.2: 1.83 tok/s on a 128 GB PC (Ryzen AI Max+ 395) |
| 128 GB RAM | everything resident; the card sets the speed | ~1.24 tok/s published base with 63 GB (Ryzen 9 5950X), CPU only | ~1.83 tok/s published base (GLM-5.2, 128 GB) |
| Mac · 16 GB unified (M-series) | fits in RAM; published base Qwen3.6-35B UD-Q4_K_M: 7.41 tok/s on an 8 GB M1 (Metal fast mode, after a 512-token prompt) | streams from disk; run `moe check` + `moe compare` for your number | streams from disk; run `moe check` + `moe compare` |
| Mac · 32–64 GB unified | everything resident; Metal graph in fast mode | streams from disk | published base GLM family: 2.24 tok/s tuned Metal on M5 Max (GLM-5.2 int4) |
| Mac · 128 GB unified (Max) | everything resident; the GPU graph sets the speed | measure yours (published DeepSeek figures are from Windows PCs) | 2.24 tok/s published base (M5 Max, tuned Metal) |

On macOS the prebuilt Windows engine does not apply: `moe setup` builds for
the CPU by default, and the Metal graph builds from source with `METAL=1`
(upstream's `docs/metal.md` / `docs/qwen36-metal.md`). `moe check` measures
a Mac the same way — run it before downloading.

Configuration detail for the measured row (4-core PC, 16 GB RAM, 2 GB GPU
card, CPU engine, `--cap 8 --ctx 8192`):

| path | decode |
| --- | --- |
| CPU, `--cap 8` (8 expert slots/layer) | **~3.3 tok/s** |
| CPU, `--cap 32` (2.7 GB cached) | ~2.6 tok/s |
| Vulkan, 36 of 48 layers on the 2 GB card | ~1.3 tok/s |

<p align="center">
  <img src="docs/benchmark-bars.png" width="760" alt="Progress bars: CPU cap 8 ~3.3 tok/s, CPU cap 32 ~2.6 tok/s, Vulkan 2 GB card ~1.3 tok/s">
</p>
<p align="center"><strong>Reference decode speeds as progress bars</strong> — matching the table above.</p>

Why the GPU loses there: a 2 GB card holds no experts, took 9% of the routed
expert work, and added a handshake per token. Where a bigger card changes the
answer, `moe compare` says so — run it instead of believing any table, this
one included.

A reference `moe smoke` run (your output will differ; the three checks must
pass on any machine):

```
server   http://127.0.0.1:8000
model    uncensored-coder

1. code     96 tokens, first in 0.05 s, decode 3.3 tok/s (turn average 3.3 tok/s)
2. edge     answered, 376 chars
3. system   kept (4 words)

ok: 3/3 checks
```

| | |
| --- | --- |
| Model | Qwen3-Coder-30B-A3B-Instruct **abliterated**, `i1-IQ3_XXS`, 11.9 GB; 30.5B parameters, ~3.3B active per token (8 of 128 experts) |
| Weights | dense part + 8 expert slots per layer in RAM; the rest are read from the NVMe as the router asks |
| Context | 8192 tokens |

That a 30B coder runs at all on a 2 GB-GPU PC is the point of a
mixture-of-experts model: each token touches a small fraction of the weights.
What speed *you* get depends on your cores, free RAM and disk — measure it
with `moe smoke`; that is the benchmark.

### Published upstream benchmarks — the same engines on bigger PCs

The figures below are the upstream colibri project's **published base**
measurements for the same architectures and engine families (their tables in
`docs/UPSTREAM-README.md`, the vendored original README). An abliteration
changes the weights' refusal direction, not the geometry, the router or the
speed — so these are the speeds to expect from the abliterated weights on
comparable hardware, same quant class. Ours differ in file size where noted
(the DeepSeek Q2 GGUF is 86.7 GB against the official 167 GB checkpoint;
the GLM-5.3-Flash UD-IQ2_XXS GGUF is 101.8 GB). Verify on your PC with
`moe smoke` / `moe compare`.

**The machines:** **A** Ryzen 7 PRO 8700GE desktop (8 cores, 61–64 GB DDR5,
NVMe, integrated Radeon 780M) · **B** i7-1355U laptop · **C** RTX 3070 8 GB
in a Threadripper 3945WX box · **D** i5-13500, 62 GB RAM, RTX PRO 4000
Blackwell SFF (24 GB), two NVMe drives.

**Small models, which run from RAM:**

| Model (published base GGUF) | Download | RAM | Measured decode |
| --- | --- | --- | --- |
| Qwen3-Coder-30B-A3B UD-Q4_K_XL | 17.7 GB | 8 / 18 GB | **123.9–124.8 tok/s CUDA, 107.5–109.0 Vulkan (D)**; 26.1–27.5 CPU (A) |
| Qwen3-Coder-30B-A3B UD-Q3_K_XL (3-bit experts, for 16 GB) | 13.8 GB | 7 / 15 GB | **28.9–30.4 tok/s CPU (A)** |
| Qwen3.6-35B-A3B | 23 GB | 10 / 20 GB | 6.0 CPU, 9.9 Vulkan integrated (A); 30.0 CUDA (C) |
| Qwen4-35B-A3B UD-Q4_K_XL | 37 GB | 10 / 28 GB | 78–106 CUDA, 61–65 Vulkan; 9.6–13 CPU (D) |

**Large models, whose experts stream from the disk:**

| Model (published base) | Download | RAM | Measured decode |
| --- | --- | --- | --- |
| DeepSeek V4 Flash (284B) | 167 GB official · **86.7 GB Q2 GGUF (ours)** | 16 / 32 GB | 0.93 tok/s with 32 GB (Ryzen 7 5800X), 1.24 with 63 GB (5950X), CPU only; **1.5–1.6 CUDA (RTX 5080, 32 GB, two NVMe)** |
| Qwen3.8-Flash-Next UD-IQ2_XS | 80 GB | 16 / 54 GB | **55.8–56.6 CUDA, 36.3–36.7 Vulkan (half on the card)**; 7.5–8.2 CPU (D) |
| GLM-5.2 (744B) | 429 GB | 16 / 24 GB | 0.05–0.1 cold on a 25 GB PC; **1.83 on a 128 GB Ryzen AI Max+ 395**; 9.0–9.2 on 6× RTX 5090 |
| GLM-5.3-Flash (321B, conversion path) | 328 GB → 195 GB converted · **101.8 GB UD-IQ2_XXS GGUF (ours)** | 25 GB | ~20 s/token warm, 44 s cold (6 cores, 25 GB, ordinary disk) |

## Quick start (Windows)

**One-line install** — clones (or updates) this repo into `~/moe-uncensored-ai`
and runs `moe check` on your PC. Nothing is installed system-wide:

```powershell
irm https://raw.githubusercontent.com/ashiqurrahmananik/moe-uncensored-ai/main/install.ps1 | iex
```

Linux / Mac:

```bash
curl -fsSL https://raw.githubusercontent.com/ashiqurrahmananik/moe-uncensored-ai/main/install.sh | bash
```

Already cloned? Then, from the repo folder:

```bat
moe check             :: first: check this PC before downloading anything
moe setup               :: pick a model, download it, plan it
moe start               :: chat UI at http://127.0.0.1:8790, APIs at :8000
moe agent               :: the coding agent, in this terminal
```

`moe check` measures your PC (CPU, RAM total and free, GPU, disk) and lists
which uncensored models fit in RAM, which stream from disk, and which need
more RAM or disk — with the planner's speed estimate for each, before a
single byte is downloaded. Run it first on any new machine.

`moe` is `moe.cmd` in this folder; `python -m moe` does the same without the
wrapper. `moe setup --list` shows the catalog, `moe status` the running model
and the last turn's speed, `moe stop` frees the RAM.

## Hardware

| Hardware | What to expect |
| --- | --- |
| **Windows PC — any GPU or none** | The planner picks CPU or Vulkan per model; on small PCs the CPU alone is usually fastest (`moe compare` measures yours). CUDA builds need compute 8.0+ cards. |
| **Apple Silicon Mac (M1 or newer)** | Unified memory streams experts well. `moe setup` builds for CPU by default; the Metal graph builds from source with `METAL=1` — see [upstream's Metal docs](docs/metal.md). |
| **Linux PC** | Same launcher and planner; prebuilt or source-built engine per the upstream release. |

Details and backend trade-offs are in the vendored upstream guide
([GPUs](docs/UPSTREAM-README.md#gpus), [Apple Silicon](docs/UPSTREAM-README.md#apple-silicon)).

## The agent

`moe agent` is a REPL in the Claude-Code shape: the model reads and writes
files and runs PowerShell commands through six tools — `list_files`,
`read_file`, `grep`, `write_file`, `edit_file`, `run_command`. Every path is
resolved and checked against the workspace root (`C:\clone` by default); every
write and command shows a diff or a command line and waits for `y`/`n`/`a`.
`--auto` skips the prompts, `/undo` reverts the last write.

```bat
moe agent -w C:\clone\myproject
moe agent --task "add a --json flag to scripts/report.py"
moe agent --selftest        :: tools and sandbox, without a model
```

## Connect your coding tools

The server speaks both APIs, so your existing tools work against the local
uncensored model — no cloud account, prompts never leave the PC:

- **Built in:** `moe agent` (above)
- **OpenAI-compatible:** `http://127.0.0.1:8000/v1` — e.g. OpenCode (preconfigured
  by `opencode.json` in this repo), Aider, Continue
- **Anthropic-compatible:** `http://127.0.0.1:8000` — e.g. Claude Code

Start the API with `moe start --background --no-ui`, point the tool at the
base URL, and set the model name to `uncensored-coder` (`moe status` shows
the served id).

## Which models

<p><img src="assets/models/qwen.svg" height="20" alt="Qwen"> <strong>Qwen3-Coder-30B-A3B abliterated</strong> — the default; fits a 16 GB PC
(<code>uncensored-coder</code>, IQ3_XXS 11.9 GB)</p>
<p><img src="assets/models/deepseek.svg" height="20" alt="DeepSeek"> <strong>DeepSeek V4 Flash abliterated</strong> — 284B streaming MoE for 32 GB PCs
(<code>uncensored-deepseek-v4-flash</code>, Q2 GGUF 86.7 GB)</p>
<p><img src="assets/models/zhipu.jpg" height="20" alt="GLM (Zhipu)"> <strong>GLM-5.3-Flash abliterated</strong> — 321B streaming MoE for 32 GB PCs
(<code>uncensored-glm-53-flash</code>, UD-IQ2_XXS 101.8 GB)</p>

Not sure what fits? Run `moe check` first — it sizes every model against
your PC before any download.

The catalog offers abliterated coders only. Anything else on Hugging Face is
one command away — any repository, any quant:

```bat
moe setup --hf mradermacher/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated-i1-GGUF --quant Q4_K_M
```

`moe setup --hf` lists the quants, downloads with resume and checksum, imports
the GGUF where it lies (no copy, no re-quantization), then runs the same
planner and preset as the catalog.

`moe setup --all` and `MOE_UNCENSORED_ONLY=0` bring back the non-uncensored
catalog.

## The preset

An abliterated checkpoint drops the trained refusal direction from the weights;
the server also adds a short coding system prompt when a request arrives with no
system message of its own — never over an agent's own instructions. That is
`--preset uncensored`, on by default for these models, off per shell with
`MOE_PRESET=off`. It does not make the model accurate: a 3-bit quant is
careless with exact numbers and rare APIs, so keep tests close.

## Documentation

- [`MOE.md`](MOE.md) — the full user guide: setup, speed measurements, the
  agent, the preset, the catalog.
- [`docs/MOE.md`](docs/MOE.md) — design notes: what changed in the engine
  layer, why an ablation, how the quant is chosen.
- [`docs/UPSTREAM.md`](docs/UPSTREAM.md) — what is vendored, what is ours, the
  license.
- [`moe/AGENTS.md`](moe/AGENTS.md) - the instructions opencode loads when it
  runs on this model; `opencode.json` points an editor at the local server.
- [Benchmark proof](#benchmark-proof--run-it-on-your-machine) — measured
  reference figures, published upstream benchmarks, and the two commands
  (`moe smoke`, `moe compare`) that reproduce them on your PC.
- [Report a bug or request a model](https://github.com/ashiqurrahmananik/moe-uncensored-ai/issues)
  — include your `moe check --json` output; it has everything needed to size the problem.

## Requirements

- Windows 11 (the agent's shell is PowerShell; the server itself is
  cross-platform).
- Python 3.10 or newer.
- A prebuilt engine binary, which `moe setup` downloads from the upstream
  release. Building from source works too, with a C compiler and `make`.
- ~12 GB of disk for the default model, several GB more for the engine.

## How it is built

The engine, the planner, the gateway and the web UI are vendored from an
upstream Apache-2.0 project. This project's added layer is the uncensored
catalog and planner options, the answer preset, the Hugging Face installer, the
`moe` command and the agent — see [`docs/UPSTREAM.md`](docs/UPSTREAM.md) and
[`NOTICE`](NOTICE).

## Sponsor

MoE Uncensored AI is free and open source. If it is useful to you, a one-time
sponsorship keeps the work going:

<p align="center">
  <a href="https://buymeacoffee.com/ashiquranik"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" height="42" alt="Buy Me a Coffee"></a>
</p>

## License

Apache License 2.0 — see [`LICENSE`](LICENSE) and [`NOTICE`](NOTICE).
