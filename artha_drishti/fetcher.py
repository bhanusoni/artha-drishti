"""Downloads earnings reports to disk; uses MD5 sidecar to skip re-downloads."""

import hashlib
from pathlib import Path

import requests
from sec_edgar_downloader import Downloader

from artha_drishti.earnings_calendar import EarningsEvent
from artha_drishti.config import config
from artha_drishti.utils.logger import get_logger
from artha_drishti.utils.pipeline import pipeline_stage

logger = get_logger(__name__)

_INDIAN_EXCHANGES = {"NSE", "BSE"}
_REQUEST_TIMEOUT = 30


def compute_hash(file_path: str) -> str:
    """Return the MD5 hex digest of the file at file_path."""
    md5 = hashlib.md5()
    with Path(file_path).open("rb") as fh:
        for chunk in iter(lambda: fh.read(8192), b""):
            md5.update(chunk)
    return md5.hexdigest()


def check_document_cache(file_path: str) -> bool:
    """Return True if file and matching .md5 sidecar both exist with matching hashes."""
    path = Path(file_path)
    md5_path = path.with_suffix(path.suffix + ".md5")
    if not path.exists() or not md5_path.exists():
        return False
    stored = md5_path.read_text().strip()
    return stored == compute_hash(file_path)


def save_with_hash(content: bytes, file_path: str) -> str:
    """Write content to file_path and create a .md5 sidecar; return file_path."""
    path = Path(file_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(content)

    md5_path = path.with_suffix(path.suffix + ".md5")
    md5_path.write_text(hashlib.md5(content).hexdigest())

    logger.info(f"Saved {len(content)} bytes → {path}")
    return file_path


def _fetch_bse(event: EarningsEvent, dest_dir: Path) -> str | None:
    """Attempt to download a quarterly results PDF from BSE India."""
    # BSE requires a numeric scrip code (e.g. 500209 for Infosys), not the yfinance
    # ticker symbol. A scrip-code lookup table or API call is needed for a robust
    # implementation. Logged as not-yet-implemented; Phase 2 will add scrip mapping.
    logger.warning(
        f"{event.ticker}: BSE source requires scrip-code mapping — not yet implemented"
    )
    return None


def _fetch_edgar(event: EarningsEvent, dest_dir: Path) -> str | None:
    """Download the most recent 10-Q or 8-K from SEC EDGAR for a US ticker."""
    ticker_clean = event.ticker.split(".")[0]
    edgar_dir = dest_dir / "edgar"
    edgar_dir.mkdir(parents=True, exist_ok=True)

    try:
        dl = Downloader("ArthaDrishti", "contact@arthadrishti.local", str(edgar_dir))
        for form in ("10-Q", "8-K"):
            dl.get(form, ticker_clean, limit=1, after=f"{event.year - 1}-01-01")
            filing_base = edgar_dir / "sec-edgar-filings" / ticker_clean / form
            if filing_base.exists():
                # Return path to first downloaded file
                for filing_file in filing_base.rglob("*.htm"):
                    return str(filing_file)
                for filing_file in filing_base.rglob("*.txt"):
                    return str(filing_file)
    except Exception as exc:
        logger.warning(f"{event.ticker}: EDGAR fetch failed — {exc}")

    return None


@pipeline_stage("Fetcher")
def fetch_report(event: EarningsEvent) -> str | None:
    """Download the earnings report for event; return local path or None on failure."""
    dest_dir = Path(config.reports_dir) / event.ticker / event.quarter

    # Check document cache first
    for candidate in (dest_dir / "raw.pdf", dest_dir / "raw.txt"):
        if check_document_cache(str(candidate)):
            logger.info(f"{event.ticker}/{event.quarter}: cache hit → {candidate}")
            return str(candidate)

    # Try sources in priority order
    if event.exchange in _INDIAN_EXCHANGES:
        result = _fetch_bse(event, dest_dir)
    else:
        result = _fetch_edgar(event, dest_dir)

    if result is None:
        logger.warning(f"{event.ticker}/{event.quarter}: no source found")

    return result
