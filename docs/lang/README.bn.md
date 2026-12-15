# MoE Uncensored AI

**আপনার নিজের পিসিতে একটি অনসেন্সরড কোডিং মডেল — কোনো অ্যাকাউন্ট নেই, ক্লাউড নেই, রিফিউজাল ফিল্টার নেই।**

MoE Uncensored AI Hugging Face থেকে একটি অ্যাবলিটারেটেড (অনসেন্সরড) মিক্সচার-অফ-এক্সপার্টস কোডিং মডেল বেছে নেয়, আপনার আসল RAM ও ডিস্ক অনুযায়ী প্ল্যান করে, OpenAI ও Anthropic API দিয়ে পরিবেশন করে, এবং সাথে একটি টার্মিনাল কোডিং এজেন্ট দেয়। এটি ছোট পিসির জন্য তৈরি: 16 GB RAM, ব্যবহারযোগ্য CUDA কার্ড নেই, একটি NVMe ড্রাইভ।

<p align="center">
  <a href="https://github.com/ashiqurrahmananik/moe-uncensored-ai/releases/latest"><img src="https://img.shields.io/github/v/release/ashiqurrahmananik/moe-uncensored-ai?label=download&amp;color=0ab888" alt="সর্বশেষ রিলিজ ডাউনলোড করুন"></a>
  <a href="../../LICENSE"><img src="https://img.shields.io/badge/License-Apache%202.0-blue.svg" alt="Apache-2.0 লাইসেন্স"></a>
  <a href="https://moe-uncensored-ai.vercel.app"><img src="https://img.shields.io/badge/Website-Vercel-000000?logo=vercel&amp;logoColor=white" alt="Vercel-এ ওয়েবসাইট"></a>
</p>
<p align="center">
  <strong>English</strong> · <strong>বাংলা</strong>
</p>

<p align="center">
  <img src="../../assets/models/qwen.svg" height="42" alt="Qwen"> &nbsp;&nbsp;
  <img src="../../assets/models/deepseek.svg" height="42" alt="DeepSeek"> &nbsp;&nbsp;
  <img src="../../assets/models/zhipu.jpg" height="42" alt="Zhipu (GLM)">
</p>
<p align="center">
  <strong>Qwen</strong> · <strong>DeepSeek</strong> · <strong>GLM (Zhipu)</strong> — ক্যাটালগের তিনটি অনসেন্সরড মডেল পরিবার। লোগোগুলো তাদের মালিকদের ট্রেডমার্ক, মডেল শনাক্ত করার জন্য দেখানো হয়েছে।
</p>
<p align="center">
  <img src="../demo-terminal.png" width="760" alt="টার্মিনালে moe check, moe agent ও moe smoke">
</p>
<p align="center">
  <strong>12-সেকেন্ডের ডেমো ভিডিও:</strong> <a href="https://github.com/ashiqurrahmananik/moe-uncensored-ai/releases/download/v0.2.0/demo.mp4">demo.mp4</a> (moe check → এজেন্ট এডিট → moe smoke)
</p>

## বেঞ্চমার্ক প্রমাণ — আপনার মেশিনে চালান

নিচের প্রতিটি সংখ্যা দুটি কমান্ড দিয়ে যেকোনো মেশিনে পুনরায় মাপা যায়। বিশ্বাস করার মতো কোনো হোস্টেড ডেমো নেই: প্রমাণ হলো খোদ রানটি, আপনার হার্ডওয়্যারে।

```bat
moe smoke      :: আপনার মেশিনে 3টি লাইভ চেক + মাপা ডিকোড গতি
moe compare --model "%USERPROFILE%\models\uncensored-coder"
               :: একই ওয়েট CPU ও Vulkan-এ, টাইম করা; বিজয়ী ছাপে
```

**মাপা** (এই প্রজেক্ট নিজে অ্যাবলিটারেটেড ওয়েট টাইম করেছে) ও **প্রকাশিত বেস** (একই আর্কিটেকচারের আপস্ট্রিম ফিগার — অ্যাবলিটারেশন রিফিউজাল ডিরেকশন বদলায়, জ্যামিতি বা গতি নয়; `moe smoke` দিয়ে যাচাই করুন) অনুযায়ী PC ভ্যারিয়েন্ট별 প্রকাশিত রেফারেন্স ফিগার:

