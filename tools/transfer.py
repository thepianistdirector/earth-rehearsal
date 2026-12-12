"""Check whether a synthetic hospital coverage ranking travels to another region."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from earth_rehearsal.transfer import assess


def read(path):
    def unique(pairs):
        if len(dict(pairs)) != len(pairs):
            raise ValueError('duplicate field')
        return dict(pairs)

    with path.open('rb') as stream:
        raw = stream.read(100_001)
    if len(raw) > 100_000:
        raise ValueError('use a small access report')
    return json.loads(raw, object_pairs_hook=unique)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('original', type=Path)
    parser.add_argument('receiving', type=Path)
    args = parser.parse_args()
    try:
        result = assess(read(args.original), read(args.receiving))
        print(json.dumps(result, indent=2))
        return 1 if result['status'] == 'WITHHELD' else 0
    except (ValueError, KeyError, OSError, TypeError, AttributeError, OverflowError, RecursionError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    raise SystemExit(main())
