"""Reopen a fictional decision at a chosen evidence cutoff."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from earth_rehearsal.followup import audit


def unique(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError('duplicate JSON key')
    return dict(pairs)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', type=Path)
    parser.add_argument('--as-of', required=True)
    args = parser.parse_args()
    try:
        with args.case.open('rb') as stream:
            data = stream.read(100_001)
        if len(data) > 100_000:
            raise ValueError('use a small case')
        case = json.loads(data, object_pairs_hook=unique)
        print(json.dumps(audit(case, args.as_of), indent=2, allow_nan=False))
    except (KeyError, ValueError, OSError, TypeError, RecursionError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
