# ArthaDrishti
> Your portfolio's earnings analyst — local, private, and delivered before the market opens.

## The problem

Managing 50+ stocks across exchanges means earnings season never really ends. Every week
brings a fresh batch of quarterly reports — PDFs buried in investor-relations pages, press
releases that bury the signal in boilerplate, and guidance commentary that requires context
you built up over months of watching the stock. Missing one report on a core holding can mean
sitting through a 10% gap-down you could have seen coming.

The tooling available today either costs money (Bloomberg, Refinitiv), leaks your portfolio
to a cloud provider, or produces generic summaries with no awareness of your actual entry
price. If you bought INFY at ₹1420 versus ₹1800, the verdict on a flat quarter is
completely different — and no off-the-shelf tool knows that.

## What it does

- Monitors your portfolio tickers daily and detects new earnings reports automatically
- Downloads the full report (SEC EDGAR for US stocks, BSE filings for Indian stocks)
- Runs a local LLM (Ollama) to extract revenue growth, EPS beat/miss, and forward guidance
- Generates a personalised **Hold / Trim / Exit** verdict anchored to your buy price
- Delivers a clean digest to Telegram at 08:00 every morning — zero cloud, zero cost

## Architecture

See ARCHITECTURE.md — diagram coming in Phase 3.

## Design decisions

**Why BUSL over MIT**
ArthaDrishti is personal tooling that required real investment to build. BUSL keeps it free
for personal use while ensuring commercial SaaS products built on top require a conversation.

**Why local-first / Ollama**
Your portfolio is sensitive. Sending buy prices and tickers to OpenAI or Anthropic is a
privacy trade-off this tool refuses to make. A local 8B model running on a laptop is
sufficient for extracting structured signals from earnings text.

**Why single-agent for MVP vs full multi-agent**
A supervisor + parallel agents adds latency and complexity that isn't justified until the
pipeline is proven correct end-to-end. Phase 5 introduces parallelism once the prompts are
stable.

**Why SQLite over Postgres**
This runs on a laptop. SQLite has zero ops overhead, survives sleep/wake cycles, and the
dataset (50 tickers × 4 quarters × a few KB of LLM output) will never stress it.

**Cache strategy: document → LLM response**
PDFs are parsed once and the extracted text is stored as a sidecar file. LLM responses are
cached by (ticker, report_date) in SQLite. Re-running the pipeline on the same day makes
zero additional downloads or LLM calls.

## What is deliberately deferred and why

| Feature | Deferred to | Reason |
|---|---|---|
| BSE scrip-code mapping | Phase 2 | Requires a lookup table; pipeline structure proven first |
| LLM analyst and verdict | Phase 3 | Clean text extraction must be solid before LLM work |
| Multi-agent supervisor | Phase 5 | Premature before prompts are stable |
| Email delivery | Phase 6 | Telegram covers the MVP notification need |
| Web UI dashboard | Phase 7 | CLI + Telegram is sufficient for personal use |
| Broker API integration | Phase 8 | Read-only analysis is safer for MVP |
| Multi-user support | Phase 9 | Single-user assumption simplifies auth and data model |

## Quickstart

```bash
git clone <repo-url> artha-drishti
cd artha-drishti
make setup
cp config/portfolio.csv.example config/portfolio.csv
# edit config/portfolio.csv with your tickers and buy prices
# edit .env with your Telegram bot token and Ollama model
make run
```

## Project structure

```
artha-drishti/
├── artha_drishti/
│   ├── config.py              ← singleton config loaded from .env
│   ├── main.py                ← pipeline entry point
│   ├── portfolio.py           ← CSV loader and validator
│   ├── earnings_calendar.py   ← yfinance earnings calendar
│   ├── fetcher.py             ← report downloader (BSE / SEC EDGAR)
│   ├── extractor.py           ← PDF/TXT → clean text
│   ├── scheduler.py           ← APScheduler daily job
│   ├── db/
│   │   ├── connection.py      ← SQLite context manager + migrations
│   │   ├── processed_reports_repo.py
│   │   └── run_log_repo.py
│   └── utils/
│       ├── logger.py          ← centralised logging
│       └── pipeline.py        ← stage decorator
├── config/
│   └── portfolio.csv.example
├── tests/
├── data/                      ← reports and SQLite DB (git-ignored)
├── logs/                      ← run logs (git-ignored)
├── Makefile
├── requirements.txt
└── .env.example
```

## Roadmap

| Phase | Status | Description |
|---|---|---|
| 0 | Done | Project skeleton — config, Makefile, folder structure |
| 1 | Done | Data pipeline — portfolio loader, earnings calendar, fetcher, extractor |
| 2 | Next | BSE scrip-code mapping and report download for Indian stocks |
| 3 | Planned | LLM pipeline — Ollama analyst and verdict agents |
| 4 | Planned | Telegram notification and APScheduler daily trigger |
| 5 | Planned | Multi-agent supervisor for parallel ticker processing |
| 6 | Planned | Email fallback notification |
| 7 | Planned | Local web dashboard (FastAPI + HTMX) |
| 8 | Planned | Broker API read integration (Zerodha Kite) |
| 9 | Planned | Multi-portfolio and multi-user support |

## License

BUSL 1.1 — free for personal use. Commercial use restricted until 2029-01-01,
after which this project is available under Apache License 2.0.
See LICENSE for full terms.
