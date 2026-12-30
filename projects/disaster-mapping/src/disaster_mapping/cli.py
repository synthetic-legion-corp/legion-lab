"""CLI: python -m disaster_mapping.cli --seed 42 [--fault sensor_dropout|estop]"""
import argparse, json
from .sim import run_mapping
def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--fault", choices=["sensor_dropout", "estop"], default=None)
    a = ap.parse_args(argv); print(json.dumps(run_mapping(a.seed, a.fault), indent=2, sort_keys=True))
if __name__ == "__main__": main()
