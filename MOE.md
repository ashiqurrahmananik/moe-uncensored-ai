# MoE Uncensored AI — an uncensored coding model on your own PC

MoE Uncensored AI runs a mixture-of-experts coding model locally, on the machine
you have, with a model picker that only offers **abliterated (uncensored)**
checkpoints from Hugging Face. It serves the OpenAI and Anthropic APIs, and it
includes a terminal coding agent shaped like Claude Code.

The engine underneath is vendored, unmodified, from an upstream Apache-2.0
project — see `NOTICE` and `docs/UPSTREAM.md`. What this project adds is the
uncensored catalog and its planner, the answer preset, the `moe` command, and
the agent in `moe/`.

Published reference run — a 4-core PC, 16 GB of RAM, a 2 GB GPU card,
Windows 11, NVMe. Your machine will differ: reproduce it (and get your own
number) with `moe smoke` and `moe compare` before trusting any of this:

| | |
| --- | --- |
| Model | Qwen3-Coder-30B-A3B-Instruct **abliterated** (huihui-ai), `i1-IQ3_XXS`, 11.9 GB |
| Engine | prebuilt `qwen36.exe`, **CPU** on the reference run (the CUDA build needs compute 8.0; Vulkan measured slower there — see below) |
| Experts | 8 of 128 cache slots per layer in RAM (0.66 GB), the rest read from the NVMe as the router asks |
| Decode | **~3.3 tok/s** on the reference run, `--cap 8 --ctx 8192`; Vulkan with the same weights: **~1.3 tok/s** |
| Context | 8192 tokens (0.38 GB of KV at float16) |

## Start it

```bat
moe check               :: check this PC first: capability before any download
moe setup               :: first run: pick a model, download it, plan it
moe start               :: chat UI at 8790, OpenAI and Anthropic APIs at 8000
moe stop                :: stop it and release the RAM
moe agent               :: the coding agent, in this terminal
moe smoke               :: code, refusal, system-prompt and speed check
```

`moe` is `moe.cmd` in this folder; `python -m moe` does the same without the
wrapper. `moe setup` shows the uncensored catalog only, so the menu lists the
abliterated coders. Enter takes the recommendation. `moe status` shows the
backend, the model id and the last turn's speed.

What `moe setup` decides on a small PC, and why, is one command:

```bat
moe setup --model uncensored-coder --no-gpu --cap 8 --ctx 8192
```

`--no-gpu` is deliberate (the measured numbers below explain it), `--cap` is the
engine's one real speed knob for this family — expert slots per layer — and
`--ram` does nothing here. `moe start` repeats those flags from the saved
config.

## Any other uncensored model

```bat
moe setup --hf mradermacher/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated-i1-GGUF --quant Q4_K_M
moe setup --hf bartowski/huihui-ai_Qwen3-Coder-Next-abliterated-GGUF --quant IQ2_M
```

The repository is listed through the Hugging Face API, the quant is picked by
name (a split model brings all of its parts), the download resumes and is
checksummed, the GGUF is imported where it lies (no copy, no re-quantization),
and then the same planner, engine choice and preset run as for a catalog model.
Without `--quant` it lists the quants it found, so you can choose.

## What "optimized" means here

On a PC with no usable CUDA card, the whole optimization is **which bytes a
token has to read**, and whether they are in RAM:

```
active bytes per token ≈ dense_read + experts × (experts per token / experts)
```

Qwen3-Coder-30B-A3B reads 8 of 128 experts per token. At `i1-IQ3_XXS` that is
~1.53 GB per token, and the whole 11.9 GB sits in 13 GB of RAM. Two GB more
(`Q3_K_S`, 13.3 GB) pushes ~1 GB of experts to the SSD, where every layer that
asks for a missing expert pays for a disk read — the estimate in
`moe setup --list` drops by half. So: **the biggest quant that still fits
entirely**, not the biggest quant.

That arithmetic assumes the RAM is yours. On a busy PC it is not: with
Chrome, Edge, the editor and the assistant open, Windows reported **6 GB
available of 15.7 GB**, and the planner sized the expert cache to nothing. The
budget that matters is what is free while you work, not what the machine has —
`moe setup` measures that, which is why its plan can differ between two runs on
the same machine.

The measurement also settles what the plan could not:

| path | decode |
| --- | --- |
| **CPU, `--cap 8 --ctx 8192`** | **3.3 tok/s** |
| CPU, `--cap 32` (2.7 GB cached) | 2.6 tok/s |
| Vulkan, 36 of 48 layers on a 2 GB card | ~1.3 tok/s |

