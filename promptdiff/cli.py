'''Command line interface for promptdiff.'''
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import DiffResult, diff_files


def format_result(result: DiffResult) -> str:
    lines: list[str] = []
    for change in result.changes:
        if change.kind == 'removed':
            marker = '!' if change.constraint else '-'
            lines.append(f'{marker} {change.old_line:>4} | {change.old_text}')
        elif change.kind == 'added':
            lines.append(f'+ {change.new_line:>4} | {change.new_text}')
        else:
            marker = '!' if change.constraint else '~'
            lines.append(
                f'{marker} {change.old_line:>4}->{change.new_line:<4} | '
                f'{change.old_text} => {change.new_text}'
            )
    stats = result.stats
    lines.append('')
    lines.append(
        f'added={stats.added} removed={stats.removed} '
        f'modified={stats.modified} unchanged={stats.unchanged}'
    )
    lines.append(f'removed constraints: {len(result.removed_constraints)}')
    return chr(10).join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='promptdiff',
        description='Show line changes between two prompt revisions and flag removed constraints.',
    )
    parser.add_argument('old', help='path to the earlier prompt revision')
    parser.add_argument('new', help='path to the later prompt revision')
    parser.add_argument('--json', action='store_true', help='emit a JSON document')
    parser.add_argument(
        '--fail-on-removed',
        action='store_true',
        help='exit 1 when constraints disappear',
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        result = diff_files(Path(args.old), Path(args.new))
    except OSError as exc:
        print(f'promptdiff: {exc}', file=sys.stderr)
        return 2
    if args.json:
        print(json.dumps(result.as_dict(), indent=2))
    else:
        print(format_result(result))
    if args.fail_on_removed and result.removed_constraints:
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
