# MoE Uncensored AI — website

Static landing page. No build step, no dependencies: `index.html`, `style.css`,
`app.js`. Open it locally with any static server:

```bat
cd site-moe
python -m http.server 8977 --bind 127.0.0.1
:: http://127.0.0.1:8977
```

## Before publishing

1. In `app.js`, set `REPO` to your GitHub repository, e.g.
   `https://github.com/your-user/moe-uncensored-ai`. Every GitHub link on the page
   (nav button, footer) is rewritten from that one constant, including the
   deep links to `README.md`, `MOE.md`, `docs/MOE.md` and `LICENSE`.
2. Publish it any way you like:
   - **GitHub Pages (live, legacy branch source):** this folder is copied to
     `docs/` in the repo root (`docs/index.html` etc. plus `docs/.nojekyll`)
     and Pages serves `main` + `/docs`:
     `https://ashiqurrahmananik.github.io/moe-uncensored-ai/`
     Edit here in `site-moe/`, copy the changed files to `docs/`, push —
     GitHub rebuilds within a minute or two, no Actions runner involved.
     (An Actions deploy workflow was tried first; its runs sat in GitHub's
     queue for over an hour without deploying.)
   - **Any static host** (Netlify, Cloudflare Pages, Vercel): point it at this
     folder; there is nothing to build. Pages is free and needs no account
     beyond GitHub, so Vercel is optional.

## What is on the page

- Hero with the three commands and a terminal example.
- Refusal vs uncensored side-by-side chat.
- **Benchmark proof section:** one published reference run, plus the two
  commands that reproduce the measurement on any visitor's machine
  (`moe smoke`, `moe compare`). Numbers are labelled as a reference run, not
  as a promise for every machine.
- Interactive expert grid (128 experts, 8 routed per token, re-routes live).
- RAM picker: 4 / 8 / 16 / 32 / 64 GB — recommends the catalog quant that fits.
- Model cards, agent tools, quick start, FAQ.

Reduced-motion users get a static page (no floating terminal, no re-routing,
no scroll reveals).