More cache is not faster here, and the GPU is slower than the CPU. The engine's
own counters say why: on the Vulkan run the device took 9% of the routed
experts and the host spent 106 s of CPU on 95 tokens, while the expert uploads
ran at 0.63 GB/s — the disk keeps up, the arithmetic does not. A 2 GB card
cannot hold the experts, and the layers it does hold cost a handshake per
token. So the launcher defaults to `--gpu none`: on this machine the CPU alone
is the fast path.

`--policy quality` is the default and the right one at this size. `moe tune`
measures a few execution profiles and keeps the fastest that does not change
the output; run it once on a new machine:

```bat
moe tune --model "%USERPROFILE%\models\uncensored-coder"
```

`moe status` then shows the saved profile and the last turn's speed.

Does the 2 GB card help? Measure it rather than trust a rule of thumb —
`moe compare` starts the same weights three ways (default, `--gpu none`, CPU
with the balanced policy), warms each, times streamed turns and prints the
winner:

```bat
moe compare --model "%USERPROFILE%\models\uncensored-coder"
```

On a small-GPU PC it does not: the card holds no experts, and every token it does
carry costs a round trip. The measured answer is in the table above; the script
is there for the next machine, where a bigger card may change it.

> **The one remaining speed step, if you want it:** the prebuilt engine is
> built for `x86-64-v3` (AVX2). A build with `ARCH=native` adds the AVX-VNNI
> int8 kernels this CPU has, which is the difference between the two on a
> memory-bound decode. It needs a compiler: install MSYS2, then
> `pacman -S mingw-w64-ucrt-x86_64-gcc make`, then in `c\` run
> `make ARCH=native qwen36` and rerun `moe setup`. Nothing to patch, just a
> build flag — and it is why the prebuilt binary is what runs until you do.

## The coding agent

`moe agent` is a terminal agent in the Claude-Code shape: a REPL, six tools,
and a diff in front of every write.

```bat
moe start --background --no-ui              :: the API alone
moe agent                                   :: the agent, workspace C:\clone
moe agent -w C:\clone\myproject
moe agent --task "add a --json flag to scripts/report.py"
moe agent --auto                            :: no approval prompts
```

| tool | what it does |
| --- | --- |
| `list_files` | the tree, two levels deep, size next to each file |
| `read_file` | numbered lines, a window of them |
| `grep` | a regular expression over the workspace |
| `write_file` | a new file, or a whole-file rewrite |
| `edit_file` | one exact replacement; it fails loudly if `old` is not unique |
| `run_command` | PowerShell in the workspace, output returned |

The tools are the API's own `tools`/`tool_calls`, rendered into the Qwen chat
template by the server and parsed back, so the model calls them the way it was
trained to. Every path is resolved and checked against the workspace root
before it is used: `..\..\Windows\win.ini` is refused, not silently followed.
The agent's own prompt does not apply once the editor sends its own.

Writes and commands print a diff or a command line and wait for `y`, `n`, or
`a` (all, for the rest of the session). `/undo` reverts the last write;
`/stats` shows tokens and tok/s; `/auto` stops the prompts. `--selftest` runs
the tools and the path guard against a scratch folder without a model.

The agent reads the server's context size from `/health` and keeps its
transcript under it, dropping the oldest tool output when a task gets long — at
8192 tokens, two big file reads are all the room there is.

## In the editor

`opencode.json` in this folder points opencode at the local server, with
`moe/AGENTS.md` as agent instructions:

```bat
moe start --background --no-ui
opencode
```

## The preset

`moe setup` stores `--preset uncensored`, and `moe start` keeps it. The server
then adds `c/moe_preset.py`'s system prompt to `POST /v1/chat/completions` and
`POST /v1/messages` **only when the request has no system message of its own**
— so an agent keeps its rules and the chat UI gets the direct-coding behaviour.
Turn it off with `MOE_PRESET=off`.

An abliterated checkpoint drops the trained habit of refusing; the preset drops
what is left of it in the chat template. Neither makes the model accurate: a
3-bit quant is careless with exact numbers and rare APIs, so keep tests close.

## The catalog

The uncensored picker offers three families: **Qwen** (`uncensored-coder` and
its quants — the default, fits a 16 GB PC), **DeepSeek** V4 Flash abliterated
(86.7 GB, streams from disk on a 32 GB PC) and **GLM-5.3-Flash** abliterated
(101.8 GB, streams from disk). `moe setup --all` shows the vendor models again,
and `MOE_UNCENSORED_ONLY=0` makes the vendor list the default. Everything else
the engine does — the tiering, the backends, the APIs, the long-form
documentation — is upstream's work and is documented in `docs/` as vendored;
`NOTICE` names the project.

## License

Apache-2.0. This project's additions are under the same license as the
repository; the vendored engine keeps its own copyright notice in `NOTICE` and
`THIRD_PARTY_NOTICES.md`.
