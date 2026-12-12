"""Local domain queries. Read a single JSON object from stdin or use --mcp."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from earth_rehearsal import decision_tools as tools


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', nargs='?')
    parser.add_argument('--mcp', action='store_true')
    args = parser.parse_args()
    if args.mcp:
        if args.operation:
            parser.error('choose either --mcp or an operation')
        tools.serve(sys.stdin.buffer, sys.stdout)
        return 0
    try:
        result = tools.describe() if not args.operation else tools.call(
            args.operation, tools.decode(sys.stdin.buffer.read(tools.LIMIT + 1)))
        print(json.dumps(result, indent=2))
        return 0
    except tools.ERRORS:
        print('REFUSED. Check the operation, arguments and domain bounds.', file=sys.stderr)
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
