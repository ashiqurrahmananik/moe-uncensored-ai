# MoE Uncensored AI — design notes

MoE Uncensored AI is built for one job: run an **uncensored coding model** that
lives on Hugging Face, optimized for the machine in front of you. The engine,
the planner, the tiering and the server are vendored from an upstream
Apache-2.0 project (see `NOTICE` and `docs/UPSTREAM.md`) — what changed is what
the setup offers first, how a request is shaped, where the weights come from,
and the `moe` command and agent this project adds.

## What changed

| Where | Change |
| --- | --- |
| `c/setup_catalog.py` | `group="uncensored"` on the abliterated entries, and `uncensored_only_default()`: the picker shows that group alone. `MOE_UNCENSORED_ONLY=0` gives the full list back. |
| `c/setup_catalog.py` | `recommend(..., only_group=...)`: the catalog can be narrowed to one section, which is what `moe setup --uncensored` and the default menu use. |
| `c/setup_flow.py` | `moe setup --hf REPO[:FILE] --quant Q`: any GGUF on Hugging Face — listed, downloaded with resume and checksum, imported where it lies (`tools/gguf_link.py`), then planned, engine-chosen and served like a catalog model. |
| `c/moe_preset.py` | The uncensored coding preset: a system prompt and sampling defaults, applied by the server. |
| `c/openai_server.py`, `c/coli` | `--preset uncensored` / `MOE_PRESET=uncensored`. `moe setup` turns it on by itself for an uncensored model or an `--hf` one, and keeps it for `moe start`. The variable is stripped before the engine is spawned: the engine rejects variables outside its own vocabulary, and a prompt is not its business. |
| `c/setup_flow.py` | `install_fork_server()`: `moe start` runs the launcher that shipped with the prebuilt engine, so this fork's `openai_server.py` and `moe_preset.py` are copied next to it — guarded by the release's sha256, and skipped with a warning on a release this fork has not been built against. |
| `c/coli`, `c/setup_flow.py` | `moe setup --cap N`, carried into `moe start`: qwen36's expert cache is its one speed knob (`--ram` does nothing for that family), and on a small PC the useful value is smaller than the RAM you have. |
| `moe/cli.py`, `moe/__main__.py`, `moe.cmd` | The `moe` command: `setup`, `start`, `stop`, `status` hand off to the vendored launcher; `agent`, `smoke`, `compare` are this project's own tools. `moe update` is refused so the vendored launcher's patched server is never overwritten. |
| `moe/agent.py` | The terminal coding agent: six tools, workspace sandbox, diffs and approvals, `/health`-sized transcript compaction, a fallback parser for Qwen tool blocks the server returned as text, and a sanitizer for control bytes the engine refuses. |
| `moe/check.py` | `moe check`: this PC's capability (CPU, RAM total/free, GPU, disk) and, per uncensored model, whether it fits in RAM, streams from disk, or cannot run yet — before anything is downloaded. Reuses the setup planner's estimates. |
| `c/upstream.py` | The one place the vendored project is named: its release archive name, its download URL and sha256, and the environment-variable prefix the prebuilt engine binary reads. Nothing else in this project's own layer refers to it. |
| `docs/UPSTREAM.md` | Where the vendored parts come from, what was modified, and the license. |

Nothing in the engine reads a model's name. An abliteration is the same
architecture as its base — same layers, same router, same experts — so the
tiers, the planner and the backend chosen by `moe setup` are the base model's,
and an abliterated Qwen3-Coder is as fast as the aligned one.

## Why an ablation, and what it costs

