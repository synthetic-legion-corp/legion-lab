"""CLI: python -m infrastructure_inspection.cli --seed 42 [--fault wind|estop]"""
import argparse, json
from .sim import run_inspection
def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--fault", choices=["wind", "estop"], default=None)
    a = ap.parse_args(argv); print(json.dumps(run_inspection(a.seed, a.fault), indent=2, sort_keys=True))
if __name__ == "__main__": main()
