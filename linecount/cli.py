'''Command line interface for line counting.'''
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .counter import Counts, UnsupportedExtension, count_paths, normalize_extensions


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog='linecount',
        description='Count code, comment and blank lines in source files.',
    )
    parser.add_argument('paths', nargs='+', help='files or directories to scan')
    parser.add_argument(
        '--ext',
        action='append',
        default=None,
        help='comma separated extensions, for example py,sh',
    )
    parser.add_argument('--json', action='store_true', help='emit JSON instead of a table')
    return parser


def _format_table(rows: list[tuple[Path, Counts]]) -> str:
    headers = ('path', 'code', 'comment', 'blank', 'total')
    body = [
        (str(path), str(counts.code), str(counts.comment), str(counts.blank), str(counts.total))
        for path, counts in rows
    ]
    widths = [
        max(len(headers[index]), *(len(row[index]) for row in body))
        for index in range(len(headers))
    ]

    def render(cells: tuple[str, ...]) -> str:
        return '  '.join(cell.ljust(widths[index]) for index, cell in enumerate(cells)).rstrip()

    lines = [render(headers), render(tuple('-' * width for width in widths))]
    lines.extend(render(row) for row in body)
    total = Counts()
    for _, counts in rows:
        total = total + counts
    lines.append(render(('-' * 4, '-' * 4, '-' * 4, '-' * 4, '-' * 4)))
    lines.append(
        render(
            (
                'TOTAL',
                str(total.code),
                str(total.comment),
                str(total.blank),
                str(total.total),
            )
        )
    )
    return '\n'.join(lines)


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    raw_extensions = args.ext or ['py']
    try:
        extensions = normalize_extensions(raw_extensions)
        counts = count_paths(args.paths, extensions)
    except UnsupportedExtension as exc:
        parser.error(str(exc))
        return 2

    rows = sorted(counts.items(), key=lambda item: str(item[0]))
    if not rows:
        print('no matching files', file=sys.stderr)
        return 1

    if args.json:
        total = Counts()
        for _, item in rows:
            total = total + item
        payload = {
            'extensions': list(extensions),
            'files': [{'path': str(path), **item.as_dict()} for path, item in rows],
            'total': total.as_dict(),
        }
        print(json.dumps(payload, indent=2))
    else:
        print(_format_table(rows))
    return 0