| PC ভ্যারিয়েন্ট | Qwen3-Coder-30B-A3B অ্যাবলিটারেটেড (`i1-IQ3_XXS`, 11.9 GB) | DeepSeek V4 Flash অ্যাবলিটারেটেড (Q2 GGUF, 86.7 GB) | GLM-5.3-Flash অ্যাবলিটারেটেড (`UD-IQ2_XXS`, 101.8 GB) |
| --- | --- | --- | --- |
| 16 GB RAM · GPU নেই (CPU) | **~3.3 tok/s** মাপা (`--cap 8 --ctx 8192`) | ডিস্ক থেকে স্ট্রিম হয়; আপনার সংখ্যার জন্য `moe compare` চালান | ডিস্ক থেকে স্ট্রিম হয়; `moe compare` চালান |
| 32 GB RAM · শুধু CPU | পুরোপুরি RAM-এ মাপে; ক্যাশ করে মাপুন | ~0.93 tok/s প্রকাশিত বেস (Ryzen 7 5800X) | ~20 সেকেন্ড/টোকেন প্রকাশিত বেস, ওয়ার্ম ক্যাশ (6 কোর, 25 GB, সাধারণ ডিস্ক) |
| 32 GB RAM · 8–16 GB VRAM | কার্ড এক্সপার্ট ধরতে পারলে Vulkan টিয়ার সাহায্য করে | ~1.5–1.6 tok/s প্রকাশিত বেস, CUDA (RTX 5080, 32 GB, দুটি NVMe) | এক্সপার্ট স্ট্রিম হয়; VRAM টিয়ার হটগুলো রাখে, নিজেরটা মাপুন |
| 64 GB RAM · 24 GB VRAM | ~124 tok/s প্রকাশিত বেস, CUDA (`UD-Q4_K_XL`, RTX PRO 4000 24 GB) | প্রকাশিত বেস: এখানেও বেশিরভাগ এক্সপার্ট স্ট্রিম হয় | প্রকাশিত বেস GLM-5.2: 128 GB PC-তে 1.83 tok/s (Ryzen AI Max+ 395) |
| 128 GB RAM | সবকিছু রেসিডেন্ট; কার্ড গতি ঠিক করে | ~1.24 tok/s প্রকাশিত বেস, 63 GB সহ (Ryzen 9 5950X), শুধু CPU | ~1.83 tok/s প্রকাশিত বেস (GLM-5.2, 128 GB) |
| Mac · 16 GB ইউনিফাইড (M-সিরিজ) | RAM-এ মাপে; প্রকাশিত বেস Qwen3.6-35B UD-Q4_K_M: 8 GB M1-এ 7.41 tok/s (Metal fast mode, 512-টোকেন প্রম্পটের পর) | ডিস্ক থেকে স্ট্রিম হয়; `moe check` + `moe compare` চালান | ডিস্ক থেকে স্ট্রিম হয়; `moe check` + `moe compare` চালান |
| Mac · 32–64 GB ইউনিফাইড | সবকিছু রেসিডেন্ট; Metal গ্রাফ fast mode-এ | ডিস্ক থেকে স্ট্রিম হয় | প্রকাশিত বেস GLM পরিবার: M5 Max-এ টিউনড Metal-এ 2.24 tok/s (GLM-5.2 int4) |
| Mac · 128 GB ইউনিফাইড (Max) | সবকিছু রেসিডেন্ট; GPU গ্রাফ গতি ঠিক করে | নিজেরটা মাপুন (প্রকাশিত DeepSeek ফিগার Windows PC থেকে) | 2.24 tok/s প্রকাশিত বেস (M5 Max, টিউনড Metal) |

macOS-এ প্রিবিল্ট Windows ইঞ্জিন চলে না: `moe setup` ডিফল্টে CPU-র জন্য বিল্ড করে, আর Metal গ্রাফ সোর্স থেকে `METAL=1` দিয়ে বিল্ড হয় (আপস্ট্রিমের `docs/metal.md` / `docs/qwen36-metal.md`)। `moe check` Mac-ও একইভাবে মাপে — ডাউনলোডের আগে চালান।

