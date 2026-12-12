"""Inspect an assistant suggestion, then return a human-authored proposal."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from earth_rehearsal.reviewer import propose, suggest


def load(path):
    def unique(pairs):
        if len(dict(pairs)) != len(pairs):
            raise ValueError('duplicate field')
        return dict(pairs)
    with path.open('rb') as stream:
        data = stream.read(1_000_001)
    if len(data) > 1_000_000:
        raise ValueError('oversize input')
    return json.loads(data, object_pairs_hook=unique)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('case', type=Path)
    parser.add_argument('question', nargs='?')
    parser.add_argument('--suggestion', type=Path)
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument('--note')
    choice.add_argument('--from-hearing', nargs=2, type=Path, metavar=('NOTE', 'HEARING'))
    args = parser.parse_args()
    try:
        case = load(args.case)
        if args.suggestion and args.question is None:
            suggestion = load(args.suggestion)
            if args.from_hearing:
                receipt, hearing = map(load, args.from_hearing)
                result = propose(case, suggestion, receipt=receipt, source=hearing['evidence'])
            else:
                result = propose(case, suggestion, args.note)
        elif args.question and not (args.suggestion or args.from_hearing or args.note is not None):
            result = suggest(case, args.question)
        else:
            raise ValueError('ask a question or supply a saved suggestion and correction')
        print(json.dumps(result, indent=2))
    except (OSError, KeyError, ValueError, TypeError, RecursionError, OverflowError) as exc:
        parser.error(str(exc))


if __name__ == '__main__':
    main()
