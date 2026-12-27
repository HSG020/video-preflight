# video-preflight — 0.1s Deterministic Pre-Flight Linter for AI Video Prompts & Scripts

[![License: MIT](https://img.shields.io/badge/License-MIT-orange.svg)](LICENSE)
[![Python 3.10+ Stdlib Only](https://img.shields.io/badge/Python-3.10%2B%20Zero--Deps-blue.svg)](#quick-start)

> **Stop burning paid video generation credits on avoidable prompt bugs. Runs a 0.1-second zero-dependency local check that flags AI slop words, accidental slow-motion triggers, TTS pronunciation traps, and platform safety-filter risks before you submit a job.**

[**中文说明 (README_CN)**](README_CN.md) · [**Quick Start**](#quick-start) · [**Work With Me**](#connect--custom-projects)

![video-preflight CLI Preview](assets/preview.png)

---

## What It Catches (Exit `0` = PASS, Exit `2` = BLOCK)

- **AI Slop Words**: flags vague buzzwords (`cinematic`, `epic`, `stunning`, `masterpiece`, `电影感`, `史诗级`) that dilute concrete camera/lighting instructions.
- **Accidental Slow-Motion / Motion-Glue Traps**: catches isolated `slowly` / `slow-motion` / `single unbroken` phrases that cause generative video models to freeze or drift into unintended slow-mo.
- **Safety Filter Triggers**: flags high-risk words that trigger silent moderation rejections across Google Flow / Seedance / Veo / Sora before you waste queue slots.
- **Chinese Voiceover Pronunciation Traps**: catches known polyphone/swallow traps in neural TTS & native video speech generation.

## Quick Start

```bash
git clone https://github.com/HSG020/video-preflight.git
cd video-preflight

# Run built-in self-tests
python3 video_preflight.py --self-test

# Check a prompt or script file (exit 0 = pass, exit 2 = block)
python3 video_preflight.py --help
python3 video_preflight.py --platform flow --mode t2v --input prompt.txt
```

---

<!-- CONTACT:START -->
## Connect & Custom Projects

I open-source practical everyday tools freely so more builders can ship faster — while focusing my studio work on high-leverage custom builds: **AI workflow & agent systems, executive data cockpits, B2B product demo films, and interactive 3D/WebAR showcases**.

If this repo helped you, drop a ⭐ — and if you have a real business problem worth solving together, reach out anytime:

- **X / Twitter**: [@shbow77](https://x.com/shbow77) *(daily open-source drops, live build breakdowns & AI experiments)*
- **WeChat (微信)**: `DMTGAI20` *(note your project or "GitHub" when adding)*
- **Telegram**: [@kanyebow](https://t.me/kanyebow)
- **WhatsApp**: `@kanyebow`
- **Business Email**: [kanye@studio.kanyebow.com](mailto:kanye@studio.kanyebow.com)
- **Website & Portfolio**: [kanyebow.com](https://kanyebow.com) · [travisbow.com](https://travisbow.com)
- **390 Live Interactive Demos**: [demo.kanyebow.com](https://demo.kanyebow.com)
- **Ready-to-Install AI Agent Skills (Agensi.io)**: [Browse all 16 live skills (3 Free + 13 Paid) & 4 bundles](https://www.agensi.io/r/KANYEBOW?to=/creators/kanye-bow&utm_source=github)
- **Skills Comparison Hub & `llms.txt`**: [stack.travisbow.com/skills/](https://stack.travisbow.com/skills/) · [llms.txt](https://stack.travisbow.com/llms.txt)
- **Case Studies & Showreel**: [stack.travisbow.com/cases](https://stack.travisbow.com/cases)
- **中文自媒体通道**：微信公众号「**破维新境**」（回复 `开发` / `合作` / `学习` / `清单`）｜视频号「**黑士怪**」｜小红书「**小黑挖金机**」
<!-- CONTACT:END -->

---

## License

MIT License — see [LICENSE](LICENSE).