মাপা সারির কনফিগারেশন বিবরণ (4-কোর PC, 16 GB RAM, 2 GB GPU কার্ড, CPU ইঞ্জিন, `--cap 8 --ctx 8192`):

| পথ | ডিকোড |
| --- | --- |
| CPU, `--cap 8` (লেয়ারপ্রতি 8 এক্সপার্ট স্লট) | **~3.3 tok/s** |
| CPU, `--cap 32` (2.7 GB ক্যাশ) | ~2.6 tok/s |
| Vulkan, 2 GB কার্ডে 48 লেয়ারের 36টি | ~1.3 tok/s |

<p align="center">
  <img src="../benchmark-bars.png" width="760" alt="প্রগ্রেস বার: CPU cap 8 ~3.3 tok/s, CPU cap 32 ~2.6 tok/s, Vulkan 2 GB কার্ড ~1.3 tok/s">
</p>
<p align="center"><strong>প্রগ্রেস বার হিসেবে রেফারেন্স ডিকোড গতি</strong> — উপরের টেবিলের সাথে মিলিয়ে।</p>

ওখানে GPU কেন হারে: 2 GB কার্ড কোনো এক্সপার্ট ধরতে পারে না, রাউটেড এক্সপার্ট কাজের 9% নিল, আর প্রতি টোকেনে একটি হ্যান্ডশেক যোগ করল। বড় কার্ড উত্তর বদলালে `moe compare` বলে দেয় — এই টেবিলসহ কোনো টেবিল বিশ্বাস না করে চালান।

একটি রেফারেন্স `moe smoke` রান (আপনার আউটপুট ভিন্ন হবে; তিনটি চেক যেকোনো মেশিনে পাস করতে হবে):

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
| মডেল | Qwen3-Coder-30B-A3B-Instruct **অ্যাবলিটারেটেড**, `i1-IQ3_XXS`, 11.9 GB; 30.5B প্যারামিটার, প্রতি টোকেনে ~3.3B সক্রিয় (128টির মধ্যে 8টি এক্সপার্ট) |
| ওয়েট | RAM-এ ডেন্স অংশ + লেয়ারপ্রতি 8 এক্সপার্ট স্লট; বাকিগুলো রাউটার চাইলে NVMe থেকে পড়া হয় |
| কনটেক্সট | 8192 টোকেন |

### প্রকাশিত আপস্ট্রিম বেঞ্চমার্ক — একই ইঞ্জিন, বড় PC-তে

নিচের ফিগারগুলো আপস্ট্রিম colibri প্রজেক্টের **প্রকাশিত বেস** মাপ (তাদের টেবিল `docs/UPSTREAM-README.md`-এ, ভেন্ডর্ড মূল README)। অ্যাবলিটারেশন ওয়েটের রিফিউজাল ডিরেকশন বদলায়, জ্যামিতি, রাউটার বা গতি নয় — তাই তুলনীয় হার্ডওয়্যারে অ্যাবলিটারেটেড ওয়েট থেকে একই গতি আশা করুন, একই কোয়ান্ট ক্লাসে। ফাইলের আকারে আমাদেরটা আলাদা যেখানে উল্লেখ আছে (DeepSeek Q2 GGUF 86.7 GB বনাম অফিসিয়াল 167 GB চেকপয়েন্ট; GLM-5.3-Flash UD-IQ2_XXS GGUF 101.8 GB)। আপনার PC-তে `moe smoke` / `moe compare` দিয়ে যাচাই করুন।

**মেশিনগুলো:** **A** Ryzen 7 PRO 8700GE ডেস্কটপ (8 কোর, 61–64 GB DDR5, NVMe, ইন্টিগ্রেটেড Radeon 780M) · **B** i7-1355U ল্যাপটপ · **C** Threadripper 3945WX বক্সে RTX 3070 8 GB · **D** i5-13500, 62 GB RAM, RTX PRO 4000 Blackwell SFF (24 GB), দুটি NVMe ড্রাইভ।

**ছোট মডেল, RAM থেকে চলে:**

