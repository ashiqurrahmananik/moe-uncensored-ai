/* MoE Uncensored AI — interactions. No dependencies. */

/* Change this once when you publish. */
const REPO = "https://github.com/ashiqurrahmananik/moe-uncensored-ai";

/* ------------------------------------------------------------------ links */
for (const link of document.querySelectorAll("[data-repo-link]")) {
  const path = link.dataset.repoPath || "";
  link.href = REPO + path;
  if (!path) link.target = "_blank";
  link.rel = "noopener";
}

/* ------------------------------------------------------------------- copy */
function copyText(text) {
  if (navigator.clipboard && window.isSecureContext) {
    return navigator.clipboard.writeText(text);
  }
  const area = document.createElement("textarea");
  area.value = text;
  area.setAttribute("readonly", "");
  area.style.position = "fixed";
  area.style.opacity = "0";
  document.body.appendChild(area);
  area.select();
  document.execCommand("copy");
  document.body.removeChild(area);
  return Promise.resolve();
}

function commandText(source) {
  return source
    .split("\n")
    .map((line) => line.replace(/^\s*\$\s+/, "").replace(/\s{2,}#.*$/, ""))
    .join("\n")
    .trim();
}

for (const button of document.querySelectorAll(".copy-btn")) {
  button.addEventListener("click", async () => {
    const target = document.getElementById(button.dataset.copyTarget);
    if (!target) return;
    try {
      await copyText(commandText(target.textContent));
      const old = button.textContent;
      button.textContent = "copied";
      button.classList.add("is-copied");
      setTimeout(() => {
        button.textContent = old;
        button.classList.remove("is-copied");
      }, 1400);
    } catch (_error) {
      button.textContent = "select & copy";
    }
  });
}

/* -------------------------------------------------------------------- nav */
const nav = document.querySelector(".nav");
const menuButton = document.getElementById("menu-btn");
const navLinks = document.getElementById("nav-links");

addEventListener("scroll", () => {
  nav.classList.toggle("is-scrolled", scrollY > 8);
}, { passive: true });

if (menuButton) {
  menuButton.addEventListener("click", () => {
    const open = navLinks.classList.toggle("is-open");
    menuButton.setAttribute("aria-expanded", String(open));
  });
  for (const link of navLinks.querySelectorAll("a")) {
    link.addEventListener("click", () => {
      navLinks.classList.remove("is-open");
      menuButton.setAttribute("aria-expanded", "false");
    });
  }
}

/* ------------------------------------------------------------- ram picker */
const PICKS = {
  4: {
    name: "uncensored-coder",
    tag: "streams from NVMe · IQ3_XXS",
    text: "The experts do not fit: the dense part stays in RAM and the router reads the rest from the drive as it asks. It works — around 1 to 3 tok/s — but the disk is in the loop. The q2 quant is the lighter choice here.",
  },
  8: {
    name: "uncensored-coder-q2",
    tag: "fits in RAM · IQ2_XXS · 8.2 GB",
    text: "The whole 2-bit model fits with room for the 8192-token context. The fastest option at this size, and the one to pick on an 8 GB machine or a 16 GB PC with everything open.",
  },
  16: {
    name: "uncensored-coder",
    tag: "recommended · IQ3_XXS · 11.9 GB",
    text: "The whole model fits in RAM when the browser is not hogging it — the default here. Reference run: ~3.3 tok/s on 4 CPU cores with 8 expert slots per layer. Run `moe smoke` to measure yours.",
  },
  32: {
    name: "uncensored-coder",
    tag: "recommended · IQ3_XXS · 11.9 GB",
    text: "The default fits with a wide margin. At 32 GB you can also take the q4 quant (18.6 GB) entirely in RAM: more accurate, and slower per token because each token reads more bytes. The streaming giants open up here too: DeepSeek V4 Flash abliterated (86.7 GB) and GLM-5.3-Flash abliterated (101.8 GB) both run from disk on a 32 GB PC.",
  },
  64: {
    name: "uncensored-coder-q4",
    tag: "fits in RAM · Q4_K_M · 18.6 GB",
    text: "The 4-bit model sits in RAM with room to spare, and the dense 27B abliteration is an option too. At this size the DeepSeek and GLM giants stream comfortably, and a 24 GB VRAM card changes the Qwen numbers completely (published base: ~124 tok/s with CUDA). Want something else? `moe setup --hf REPO --quant Q` takes any GGUF on Hugging Face.",
  },
};

const pickName = document.getElementById("pick-name");
const pickTag = document.getElementById("pick-tag");
const pickText = document.getElementById("pick-text");

for (const button of document.querySelectorAll(".ram-btn")) {
  button.addEventListener("click", () => {
    for (const other of document.querySelectorAll(".ram-btn")) other.classList.remove("is-active");
    button.classList.add("is-active");
    const pick = PICKS[button.dataset.ram];
    if (!pick) return;
    pickName.textContent = pick.name;
    pickTag.textContent = pick.tag;
    pickText.textContent = pick.text;
  });
}

/* ----------------------------------------------------------- expert grid */
const grid = document.getElementById("expert-grid");
const total = 128;
const hot = new Set();
const cells = [];

if (grid) {
  for (let index = 0; index < total; index++) {
    const cell = document.createElement("span");
    cell.className = "expert";
    grid.appendChild(cell);
    cells.push(cell);
  }
  const shuffled = Array.from({ length: total }, (_, index) => index).sort(() => Math.random() - 0.5);
  for (const index of shuffled.slice(0, 8)) {
    hot.add(index);
    cells[index].classList.add("ram");
  }

  const activeCount = document.getElementById("active-count");

  function route() {
    for (const cell of cells) cell.classList.remove("on");
    const chosen = new Set();
    while (chosen.size < 8) {
      // the cache learns popularity: half the picks land on a hot expert
      const index = Math.random() < 0.5
        ? [...hot][Math.floor(Math.random() * hot.size)]
        : Math.floor(Math.random() * total);
      chosen.add(index);
    }
    for (const index of chosen) cells[index].classList.add("on");
    if (activeCount) activeCount.textContent = String(chosen.size);
  }

  route();
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  if (!reduce) setInterval(route, 1500);
}

/* ------------------------------------------------------------- animation */
const bench = document.getElementById("bench");
if (bench && "IntersectionObserver" in window) {
  new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (entry.isIntersecting) {
        bench.classList.add("is-in");
      }
    }
  }, { threshold: 0.35 }).observe(bench);
} else if (bench) {
  bench.classList.add("is-in");
}

const revealables = document.querySelectorAll(
  ".reason, .model-card, .step, .tool, .chat, .timeline li, .reqs > div, .faq details"
);
revealables.forEach((element, index) => {
  element.classList.add("is-reveal");
  element.style.transitionDelay = `${(index % 6) * 55}ms`;
});

if ("IntersectionObserver" in window) {
  const observer = new IntersectionObserver((entries) => {
    for (const entry of entries) {
      if (entry.isIntersecting) {
        entry.target.classList.add("is-in");
        observer.unobserve(entry.target);
      }
    }
  }, { threshold: 0.12 });
  for (const element of revealables) observer.observe(element);
} else {
  for (const element of revealables) element.classList.add("is-in");
}
