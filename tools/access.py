"""Compare expansion and a second site in an entirely fictional hospital network."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from earth_rehearsal.regional_access import compare


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--outer-demand', type=int, default=40, help='daily slots, 0 to 120')
    parser.add_argument('--minutes', type=int, default=30, help='inclusive cutoff, 12 to 50')
    args = parser.parse_args()
    try:
        print(json.dumps(compare(args.outer_demand, args.minutes), indent=2))
    except ValueError as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