| মডেল (প্রকাশিত বেস GGUF) | ডাউনলোড | RAM | মাপা ডিকোড |
| --- | --- | --- | --- |
| Qwen3-Coder-30B-A3B UD-Q4_K_XL | 17.7 GB | 8 / 18 GB | **123.9–124.8 tok/s CUDA, 107.5–109.0 Vulkan (D)**; 26.1–27.5 CPU (A) |
| Qwen3-Coder-30B-A3B UD-Q3_K_XL (3-বিট এক্সপার্ট, 16 GB-র জন্য) | 13.8 GB | 7 / 15 GB | **28.9–30.4 tok/s CPU (A)** |
| Qwen3.6-35B-A3B | 23 GB | 10 / 20 GB | 6.0 CPU, 9.9 Vulkan ইন্টিগ্রেটেড (A); 30.0 CUDA (C) |
| Qwen4-35B-A3B UD-Q4_K_XL | 37 GB | 10 / 28 GB | 78–106 CUDA, 61–65 Vulkan; 9.6–13 CPU (D) |

**বড় মডেল, যাদের এক্সপার্ট ডিস্ক থেকে স্ট্রিম হয়:**

| মডেল (প্রকাশিত বেস) | ডাউনলোড | RAM | মাপা ডিকোড |
| --- | --- | --- | --- |
| DeepSeek V4 Flash (284B) | 167 GB অফিসিয়াল · **86.7 GB Q2 GGUF (আমাদের)** | 16 / 32 GB | 0.93 tok/s, 32 GB সহ (Ryzen 7 5800X), 1.24, 63 GB সহ (5950X), শুধু CPU; **1.5–1.6 CUDA (RTX 5080, 32 GB, দুটি NVMe)** |
| Qwen3.8-Flash-Next UD-IQ2_XS | 80 GB | 16 / 54 GB | **55.8–56.6 CUDA, 36.3–36.7 Vulkan (অর্ধেক কার্ডে)**; 7.5–8.2 CPU (D) |
| GLM-5.2 (744B) | 429 GB | 16 / 24 GB | 25 GB PC-তে ঠান্ডা অবস্থায় 0.05–0.1 tok/s; **128 GB Ryzen AI Max+ 395-এ 1.83**; 6× RTX 5090-এ 9.0–9.2 |
| GLM-5.3-Flash (321B, কনভার্সন পথ) | 328 GB → 195 GB কনভার্টেড · **101.8 GB UD-IQ2_XXS GGUF (আমাদের)** | 25 GB | ওয়ার্ম অবস্থায় ~20 সেকেন্ড/টোকেন, ঠান্ডায় 44 সেকেন্ড (6 কোর, 25 GB, সাধারণ ডিস্ক) |

## দ্রুত শুরু (Windows)

**ওয়ান-লাইন ইনস্টল** — রিপোটি `~/moe-uncensored-ai`-তে ক্লোন (বা আপডেট) করে আপনার PC চেক করে। সিস্টেম-ওয়াইড কিছু ইনস্টল হয় না:

```powershell
irm https://raw.githubusercontent.com/ashiqurrahmananik/moe-uncensored-ai/main/install.ps1 | iex
```

Linux / Mac:

```bash
curl -fsSL https://raw.githubusercontent.com/ashiqurrahmananik/moe-uncensored-ai/main/install.sh | bash
```

আগে থেকেই ক্লোন করা থাকলে, রিপো ফোল্ডার থেকে:

```bat
moe check             :: প্রথমে: ডাউনলোডের আগে এই PC চেক করুন
moe setup               :: মডেল বেছে নিন, ডাউনলোড করুন, প্ল্যান করুন
moe start               :: চ্যাট UI http://127.0.0.1:8790, API :8000
moe agent               :: কোডিং এজেন্ট, এই টার্মিনালে
```

`moe check` আপনার PC মাপে (CPU, মোট ও ফ্রি RAM, GPU, ডিস্ক) এবং কোন অনসেন্সরড মডেল RAM-এ মাপে, কোনগুলো ডিস্ক থেকে স্ট্রিম হয়, আর কোনগুলোর আরও RAM বা ডিস্ক দরকার — প্রতিটির প্ল্যানারের গতি অনুমানসহ — একটি বাইটও ডাউনলোড হওয়ার আগে। যেকোনো নতুন মেশিনে প্রথমে এটিই চালান।

