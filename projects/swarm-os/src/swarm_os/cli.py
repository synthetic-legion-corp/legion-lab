"""CLI: python -m swarm_os.cli [--seed N] [--nodes N] [--fault F]."""
from __future__ import annotations

import argparse
import json

from .sim import run_swarm


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Legion Lab swarm-os simulated civilian swarm mission")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--nodes", type=int, default=6)
    parser.add_argument("--fault", choices=["estop", "partition"], default=None)
    args = parser.parse_args(argv)
    print(json.dumps(run_swarm(seed=args.seed, node_count=args.nodes,
                               inject_fault=args.fault),
                     indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