An abliteration (huihui-ai's method, and the finetunes built on it) computes
the direction in the residual stream that mean-differs between harmful and
harmless prompts and subtracts it from the weights that write to it. What
survives is the model's knowledge and its coding; what goes is the trained
habit of diverting to a refusal. In a coding agent that habit is pure overhead:
a request about a keylogger the user is writing for their own lab, a scraper, a
DMCA question, a fuzzer — each one costs a wasted turn, and the best case is
that the model rewrites the task until the refusal direction stops firing.

The cost is the same subtraction on everything the direction also encoded. A
heavy ablation can lose some caution on genuinely harmful requests, and a few
points of benchmark accuracy. That is the trade the model's authors made; this
project only makes it runnable and reachable from an editor.

## The quant is the whole optimization on a PC

There is no kernel to retune here. A mixture-of-experts coder reads a small
part of itself per token, and on a machine without a card the question is
whether *that* part is in RAM:

```
active bytes per token ≈ dense_read_gb + experts_gb × (experts per token / experts)
```

For Qwen3-Coder-30B-A3B (48 layers, 128 experts, 8 a token, ~1.0 GB dense):

| Quant | File | Experts | Read a token | Fits 13 GB of RAM? |
| --- | --- | --- | --- | --- |
| `i1-IQ2_XXS` | 8.2 GB | 7.2 GB | ~1.30 GB | yes, with room for 16K context |
| `i1-Q2_K_S` | 10.5 GB | 9.5 GB | ~1.44 GB | yes |
| `i1-IQ3_XXS` | 11.9 GB | 10.8 GB | ~1.53 GB | **yes — the default here** |
| `i1-Q3_K_S` | 13.3 GB | 12.2 GB | ~1.61 GB | no: ~1 GB of experts streams from the SSD |
| `i1-Q4_K_M` | 18.6 GB | 17.5 GB | ~1.95 GB | no: a third streams |

Two GB over the budget is not a small penalty: the experts that do not fit are
read from the disk at every layer where the router asks for them, and the
estimate in `moe setup --list` drops by half or more. Stay under the budget
and buy quality with the biggest quant that fits, not with a bigger model that
streams.

`moe setup` measures the budget itself (`model_fit`), so the numbers above are
a guide to the choice, not a substitute for `moe setup --list` on your machine.
On a busy 16 GB PC the free budget is often far smaller than 13 GB: with
a browser, an editor and the assistant running, Windows can have ~6 GB
available of 15.7 GB. That is the budget the planner measures. The table above assumes the RAM is yours; when it is not, the engine
keeps 8 expert slots a layer (0.66 GB) and reads the rest, and still decodes at
**3.3 tok/s** because the CPU's arithmetic, not the disk, is the wall.

## Run it

```bat
:: the picker, uncensored models only (the default in this fork)
moe setup

:: the same, spelled out
moe setup --model uncensored-coder

:: a GGUF nobody listed: any repo, any quant
moe setup --hf mradermacher/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated-i1-GGUF --quant IQ3_XXS

:: then, later
moe start           :: keeps the model, the plan and the preset
moe status          :: URLs, backend, last turn's speed
moe agent           :: the terminal coding agent
```

The server speaks the OpenAI and Anthropic APIs, so an editor points at
`http://127.0.0.1:8000/v1` and never learns where the weights came from.

## The preset, and what it will not do

`--preset uncensored` makes the server add a system prompt to
`POST /v1/chat/completions` and `POST /v1/messages` **only when the request
carries no system message of its own**. The prompt says what the model is (a
local coding assistant on the user's machine), asks for code over prose, and
forbids the canned refusal — while keeping one line of honesty for a request
that would hurt real people.

It deliberately does not touch a request that already has instructions: an
agent (opencode, Claude Code, the Responses API) brings its own, and a preset
that overwrote them would silently replace the agent's rules. It also leaves
`/v1/completions` alone — a bare prompt has nowhere to put an instruction.

Turn it off per shell with `MOE_PRESET=off`, or per setup with
`moe setup --preset off`.

## Which models, and their licences

The catalog lists four quants of **huihui-ai's Qwen3-Coder-30B-A3B
abliteration** (Apache-2.0 base), one dense **Qwen3.8-27B-Coder390
abliteration** (`uncensored-coder-27b`), **DeepSeek V4 Flash abliterated**
(`uncensored-deepseek-v4-flash`, Q2 GGUF, 86.7 GB, streams from disk on a
32 GB PC) and **GLM-5.3-Flash abliterated** (`uncensored-glm-53-flash`,
UD-IQ2_XXS, 101.8 GB, streams from disk). Anything else is one `--hf` away. An abliterated checkpoint
inherits the licence of the base it was made from: check it before you ship
anything built on one, and note that a community finetune is only as trustworthy
as its uploader — the GGUF header is parsed, but nobody has audited the weights.

## Reverting

```bat
set MOE_UNCENSORED_ONLY=0 && moe setup   :: the vendor list again
moe setup --all                          :: everything, uncensored tagged in place
```
