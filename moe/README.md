# moe/ — this project's own layer

| file | what it is |
| --- | --- |
| `cli.py` | the `moe` command: `setup`, `check`, `start`, `stop`, `status`, `agent`, `smoke`, `compare` |
| `check.py` | check this PC before downloading: capability + which models fit, stream, or need more RAM/disk |
| `agent.py` | the terminal coding agent: six tools, a path-checked workspace, a diff and approval before any write |
| `smoke.py` | is it up, does it code, does it refuse, how many tok/s |
| `compare.py` | the same weights on the CPU and on Vulkan, timed |
| `AGENTS.md` | the instructions opencode loads when it runs on this model |

The engine and its launcher are vendored under `c/` (upstream, Apache-2.0 —
see `NOTICE` and `docs/UPSTREAM.md`). Everything that is ours lives here or in
the patches listed in `docs/MOE.md`.

Checks that need no model:

```bat
moe                                  :: the command list
moe agent --selftest                 :: the tools and the path guard
moe setup --list                     :: the catalog, uncensored only
python -m unittest discover -s tests -p "test_*.py"   :: 29 tests
```

Nothing here reads a model's name or assumes a particular ablation: another
repository on Hugging Face is one `--hf` away, and the tools and the preset are
model-agnostic.
