# Architecture

## Overview
_EarningsIQ is a local-first pipeline: portfolio CSV → earnings calendar → report fetch → LLM analysis → verdict → Telegram digest._

## System diagram
_Placeholder — ASCII diagram coming in Phase 3._

## Data pipeline
_Raw PDF/HTML reports are downloaded per ticker, parsed to plain text, and passed to the LLM analyst agent._

## Cache layers
_Two-level cache: (1) parsed document text in SQLite so pdfplumber runs once per file; (2) LLM response cached by (ticker, report_date) so Ollama is not re-queried on reruns._

## LLM pipeline
_Single Ollama call per ticker: analyst prompt → structured AnalystOutput → verdict prompt → Verdict. No streaming in MVP._

## Multi-agent design (future)
_Phase 5 will introduce a supervisor agent coordinating analyst, verdict, and a new risk-scoring agent in parallel._

## Notification layer
_APScheduler fires at 08:00 daily; python-telegram-bot delivers the digest. Email is a Phase 6 fallback._

## Design decisions
_See README.md § Design decisions for the rationale behind BUSL, local-first, SQLite, and single-agent MVP._

## What was deferred and why
_See README.md § What is deliberately deferred and why._
