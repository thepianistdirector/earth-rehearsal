"""Create a portable review, preview a proposed edit or record a human decision."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from earth_rehearsal import packet


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    for name in ('export', 'preview', 'apply', 'undo'):
        sub = commands.add_parser(name)
        sub.add_argument('source', type=Path)
        if name == 'export':
            sub.add_argument('--ids', nargs='+', required=True)
        if name in ('preview', 'apply'):
            sub.add_argument('proposal', type=Path)
        if name == 'apply':
            sub.add_argument('--accept', required=True, help='digest shown by preview')
        if name == 'undo':
            sub.add_argument('--revision', required=True)
        if name != 'preview':
            sub.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    try:
        if args.action == 'export':
            data = packet.load(args.source)
            case = packet.select(data['evidence'] if 'evidence' in data else data, args.ids)
        else:
            case = packet.read(args.source)
            if args.action == 'undo':
                case = packet.undo(case, args.revision)
            else:
                proposal = packet.load(args.proposal)
                if args.action == 'preview':
                    print(json.dumps(packet.preview(case, proposal), indent=2))
                    return 0
                case = packet.accept(case, proposal, args.accept)
        if args.out.resolve().is_relative_to(args.source.resolve()):
            raise ValueError('choose a fresh directory outside the source')
        packet.write(args.out, case)
        print(case['revision'])
        return 0
    except (ValueError, KeyError, TypeError, OSError, RecursionError, OverflowError) as exc:
        print(f'REFUSED: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
