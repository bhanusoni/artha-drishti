# ArthaDrishti — Project Plan

> **अर्थदृष्टि** | *Wealth Vision*  
> Portfolio-aware earnings intelligence. Monitors 50+ stocks, analyses earnings reports
> with a multi-agent LLM pipeline, and delivers a personalised Hold / Trim / Exit verdict
> to Telegram — running entirely on a local laptop at near-zero cost.

---

## Table of Contents

1. [Problem Statement](#1-problem-statement)
2. [What ArthaDrishti Does](#2-what-arthadrishti-does)
3. [Competitive Landscape](#3-competitive-landscape)
4. [Where We Differentiate](#4-where-we-differentiate)
5. [System Architecture](#5-system-architecture)
6. [Tech Stack](#6-tech-stack)
7. [Coding Principles](#7-coding-principles)
8. [Cache Strategy](#8-cache-strategy)
9. [LLM Usage Map](#9-llm-usage-map)
10. [Phase Plan](#10-phase-plan)
11. [Folder Structure](#11-folder-structure)
12. [License Strategy](#12-license-strategy)
13. [Roadmap to Business](#13-roadmap-to-business)

---

## 1. Problem Statement

Managing a portfolio of 50+ stocks means earnings season is unmanageable.
Every quarter, dozens of companies publish results — each with a 40–100 page
filing, a 1-hour transcript, and management commentary buried in boilerplate.

Reading them individually is impossible. Not reading them means making hold/sell
decisions blind.

Existing tools (AlphaSense, EarningsCall.ai, Trendlyne) solve this for institutional
analysts at $200–$500/month. Nothing exists for the retail investor who wants a
plain-English answer to one question:

> *"Given that I bought this stock at ₹1,240 — does this earnings report change my thesis?"*

---

## 2. What ArthaDrishti Does

- Monitors earnings calendar daily for every stock in your portfolio
- Detects new reports automatically — never processes the same report twice
- Downloads filings and transcripts from BSE/NSE (India) and SEC EDGAR (US)
- Analyses each report with a multi-agent LLM pipeline covering:
  - Revenue, EPS, margins (Analyst agent)
  - Risk factors, debt, covenant changes (Risk agent)
  - Forward guidance delta vs prior quarter (Guidance agent)
  - Management tone shift quarter-over-quarter (Tone agent)
  - Product, R&D, capex signals (CTO agent)
- Generates a **personalised verdict** — Hold / Trim / Exit — injecting your
  specific buy price, unrealised P&L, and holding period
- Sends a 5-line Telegram message with the verdict and key bullets
- Generates a structured PDF report for deep-dive reading
- Runs on a local laptop via Ollama — **zero marginal cost per report**
- Stores every verdict in SQLite for backtesting and accuracy tracking over time

---

## 3. Competitive Landscape

| Tool | Target user | Price | Gap |
|---|---|---|---|
| AlphaSense | Hedge funds, analysts | $500+/month | No personal portfolio context |
| EarningsCall.ai | Portfolio managers | $199+/month | Generic summaries only |
| Hudson Labs Co-Analyst | Buy-side analysts | Enterprise | No hold/trim/exit verdict |
| Trendlyne (India) | Indian retail | Free/paid tiers | No personalised buy-price analysis |
| Bloomberg Terminal | Institutional | $25,000+/year | Not for retail |
| Yahoo Finance | Retail | Free | No AI analysis |

**None of these know your buy price. None of them tell you what to do with your specific position.**

---

## 4. Where We Differentiate

### Portfolio-awareness (primary differentiator)
No existing tool injects your cost basis into the analysis. ArthaDrishti produces
a verdict that is specific to *your* position — not a generic market opinion.

### Indian market depth
BSE/NSE filings, management commentary in Indian business context, INR-denominated
P&L framing. Trendlyne has data but no opinionated agent pipeline.

### Multi-agent role separation
Each agent has a distinct analytical role — not a single "summarise this" prompt.
Richer, more reliable output with per-agent caching.

### Backtesting layer
Every verdict is stored. Thirty, sixty, and ninety days later, actual price
performance is checked against the verdict. Accuracy score builds over time.
No competitor tracks whether their own AI was right.

### Local-first, zero cost
Ollama + local LLMs means zero marginal cost per report for personal use.
Makes it viable to run daily across 50+ stocks.

### BUSL license
Public code, visible to all — but no competitor can commercialise it without
a separate license. Protects future business while maximising showcase value.

---

## 5. System Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                     SCHEDULER (robfig/cron)                     │
│                    Daily 8:00 AM  +  missed-run catchup         │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                     PORTFOLIO LOADER                            │
│   portfolio.csv → list[Portfolio(ticker, buy_price, qty, ...)]  │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                   EARNINGS CALENDAR                             │
│   yfinance → EarningsEvent list                                 │
│   Cross-reference: processed_reports (SQLite) → filter new only │
└───────────────────────────┬─────────────────────────────────────┘
                            │  (new reports only)
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                     FETCHER + DOCUMENT CACHE                    │
│   BSE/NSE URL (India) or sec-edgar-downloader (US)              │
│   Hash check → skip if already on disk                          │
│   Save: data/reports/{ticker}/{quarter}/raw.pdf                 │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                  EXTRACTOR + SIDECAR CACHE                      │
│   pdfcpu → clean text                                           │
│   Save: extracted.txt alongside raw.pdf (never re-extract)      │
└───────────────────────────┬─────────────────────────────────────┘
                            │
              ┌─────────────┤  (Phase 4+: RAG layer)
              │             │   Qdrant chunks + embeddings
              │             │   Embedding cache (hash-based)
              │             ▼
┌─────────────────────────────────────────────────────────────────┐
│              MULTI-AGENT CREW (Go interfaces + goroutines)      │
│                                                                 │
│  ┌──────────────┐ ┌──────────────┐ ┌──────────────┐            │
│  │ Analyst      │ │ Risk         │ │ Guidance     │            │
│  │ Revenue, EPS │ │ Debt, risks  │ │ Fwd guidance │            │
│  │ margins, YoY │ │ covenants    │ │ delta        │            │
│  └──────────────┘ └──────────────┘ └──────────────┘            │
│  ┌──────────────┐ ┌──────────────┐                             │
│  │ Tone Delta   │ │ CTO          │                             │
│  │ Mgmt tone    │ │ Product, R&D │                             │
│  │ QoQ shift    │ │ capex        │                             │
│  └──────────────┘ └──────────────┘                             │
│                                                                 │
│  Each agent: LLM response cache (SQLite, key=ticker+quarter+agent)│
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                     SYNTHESIZER                                 │
│   Merge all agent JSON outputs → coherent summary               │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                  PORTFOLIO VERDICT AGENT                        │
│   Inject: buy_price, current_price, holding_period, weight      │
│   Output: Hold / Trim / Exit + 3-bullet reasoning               │
│   (Not cached — personal context changes daily)                 │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                  ┌─────────┴──────────┐
                  ▼                    ▼
┌────────────────────┐    ┌────────────────────────────────────┐
│  TELEGRAM NOTIFIER │    │  PDF REPORT GENERATOR (Phase 6)    │
│  5-line summary    │    │  gofpdf structured analyst report  │
│  + verdict badge   │    │  Email delivery with attachment    │
└────────────────────┘    └────────────────────────────────────┘
                  │
                  ▼
┌─────────────────────────────────────────────────────────────────┐
│                  VERDICT STORE (SQLite)                         │
│   Store every verdict for backtesting                           │
│   Check price 30/60/90 days later → track AI accuracy          │
└─────────────────────────────────────────────────────────────────┘
```

---

## 6. Tech Stack

| Layer | Tool | Rationale |
|---|---|---|
| Language | Go 1.22+ | Compiled, fast startup, built-in concurrency for parallel agent pipelines |
| LLM (local) | Ollama + Llama 3.1 8B via `ollama/ollama` Go SDK | Zero cost, runs on laptop, good enough for summarisation |
| LLM (optional cloud) | Claude Haiku via Anthropic Go SDK | ~₹0.50/report, use for triage + Telegram compression |
| Agent framework | Custom Go interfaces + goroutines | No Go equivalent to CrewAI; interfaces + `sync.WaitGroup` handle parallel agents cleanly |
| RAG / vector store | Qdrant (`qdrant/go-client`) | Go-native client, fully local Docker deployment |
| Chunking | Custom sliding-window splitter | LangChain not available in Go; 20-line implementation is all that's needed |
| Earnings data | Direct HTTP + JSON (yfinance-compatible endpoints) | `net/http` + `encoding/json` — no extra dependency |
| Indian stocks | BSE/NSE filing URLs via `net/http` | NSE/BSE native coverage |
| PDF extraction | `pdfcpu` (`pdfcpu/pdfcpu`) | Pure Go, handles large financial PDFs |
| PDF generation | `jung-kurt/gofpdf` | Lightweight Go PDF generator, no browser dependency |
| Scheduler | `robfig/cron` v3 | De facto Go cron library, handles missed-run catchup |
| Notifications | `go-telegram-bot-api/telegram-bot-api` + `net/smtp` | Zero cost |
| Storage | SQLite via `modernc.org/sqlite` | Pure Go (no CGo), right tool for single-user, zero infra |
| Dynamic prices | Direct HTTP polling (yfinance-compatible) | Free, sufficient for daily runs |
| Real-time prices | Alpaca Markets WebSocket via `gorilla/websocket` | Free tier, future phase |
| Filing download | Custom SEC EDGAR HTTP client | EDGAR has a clean REST API; 30-line Go client covers it |
| Environment | `joho/godotenv` | Go equivalent of python-dotenv |
| Testing | Go built-in `testing` + `testify` | No external framework needed; `testify` for assertions |
| Dependency mgmt | Go modules (`go.mod` / `go.sum`) | Built-in, reproducible, no virtualenv overhead |

---

## 7. Coding Principles

These patterns are enforced from Phase 0. They exist to eliminate duplication
and make the codebase readable to any engineer in 5 minutes.

### Config singleton
One `internal/config/config.go` loaded from `.env` via `godotenv`. Exported as a
package-level `var Config` initialised once with `sync.Once`. No other package
calls `os.Getenv()` directly.

### Repository pattern for SQLite
Each DB table has a dedicated repository struct (`ProcessedReportsRepo`, `LLMCacheRepo`,
`RunLogRepo`, `VerdictRepo`) behind an interface. Raw SQL never appears outside these
structs. One shared `*sql.DB` handle, opened once in `internal/db/connection.go`.

### LLM client wrapper
One `internal/llm/client.go` with a `Client` struct and a single `Call(ctx, prompt)` method.
Cache check, LLM call, cache write — all in one place. No agent ever calls Ollama directly.

### Agent interface
All agents implement the `Agent` interface:
```go
type Agent interface {
    Analyse(ctx context.Context, text string) (map[string]any, error)
}
```
Cache check and write are handled by a shared `CachedAgent` wrapper, not duplicated per agent.

### Prompt builder
Shared `internal/prompts/builder.go` constructs all prompts from role + task + output_schema.
Returns a plain `string`. Prompt structure never duplicates across agents.

### Pipeline stage wrapper
`PipelineStage(name string, fn func() error) error` in `internal/pipeline/stage.go` wraps
every public pipeline call. Consistent structured logging and error handling without copy-paste.

### Path handling
All file paths constructed via `filepath.Join`. String concatenation for paths is never used.

### Explicit errors
All errors are returned and handled explicitly. No `panic` in pipeline code.
Sentinel errors (`errors.Is`) for expected cases; wrapping (`fmt.Errorf("%w", err)`) elsewhere.

### Graceful failure
One bad ticker never crashes the whole pipeline. Every stage logs the error and continues.
The run completes and prints a failure summary to stdout.

---

## 8. Cache Strategy

Four independent cache layers. Each protects a different boundary.

```
Layer 1: Document cache
  Key:    file exists at data/reports/{ticker}/{quarter}/raw.pdf
  Check:  MD5 hash sidecar (raw.pdf.md5)
  Hit:    Skip download entirely
  Miss:   Download, save, write hash sidecar

Layer 2: Embedding cache (Phase 4+)
  Key:    MD5 hash of extracted text stored in Qdrant payload metadata
  Hit:    Skip re-chunking and re-embedding
  Miss:   Chunk, embed, store with hash

Layer 3: LLM response cache
  Key:    ticker + quarter + agent_name  (stored in SQLite llm_cache table)
  Hit:    Return stored JSON output — no LLM call
  Miss:   Call LLM, store output, return

Layer 4: Semantic similarity cache (Phase 5+)
  For interactive querying only
  Cosine similarity on query embedding vs cached queries
  Threshold: 0.92 similarity → return cached answer

Cache invalidation rule:
  If raw.pdf.md5 hash changes → invalidate all downstream caches for that
  ticker + quarter. Handles rare but real case of corrected filings.
```

---

## 9. LLM Usage Map

| LLM call | When | Cached? | Model |
|---|---|---|---|
| LLM-1: Triage | Before fetching — which reports need deep analysis? | No (fast, cheap) | Small model |
| LLM-2a: Analyst agent | Revenue, EPS, margins, YoY | Yes (ticker+quarter+analyst) | Main model |
| LLM-2b: Risk agent | Risk factors, debt, guidance cuts | Yes (ticker+quarter+risk) | Main model |
| LLM-2c: Guidance agent | Forward guidance delta | Yes (ticker+quarter+guidance) | Main model |
| LLM-2d: Tone agent | Management tone shift QoQ | Yes (ticker+quarter+tone) | Main model |
| LLM-2e: CTO agent | Product, R&D, capex signals | Yes (ticker+quarter+cto) | Main model |
| LLM-3: Synthesizer | Merge all agent outputs | Yes (ticker+quarter+synthesis) | Main model |
| LLM-4: Portfolio verdict | Inject buy price → Hold/Trim/Exit | No (personal context) | Main model |
| LLM-5: PDF narrative | Stitch agent outputs into flowing prose | Yes | Main model |
| LLM-6: Telegram compress | Full summary → 5 lines | Yes | Small model |

MVP (Phase 2) uses: LLM-2 (combined single agent), LLM-4 (verdict), LLM-6 (Telegram).
Full multi-agent added in Phase 5.

---

## 10. Phase Plan

### Phase 0 — Foundation (Days 1–3)

**Goal:** Repo is public, licensed, cloneable. No business logic yet.

| Task | Detail |
|---|---|
| GitHub repo | Create `artha-drishti`, push initial commit |
| BUSL 1.1 license | Licensor: Bhanu, Change Date: 2029-01-01 |
| Folder structure | All directories and placeholder files |
| README skeleton | Problem, architecture placeholder, design decisions |
| portfolio.csv.example | 5 Indian stock examples with all fields |
| .env.example | All environment variable placeholders |
| Makefile | setup, run, test, clean, help targets |
| Dev environment | Go 1.22+, Ollama install, `go.mod` initialised |

**Exit criteria:** `make setup` runs without errors. README explains the project.
Anyone can clone and understand the intent in 2 minutes.

---

### Phase 1 — Data pipeline (Days 4–10)

**Goal:** Reliable data in before any AI logic.

| Task | Detail |
|---|---|
| `internal/config/config.go` | `sync.Once` singleton from `.env`, imported everywhere |
| `internal/db/connection.go` | `*sql.DB` setup + schema migrations |
| `internal/db/processed_reports.go` | `Exists()`, `MarkDone()`, `MarkFailed()` |
| `internal/db/run_log.go` | `LogRun()`, `GetLastRun()` |
| `internal/portfolio/portfolio.go` | Load + validate CSV → `[]Portfolio` |
| `internal/calendar/calendar.go` | Earnings calendar HTTP fetch, filter unprocessed |
| `internal/fetcher/fetcher.go` | Download report, document cache (MD5 hash-based) |
| `internal/extractor/extractor.go` | PDF → clean text via pdfcpu, sidecar extracted.txt |
| `internal/pipeline/stage.go` | `PipelineStage()` wrapper function |
| `internal/pipeline/logger.go` | Centralised structured logger, stdout + file |
| `internal/scheduler/scheduler.go` | `robfig/cron` skeleton, missed-run catchup |
| `cmd/artha-drishti/main.go` | Orchestrates full pipeline, prints run summary |
| `*_test.go` | portfolio, calendar, extractor tests |

**Exit criteria:** `go run ./cmd/artha-drishti` fetches new earnings for
portfolio, skips already-processed, saves clean text to disk.
No LLM anywhere. Run summary printed to terminal.

---

### Phase 2 — LLM core, single agent MVP (Days 11–17)

**Goal:** Full pipeline end-to-end. This is the MVP.

| Task | Detail |
|---|---|
| `internal/llm/client.go` | `Client.Call()` with cache check + Ollama call |
| `internal/db/llm_cache.go` | `Exists()`, `Get()`, `Set()` for LLM response cache |
| `internal/prompts/builder.go` | Shared prompt construction utility |
| `internal/agents/cached.go` | `CachedAgent` wrapper — cache check, run, cache write |
| `internal/agents/analyst.go` | Combined analyst prompt (revenue + risk + guidance) |
| `internal/agents/verdict.go` | Portfolio verdict — inject buy_price → Hold/Trim/Exit |
| `internal/synthesizer/synthesizer.go` | Merge agent outputs → plain English summary |
| `internal/notify/telegram.go` | Send verdict + summary to Telegram |
| `cmd/artha-drishti/main.go` update | Wire LLM pipeline into scheduler |
| Manual test | Run on 2 real past earnings (INFY Q2, TCS Q1) |

**Exit criteria:** Telegram message arrives with verdict after `make run`.
Cache prevents double LLM calls on re-run.
**Tag: v0.1.0** — this is the MVP milestone.

---

### Phase 3 — Polish for GitHub showcase (Days 18–21)

**Goal:** Repo is interview-ready. This is what recruiters and interviewers see.

| Task | Detail |
|---|---|
| Scheduler wired | Full pipeline connected, run log in SQLite |
| Error handling | Per-ticker try/catch, failed tickers logged not crashed |
| ARCHITECTURE.md | Full system diagram, cache layers, design decisions, deferrals |
| README final | Problem → Architecture → Design decisions → Quickstart → Roadmap |
| Unit tests (6+) | Idempotency, cache key, prompt builder, verdict parser, extractor — `go test ./...` |
| docs/sample_output.md | Fake-data example of what a full report looks like |
| Demo GIF | 60-second terminal recording embedded in README |
| v0.2.0 tag | Push, update LinkedIn and resume |

**Exit criteria:** Any engineer can clone, read, and understand the system in
5 minutes. Repo is added to resume. LinkedIn post drafted.

---

### Phase 4 — RAG pipeline (Post job switch)

- Qdrant integration for local vector storage (Docker-based)
- Custom sliding-window chunker: chunk size 512 tokens, overlap 50
- Embedding cache using document MD5 hash stored in Qdrant payload
- Each agent retrieves only its relevant chunks (not full document)
- Handles 100-page filings without exceeding LLM context window
- Embedding calls via Ollama's `/api/embeddings` endpoint

---

### Phase 5 — Multi-agent crew (Post job switch)

- Separate agents: Analyst, Risk, Guidance, Tone Delta, CTO — each implements the `Agent` interface
- Parallel execution via `sync.WaitGroup` + goroutines; results collected into a shared map
- Per-agent LLM response cache (ticker + quarter + agent_name key)
- Agent output validation: `encoding/json` schema check before caching
- Confidence scoring: flag low-confidence outputs for human review

---

### Phase 6 — PDF report + email delivery (Post job switch)

- `jung-kurt/gofpdf` structured PDF report generation
- LLM-5: narrative stitcher for flowing executive summary
- Priority tier logic: top 5 holdings → full PDF, rest → digest email
- Email delivery via `net/smtp` with HTML template
- PDF stored at: data/reports/{ticker}/{quarter}/report.pdf

---

### Phase 7 — Backtesting layer (Post job switch)

This is the showcase differentiator for interviews and future investors.

- `internal/db/verdict.go`: store every Hold/Trim/Exit verdict with timestamp
- Daily cron job: check price performance at 30/60/90 days post-verdict
- Accuracy score: what % of "Exit" verdicts were followed by price drops?
- Visualisation: simple terminal table of verdict vs outcome (`text/tabwriter`)
- This creates a feedback loop — the system learns to prompt better

---

### Phase 8 — News + real-time prices (Post job switch)

- News feed per ticker (NewsAPI free tier via `net/http`)
- Sentiment agent on news headlines
- HTTP price polling every 5 minutes during market hours
- Alpaca Markets WebSocket via `gorilla/websocket` for near real-time US stocks
- Price alert: notify if stock moves >3% on no news (anomaly detection)

---

### Phase 9 — Business mode (When ready)

- Multi-user support with auth layer (Go HTTP server + JWT via `golang-jwt/jwt`)
- Per-user portfolio management via REST API (`net/http` or `chi` router)
- Stripe payments + subscription tiers
- Move from Ollama → Claude Haiku/Sonnet API (cost manageable at scale)
- BUSL license → commercial license negotiation with users
- Deploy on Railway or Fly.io (low-cost PaaS; single Go binary, no runtime)
- Domain: arthadrishti.com

---

## 11. Folder Structure

```
artha-drishti/
├── README.md
├── PLAN.md                        ← this file
├── ARCHITECTURE.md                ← system diagram + decisions (Phase 3)
├── LICENSE                        ← BUSL 1.1
├── Makefile
├── go.mod
├── go.sum
├── .env.example
├── .gitignore
├── config/
│   └── portfolio.csv.example
├── cmd/
│   └── artha-drishti/
│       └── main.go                ← entry point
├── internal/
│   ├── config/
│   │   └── config.go              ← sync.Once singleton from .env
│   ├── portfolio/
│   │   └── portfolio.go           ← CSV loader + validator
│   ├── calendar/
│   │   └── calendar.go            ← earnings calendar HTTP fetch
│   ├── fetcher/
│   │   └── fetcher.go             ← report downloader + MD5 cache
│   ├── extractor/
│   │   └── extractor.go           ← PDF → clean text (pdfcpu)
│   ├── synthesizer/
│   │   └── synthesizer.go         ← merge agent outputs
│   ├── scheduler/
│   │   └── scheduler.go           ← robfig/cron, missed-run catchup
│   ├── llm/
│   │   └── client.go              ← single Ollama wrapper
│   ├── db/
│   │   ├── connection.go          ← *sql.DB setup + migrations
│   │   ├── processed_reports.go
│   │   ├── llm_cache.go
│   │   ├── run_log.go
│   │   └── verdict.go             ← Phase 7
│   ├── agents/
│   │   ├── agent.go               ← Agent interface
│   │   ├── cached.go              ← CachedAgent wrapper
│   │   ├── analyst.go
│   │   ├── risk.go                ← Phase 5
│   │   ├── guidance.go            ← Phase 5
│   │   ├── tone.go                ← Phase 5
│   │   ├── cto.go                 ← Phase 5
│   │   └── verdict.go             ← portfolio verdict agent
│   ├── prompts/
│   │   └── builder.go
│   ├── notify/
│   │   ├── telegram.go
│   │   └── email.go               ← Phase 6
│   └── pipeline/
│       ├── stage.go               ← PipelineStage() wrapper
│       └── logger.go              ← centralised structured logger
├── internal/.../                  ← *_test.go files alongside each package
├── docs/
│   └── sample_output.md
├── data/                          ← gitignored
│   ├── artha_drishti.db
│   └── reports/
└── logs/                          ← gitignored
    └── artha_drishti.log
```

---

## 12. License Strategy

**License: Business Source License (BUSL) 1.1**

| Who | Can do what |
|---|---|
| Anyone | Read code, clone, run locally for personal use |
| Recruiters | Read, evaluate, ask questions |
| Developers | Fork and use for personal non-commercial projects |
| Competitors | Cannot ship as a commercial product without a license |
| Future customers | Purchase a commercial license from Licensor |

The code converts to Apache 2.0 automatically on 2029-01-01.

This is the same model used by HashiCorp (Terraform), Sentry, and MariaDB.
It maximises open-source visibility while protecting commercial rights.

---

## 13. Roadmap to Business

```
2026 Q3      MVP live (Phase 0–3). Personal use. Repo public.
             ↓
2026 Q4      Phase 4–5 complete. RAG + multi-agent. Open beta
             for 10–20 friends and NIT alumni.
             ↓
2027 Q1      Phase 6–7. PDF reports + backtesting layer.
             Mars Mahadasha begins — bold moves.
             ↓
2027 Q2      Phase 8. News + real-time prices.
             First commercial license discussions.
             ↓
2027 Q3      Phase 9. Multi-user, Stripe, deploy.
             Target: ₹50k MRR from 100 paying users at ₹499/month.
             ↓
2028         Dairy business operational (Feb 2027 target).
             ArthaDrishti runs as a side business.
             Evaluate: raise / stay bootstrapped / sell.
```

---

*Built by Bhanu — Senior Backend Engineer, Bangalore.*  
*For personal use, portfolio showcase*