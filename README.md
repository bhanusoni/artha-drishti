# EarningsIQ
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
- Downloads the full report (SEC EDGAR for US stocks, IR pages for Indian stocks)
- Runs a local LLM (Ollama) to extract revenue growth, EPS beat/miss, and forward guidance
- Generates a personalised **Hold / Trim / Exit** verdict anchored to your buy price
- Delivers a clean digest to Telegram at 08:00 every morning — zero cloud, zero cost

## Architecture

See ARCHITECTURE.md — diagram coming in Phase 3.

## Design decisions

**Why BUSL over MIT**
EarningsIQ is personal tooling that required real investment to build. BUSL keeps it free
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
PDFs are parsed once and the text is cached. LLM responses are cached by (ticker, report_date).
Re-running the scheduler on the same day makes zero additional LLM calls.

## What is deliberately deferred and why

| Feature | Deferred to | Reason |
|---|---|---|
| Multi-agent supervisor | Phase 5 | Premature before prompts are stable |
| Email delivery | Phase 6 | Telegram covers the MVP notification need |
| Web UI dashboard | Phase 7 | CLI + Telegram is sufficient for personal use |
| Broker API integration | Phase 8 | Read-only analysis is safer for MVP |
| Multi-user support | Phase 9 | Single-user assumption simplifies auth and data model |

## Quickstart

```bash
git clone <repo-url> earningsiq
cd earningsiq
make setup          # creates venv, installs deps, copies .env.example → .env
cp config/portfolio.csv.example config/portfolio.csv
# edit config/portfolio.csv with your tickers and buy prices
# edit .env with your Telegram bot token and Ollama model
make run
```

## Roadmap

| Phase | Description |
|---|---|
| 0 | Foundation — project skeleton, config, Makefile (current) |
| 1 | Portfolio loader and earnings calendar (yfinance) |
| 2 | Report fetcher — SEC EDGAR + IR page fallback |
| 3 | LLM pipeline — Ollama analyst and verdict agents |
| 4 | Telegram notification and APScheduler daily trigger |
| 5 | Multi-agent supervisor for parallel ticker processing |
| 6 | Email fallback notification |
| 7 | Local web dashboard (FastAPI + HTMX) |
| 8 | Broker API read integration (Zerodha Kite) |
| 9 | Multi-portfolio and multi-user support |

## License

BUSL 1.1 — free for personal use. Commercial use restricted until 2029-01-01,
after which this project is available under Apache License 2.0.
See LICENSE for full terms.
