# What is vendored, and what this project adds

MoE Uncensored AI is a fork of **colibri** (`https://github.com/JustVugg/colibri`),
Apache License 2.0, Copyright 2026 Vincenzo Fornaro. The full license is in
`LICENSE`, the attribution in `NOTICE`, and the third-party components in
`THIRD_PARTY_NOTICES.md`. Those three files are kept in every copy of this
project, as the license requires.

## Vendored unchanged

Everything at the repository root except the files listed below:

- `c/` — the Python launcher (`coli`), the setup flow, the OpenAI/Anthropic
  gateway and the engine drivers;
- `colibri/`, `ui/`, `desktop/`, `site/`, `docker/` — the C engine sources, the
  web UI, the desktop shell, the project site and the container files;
- `docs/` — the upstream long-form documentation, except `docs/MOE.md` and this
  file;
- the `README.*.md` translations, `Makefile`, `flake.nix`, `pyproject.toml`,
  the engine test suite and the assets.

## Modified by this fork

Apache-2.0 §4(b) requires modified files to carry a notice that they were
changed; this table is that notice. The upstream copies are also in git history.

| File | What changed |
| --- | --- |
| `c/setup_catalog.py` | the `group="uncensored"` entries, `uncensored_only_default()`, `recommend(..., only_group=...)` |
| `c/setup_flow.py` | `--hf REPO[:FILE] --quant Q`, the preset in the saved config, `--cap`, `install_fork_server()` |
| `c/coli` | the setup flags above, `--preset` on the common parser, the preset in the environment |
| `c/openai_server.py` | the preset hook (`--preset`, `MOE_PRESET`), the variable stripped before the engine is spawned |
| `c/moe_preset.py` | new: the uncensored coding preset |
| `README.md` | replaced by this project's own README; the upstream one is `docs/UPSTREAM-README.md` |
| `opencode.json` | new: opencode on the local server |
| `.github/workflows/site.yml` | removed: it publishes the vendored `site/` to this repo's GitHub Pages, which would clobber this project's site. The site is hosted on Vercel instead (project `moe-uncensored-ai`, root directory `site-moe`, https://moe-uncensored-ai.vercel.app) — GitHub Pages was enabled, then turned off after its Actions deploys sat queued without deploying and the legacy `/docs` build was superseded by Vercel. Edit the site in `site-moe/`; pushes to `main` auto-deploy. |

## Added by this project

- `moe/` — the `moe` command, the terminal agent, the smoke test, the benchmark;
- `moe.cmd` — the Windows entry point;
- `MOE.md`, `docs/MOE.md` — this project's documentation;
- `tests/` — the fork's tests.

## Why the old names still appear in the tree

Two hard constraints, both from the prebuilt engine:

1. **The engine binary is upstream's.** `qwen36.exe` was compiled by upstream
   and reads environment variables with the `COLI_` prefix (`COLI_VULKAN`,
   `COLI_VK_CHAIN`, ...). It also downloads from upstream's GitHub release API.
   Renaming those in the launcher would silently change what the engine does or
   break the download; there is no compiler on the target machine to rebuild it.
2. **The license requires attribution.** `NOTICE` and `LICENSE` name the
   upstream project, and a fork may not strip them.

So the split is: **everything a user types or reads is `moe`**; the vendored
tree keeps its upstream names, and this file plus `NOTICE` explain why. If you
want a tree with no upstream names at all, rebuild the engine from `colibri/`
(or mirror the release assets) and remove the vendored tree — that is a
different project, and it would still have to keep `NOTICE`.

## Updating

```bat
git pull origin main        :: this fork
git pull upstream main      :: upstream, then re-apply the patch table above
```

Do not run the vendored updater (`moe update` is refused): it would overwrite
the patched gateway with upstream's, and the preset would silently stop
working.