`moe` এই ফোল্ডারে `moe.cmd`; র্যাপার ছাড়া `python -m moe`-ও একই কাজ করে। `moe setup --list` ক্যাটালগ দেখায়, `moe status` চলমান মডেল ও শেষ টার্নের গতি দেখায়, `moe stop` RAM মুক্ত করে।

## হার্ডওয়্যার

| হার্ডওয়্যার | কী আশা করবেন |
| --- | --- |
| **Windows PC — যেকোনো GPU বা একটিও নেই** | প্ল্যানার প্রতি মডেলে CPU বা Vulkan বেছে নেয়; ছোট PC-তে সাধারণত CPU একাই দ্রুততম (`moe compare` আপনারটা মাপে)। CUDA বিল্ডের জন্য compute 8.0+ কার্ড দরকার। |
| **Apple Silicon Mac (M1 বা নতুন)** | ইউনিফাইড মেমরি স্টোরেজ থেকে এক্সপার্ট স্ট্রিমিংয়ে চমৎকার। `moe setup` ডিফল্টে CPU-র জন্য বিল্ড করে; Metal গ্রাফ সোর্স থেকে `METAL=1` দিয়ে বিল্ড হয় — [আপস্ট্রিমের Metal ডকস](metal.md) দেখুন। |
| **Linux PC** | একই লঞ্চার ও প্ল্যানার; আপস্ট্রিম রিলিজ অনুযায়ী প্রিবিল্ট বা সোর্স-বিল্ট ইঞ্জিন। |

