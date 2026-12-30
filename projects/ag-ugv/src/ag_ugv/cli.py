"""CLI: python -m ag_ugv.cli [slug] [--seed N]  (simulation only)."""
from __future__ import annotations

import argparse
import json

from .sim import run_mission
from .ugvs import PROFILES


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Legion Lab ag-ugv simulated mission")
    parser.add_argument("slug", nargs="?", default="legion-scout",
                        choices=sorted(PROFILES))
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args(argv)
    print(json.dumps(run_mission(args.slug, seed=args.seed), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
