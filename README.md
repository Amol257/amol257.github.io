# amol257.github.io — Portfolio

[![Portfolio Live](https://img.shields.io/badge/Live-amol257.github.io-00FF41?style=for-the-badge&logo=github&logoColor=black&labelColor=0D1117)](https://amol257.github.io)
[![LinkedIn](https://img.shields.io/badge/LinkedIn-Connect-0A66C2?style=for-the-badge&logo=linkedin&logoColor=white&labelColor=0D1117)](https://www.linkedin.com/in/amol-singhal257/)
[![Email](https://img.shields.io/badge/Email-amol.singhal25@gmail.com-EA4335?style=for-the-badge&logo=gmail&logoColor=white&labelColor=0D1117)](mailto:amol.singhal25@gmail.com)

Personal portfolio of **Amol Singhal** — Data Analyst Intern at Ikaai India Research Pvt. Ltd., MBA (Business Analytics) candidate at NMIMS CDOE, and B.Tech CSE (Data Science) graduate.

---

## Overview

A single-file, production-grade portfolio site built without any frontend framework. Every visual, interaction, and animation is handcrafted in vanilla HTML, CSS, and JavaScript. The design prioritises recruiter readability with editorial typography and a minimal dark-mode-first aesthetic.

### Design System

| Token | Value |
|---|---|
| Background | `#000000` |
| Ink | `#f0ece4` |
| Accent | `#c8ff00` (lime) |
| Display font | Bebas Neue |
| Mono font | DM Mono |
| Serif font | Fraunces |

Light mode (`[data-theme="light"]`) switches to a warm parchment palette (`#f5f0e8` / amber `#8a5a00`).

---

## Features

- **Cinematic loader** — name types out letter-by-letter with a blinking cursor and expanding progress line
- **Canvas effects** — three simultaneous WebGL-style canvas animations: floating particle mesh, perspective grid, and a neural-network node system that colour-shifts per section
- **Sticky project dashboard** — a live-preview pane shows bespoke SVG data visualisations (fund leaderboard, risk heatmap, AQI bar chart, pipeline diagram) as you hover each project row
- **Expandable project rows** — click to reveal a BEFORE / PROBLEM / FIX / RESULT story card with full stack tags
- **Expandable experience rows** — same pattern for work history with bullet points and tech tags
- **Skills orbital** — rotating orbital paths around a central avatar; each skill tag orbits at a different radius and speed
- **Marquee divider** — animated scrolling ticker between sections
- **Theme toggle** — seamlessly swaps between dark and light with all canvas colours, SVG fills, and glow effects adapting
- **Copy-email CTA** — one-click copies email to clipboard with visual feedback
- **Film grain + scanlines** — fixed overlays for a cinematic texture
- **Custom cursor** — 10px dot that expands to 56px on hover with mix-blend-mode difference
- **Scroll-reveal** — all sections fade and translate in via IntersectionObserver
- **Scroll progress bar** — 2px accent-coloured line at the top of the viewport

---

## Sections

| # | Section | Key Content |
|---|---|---|
| 01 | HERO | Name, role tagline, location, perspective grid canvas |
| 02 | ABOUT | Bio paragraph, fact list (education, stack, certifications), KPI counters, pipeline diagram |
| 03 | SKILLS | MIS & Reporting · Data & Research · Visualization · Spreadsheets · Code & Web · AI & Cloud · Design |
| 04 | EXPERIENCE | Ikaai India · NCRTC · Internship Studio · Zidio — expandable role detail |
| 05 | SELECTED WORK | TenderScope · IKAAI Attendance Portal · Tender Tracker · PM-eBus KPI · India AQI Dashboard · FundScope |
| 06 | EDUCATION | MBA Business Analytics (NMIMS CDOE) · B.Tech CSE Data Science (ABESIT) · 6 Certifications |
| 07 | CONTACT | Email copy, GitHub, LinkedIn, CV download |

---

## Projects Showcased

### TenderScope — AI Tender Intelligence (Internal Build)
Automated tender discovery and AI relevance classification platform monitoring 1,567 active opportunities across 57 Central, state, and private portals (32 locations) with PDF parsing and `.xlsx`/CSV exports.

### IKAAI Attendance Portal (Internal Build)
Executive biometric attendance and leave portal with Wi-Fi device sync, monthly target & grace-rule KPIs (82.1% attendance, 856.0 logged hours), 30-day employee status calendars (`P / WFH / CL / HL / WO / P/2`), and one-click Excel/PDF exports.

### Tender Tracker (Internal Build)
Proposal operations and bid-pipeline tracker managing identified UN/NGO/Govt RFPs, pre-bid & submission countdowns, owner assignments, team workload, and dual Tracker Table / Stage Board views.

### PM-eBus Sewa KPI Dashboard
Power BI dashboards built during NCRTC internship to track live fleet operations across India's PM-eBus Sewa programme, cutting reporting time by 20–25%.

### India AQI Dashboard
Real-time national air quality tracker aggregating data from 511 CPCB monitoring stations across 28 states with Gemini AI contextual health-risk insights.
→ [amol257.github.io/aqi-dashboard](https://amol257.github.io/aqi-dashboard/)

### FundScope — Indian Mutual Fund Analyser
Composite scoring engine for 32 Indian mutual funds across 5 categories calculating CAGR, Sharpe, Alpha, and FundBot AI queries. Full-stack: Python/SQLite backend + Next.js 15 UI.
→ [amol257.github.io/fundscope](https://amol257.github.io/fundscope/)

---

## Tech Stack

```
HTML5 · CSS3 · Vanilla JavaScript
Canvas API (three simultaneous animation loops)
Google Fonts (Bebas Neue · DM Mono · Fraunces)
IntersectionObserver API
Clipboard API
```

Zero npm dependencies. Zero build step. Single `index.html` file.

---

## File Structure

```
Amol257.github.io/
├── index.html                     # Entire site — HTML + CSS + JS in one file
├── AMOL_SINGHAL_Data_Analyst.pdf  # Downloadable CV
└── README.md
```

---

## Running Locally

No build step required. Clone and open:

```bash
git clone https://github.com/Amol257/Amol257.github.io.git
cd Amol257.github.io
open index.html   # or use Live Server in VS Code
```

---

## Performance Notes

- All fonts loaded via Google Fonts with `display=swap`
- Canvas animations use `requestAnimationFrame` with lazy init after the loader completes
- Film grain sourced from `grainy-gradients.vercel.app` (single external request)
- No JavaScript frameworks, no bundlers, no runtime dependencies

---

## Contact

Data Analyst Intern at **Ikaai India Research** · Open to **Data Analyst**, **BI Analyst**, and **MIS Analyst** roles in Delhi NCR.

| Channel | Link |
|---|---|
| Portfolio | [amol257.github.io](https://amol257.github.io) |
| LinkedIn | [linkedin.com/in/amol-singhal257](https://www.linkedin.com/in/amol-singhal257/) |
| Email | amol.singhal25@gmail.com |
| GitHub | [github.com/Amol257](https://github.com/Amol257/) |