বিবরণ ও ব্যাকএন্ড ট্রেড-অফ ভেন্ডর্ড আপস্ট্রিম গাইডে ([GPU](UPSTREAM-README.md#gpus), [Apple Silicon](UPSTREAM-README.md#apple-silicon))।

## এজেন্ট

`moe agent` Claude Code-আকৃতির একটি টার্মিনাল এজেন্ট: REPL, ছয়টি টুল, প্রতিটি লেখার সামনে একটি ডিফ।

```bat
moe start --background --no-ui              :: শুধু API
moe agent                                   :: এজেন্ট, ওয়ার্কস্পেস C:\clone
moe agent -w C:\clone\myproject
moe agent --task "add a --json flag to scripts/report.py"
moe agent --auto                            :: অনুমোদন প্রম্পট নেই
```

| টুল | কাজ |
| --- | --- |
| `list_files` | ট্রি, দুই লেয়ার গভীর, প্রতিটি ফাইলের পাশে আকার |
| `read_file` | নম্বরযুক্ত লাইন, তার একটি উইন্ডো |
| `grep` | ওয়ার্কস্পেসজুড়ে রেগুলার এক্সপ্রেশন |
| `write_file` | নতুন ফাইল, বা পুরো-ফাইল রিরাইট |
| `edit_file` | একটি হুবহু রিপ্লেসমেন্ট; `old` একাধিকবার থাকলে জোরে ব্যর্থ হয় |
| `run_command` | ওয়ার্কস্পেসে PowerShell, আউটপুট ফেরত আসে |

টুলগুলো API-র নিজস্ব `tools`/`tool_calls`, সার্ভার Qwen চ্যাট টেমপ্লেটে রেন্ডার করে ফেরত পার্স করে, তাই মডেল এগুলোকে যেভাবে প্রশিক্ষিত হয়েছে সেভাবেই ডাকে। ব্যবহারের আগে প্রতিটি পথ ওয়ার্কস্পেস রুটের বিপরীতে রেজলভ ও চেক করা হয়: `..\..\Windows\win.ini` চুপচাপ অনুসরণ না করে প্রত্যাখ্যান করা হয়।

লেখা ও কমান্ড ডিফ বা কমান্ড লাইন ছাপে এবং `y`, `n`, বা `a` (সেশনের বাকি সবকিছুর জন্য)-এর অপেক্ষা করে। `/undo` শেষ লেখাটি ফেরত আনে; `/stats` টোকেন ও tok/s দেখায়; `/auto` প্রম্পট থামায়। `--selftest` মডেল ছাড়াই স্ক্র্যাচ ফোল্ডারে টুল ও পথ-গার্ড চালায়।

এজেন্ট `/health` থেকে সার্ভারের আসল কনটেক্সট আকার পড়ে এবং তার ট্রান্সক্রিপ্ট তার নিচে রাখে, কাজ লম্বা হলে পুরনো টুল আউটপুট ছাঁটে — 8192 টোকেনে, দুটি বড় ফাইল রিডই যতটুকু জায়গা দেয়।

## আপনার কোডিং টুলগুলো সংযুক্ত করুন

সার্ভার দুটি API-ই বলে, তাই আপনার বিদ্যমান টুলগুলো লোকাল অনসেন্সরড মডেলের বিপরীতে কাজ করে — কোনো ক্লাউড অ্যাকাউন্ট নেই, প্রম্পট PC ছেড়ে যায় না:

- **বিল্ট-ইন:** `moe agent` (উপরে)
- **OpenAI-সামঞ্জস্যপূর্ণ:** `http://127.0.0.1:8000/v1` — যেমন OpenCode (`opencode.json` দিয়ে আগে থেকে সেটআপ), Aider, Continue
- **Anthropic-সামঞ্জস্যপূর্ণ:** `http://127.0.0.1:8000` — যেমন Claude Code

API চালু করুন `moe start --background --no-ui` দিয়ে, টুলটিকে বেস URL দিন, আর মডেলের নাম `uncensored-coder` সেট করুন (`moe status` পরিবেশিত id দেখায়)।

## কোন মডেলগুলো

<p><img src="../../assets/models/qwen.svg" height="20" alt="Qwen"> <strong>Qwen3-Coder-30B-A3B অ্যাবলিটারেটেড</strong> — ডিফল্ট; 16 GB PC-তে মাপে (<code>uncensored-coder</code>, IQ3_XXS 11.9 GB)</p>
<p><img src="../../assets/models/deepseek.svg" height="20" alt="DeepSeek"> <strong>DeepSeek V4 Flash অ্যাবলিটারেটেড</strong> — 32 GB PC-র জন্য 284B স্ট্রিমিং MoE (<code>uncensored-deepseek-v4-flash</code>, Q2 GGUF 86.7 GB)</p>
<p><img src="../../assets/models/zhipu.jpg" height="20" alt="GLM (Zhipu)"> <strong>GLM-5.3-Flash অ্যাবলিটারেটেড</strong> — 32 GB PC-র জন্য 321B স্ট্রিমিং MoE (<code>uncensored-glm-53-flash</code>, UD-IQ2_XXS 101.8 GB)</p>

কোনটি মানবে নিশ্চিত নন? প্রথমে `moe check` চালান — এটি কোনো ডাউনলোডের আগে প্রতিটি মডেলকে আপনার PC-র বিপরীতে সাইজ করে।

ক্যাটালগ শুধু অ্যাবলিটারেটেড কোডার দেয়। Hugging Face-এর অন্য যেকোনো কিছু এক কমান্ড দূরে — যেকোনো রিপো, যেকোনো কোয়ান্ট:

```bat
moe setup --hf mradermacher/Huihui-Qwen3-Coder-30B-A3B-Instruct-abliterated-i1-GGUF --quant Q4_K_M
```

`moe setup --hf` কোয়ান্টগুলো তালিকাভুক্ত করে, রিজিউম ও চেকসামসহ ডাউনলোড করে, GGUF যেখানে আছে সেখানে ইমপোর্ট করে (কপি নেই, রি-কোয়ান্টাইজেশন নেই), তারপর ক্যাটালগ মডেলের মতো একই প্ল্যানার ও প্রিসেট চালায়।

`moe setup --all` এবং `MOE_UNCENSORED_ONLY=0` নন-অনসেন্সরড ক্যাটালগ ফেরত আনে।

## প্রিসেট

`moe setup` `--preset uncensored` সংরক্ষণ করে, আর `moe start` তা রাখে। তখন সার্ভার `POST /v1/chat/completions` ও `POST /v1/messages`-এ `c/moe_preset.py`-র সিস্টেম প্রম্পট যোগ করে **শুধু তখনই, যখন রিকোয়েস্টে নিজস্ব কোনো সিস্টেম মেসেজ নেই** — তাই এজেন্ট তার নিয়ম রাখে আর চ্যাট UI সরাসরি-কোডিং আচরণ পায়। `MOE_PRESET=off` দিয়ে বন্ধ করুন।

একটি অ্যাবলিটারেটেড চেকপয়েন্ট প্রশিক্ষিত রিফিউজাল অভ্যাস ফেলে দেয়; প্রিসেট চ্যাট টেমপ্লেটে যা বাকি থাকে তা ফেলে দেয়। কোনোটিই মডেলকে নির্ভুল করে না: 3-বিট কোয়ান্ট হুবহু সংখ্যা ও বিরল API নিয়ে অসতর্ক, তাই টেস্ট কাছাকাছি রাখুন।

## ডকুমেন্টেশন

- [`MOE.md`](../../MOE.md) — পূর্ণ ব্যবহারকারী গাইড: সেটআপ, গতির মাপ, এজেন্ট, প্রিসেট, ক্যাটালগ।
- [`MOE.md`](../MOE.md) — ডিজাইন নোট: ইঞ্জিন লেয়ারে কী বদলেছে, কেন অ্যাবলেশন, কোয়ান্ট কীভাবে বেছে নেওয়া হয়।
- [`UPSTREAM.md`](../UPSTREAM.md) — কী ভেন্ডর্ড, কী আমাদের, লাইসেন্স।
- [`AGENTS.md`](../../moe/AGENTS.md) — opencode এই মডেলে চললে যে নির্দেশনা লোড করে; `opencode.json` এডিটরকে লোকাল সার্ভারে পয়েন্ট করে।
- [বেঞ্চমার্ক প্রমাণ](#বেঞ্চমার্ক-প্রমাণ--আপনার-মেশিনে-চালান) — মাপা রেফারেন্স ফিগার, প্রকাশিত আপস্ট্রিম বেঞ্চমার্ক, আর সেগুলো আপনার PC-তে পুনরায় মাপার দুটি কমান্ড (`moe smoke`, `moe compare`)।
- [বাগ রিপোর্ট করুন বা মডেলের অনুরোধ করুন](https://github.com/ashiqurrahmananik/moe-uncensored-ai/issues) — আপনার `moe check --json` আউটপুট দিন; সমস্যা সাইজ করতে প্রয়োজনীয় সবকিছু তাতে আছে।

## প্রয়োজনীয়তা

- এজেন্ট শেলের জন্য Windows 11 (PowerShell); সার্ভার নিজে ক্রস-প্ল্যাটফর্ম।
- Python 3.10 বা নতুন।
- একটি প্রিবিল্ট ইঞ্জিন বাইনারি, যা `moe setup` ডাউনলোড করে। C কম্পাইলার ও `make` থাকলে সোর্স থেকে বিল্ডও কাজ করে।
- ডিফল্ট মডেলের জন্য ~12 GB ডিস্ক, ইঞ্জিনের জন্য আরও কয়েক GB।

## কীভাবে তৈরি

ইঞ্জিন, প্ল্যানার, গেটওয়ে ও ওয়েব UI একটি আপস্ট্রিম Apache-2.0 প্রজেক্ট থেকে ভেন্ডর্ড। এই প্রজেক্টের যোগ করা স্তর হলো অনসেন্সরড ক্যাটালগ ও প্ল্যানার অপশন, উত্তর প্রিসেট, Hugging Face ইনস্টলার, `moe` কমান্ড ও এজেন্ট — [`UPSTREAM.md`](../UPSTREAM.md) ও [`NOTICE`](../../NOTICE) দেখুন।

## স্পনসর

MoE Uncensored AI ফ্রি ও ওপেন সোর্স। এটি আপনার কাজে লাগলে, এককালীন স্পনসরশিপ কাজটি এগিয়ে নিতে সাহায্য করে:

<p align="center">
  <a href="https://buymeacoffee.com/ashiquranik"><img src="https://cdn.buymeacoffee.com/buttons/v2/default-yellow.png" height="42" alt="Buy Me a Coffee"></a>
</p>

## লাইসেন্স

Apache License 2.0 — [`LICENSE`](../../LICENSE) ও [`NOTICE`](../../NOTICE) দেখুন।
