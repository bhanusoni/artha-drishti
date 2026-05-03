"""Entry point for EarningsIQ. Loads config and kicks off the run loop."""

import os
from dotenv import load_dotenv

load_dotenv()


def run() -> None:
    # TODO Phase 1: wire up scheduler, portfolio loader, and fetcher
    print("run() not yet implemented — coming in Phase 1.")


def main() -> None:
    print("EarningsIQ v0.1.0 — starting...")
    print(f"  OLLAMA_MODEL   : {os.getenv('OLLAMA_MODEL', 'not set')}")
    print(f"  PORTFOLIO_PATH : {os.getenv('PORTFOLIO_PATH', 'not set')}")
    run()


if __name__ == "__main__":
    main()
