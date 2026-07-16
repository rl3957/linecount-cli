'''Line counting primitives for supported source files.'''
from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Iterator, Sequence

COMMENT_PREFIXES = {
    '.py': ('#',),
    '.pyw': ('#',),
    '.sh': ('#',),
    '.bash': ('#',),
    '.zsh': ('#',),
    '.js': ('//',),
    '.mjs': ('//',),
    '.cjs': ('//',),
    '.ts': ('//',),
    '.go': ('//',),
    '.rs': ('//',),
    '.java': ('//',),
    '.c': ('//',),
    '.h': ('//',),
    '.cpp': ('//',),
    '.hpp': ('//',),
}

SKIP_DIRS = {
    '.git',
    '.hg',
    '.svn',
    '__pycache__',
    'node_modules',
    '.venv',
    'venv',
    'dist',
    'build',
}


@dataclass(frozen=True)
class Counts:
    '''Aggregate line counts for one file or a whole scan.'''

    code: int = 0
    comment: int = 0
    blank: int = 0

    @property
    def total(self) -> int:
        return self.code + self.comment + self.blank

    def __add__(self, other: 'Counts') -> 'Counts':
        return Counts(
            code=self.code + other.code,
            comment=self.comment + other.comment,
            blank=self.blank + other.blank,
        )

    def as_dict(self) -> dict[str, int]:
        return {
            'code': self.code,
            'comment': self.comment,
            'blank': self.blank,
            'total': self.total,
        }


class UnsupportedExtension(ValueError):
    '''Raised when an extension has no comment prefix mapping.'''


def normalize_extensions(values: Iterable[str]) -> tuple[str, ...]:
    '''Normalize comma separated extension names and reject unknown ones.'''
    selected: list[str] = []
    for raw in values:
        for part in raw.split(','):
            ext = part.strip().lower()
            if not ext:
                continue
            if not ext.startswith('.'):
                ext = f'.{ext}'
            if ext not in COMMENT_PREFIXES:
                raise UnsupportedExtension(f'unsupported extension: {ext}')
            if ext not in selected:
                selected.append(ext)
    if not selected:
        raise UnsupportedExtension('no extensions selected')
    return tuple(selected)


def classify_line(line: str, prefixes: Sequence[str]) -> str:
    '''Return blank, comment or code for one source line.'''
    stripped = line.strip()
    if not stripped:
        return 'blank'
    if any(stripped.startswith(prefix) for prefix in prefixes):
        return 'comment'
    return 'code'


def count_file(path: Path) -> Counts:
    '''Count lines in one supported file.'''
    prefixes = COMMENT_PREFIXES.get(path.suffix.lower())
    if prefixes is None:
        raise UnsupportedExtension(f'unsupported extension: {path.suffix}')
    code = comment = blank = 0
    with path.open('r', encoding='utf-8', errors='replace') as handle:
        for line in handle:
            kind = classify_line(line, prefixes)
            if kind == 'blank':
                blank += 1
            elif kind == 'comment':
                comment += 1
            else:
                code += 1
    return Counts(code=code, comment=comment, blank=blank)


def iter_source_files(paths: Iterable[str], extensions: Sequence[str]) -> Iterator[Path]:
    '''Yield matching files from files and directories.'''
    wanted = {ext.lower() for ext in extensions}
    for raw in paths:
        path = Path(raw)
        if not path.exists():
            continue
        if path.is_file():
            if path.suffix.lower() in wanted:
                yield path
            continue
        for child in sorted(path.rglob('*')):
            if not child.is_file():
                continue
            if any(part in SKIP_DIRS for part in child.parts):
                continue
            if child.suffix.lower() in wanted:
                yield child


def count_paths(paths: Iterable[str], extensions: Sequence[str]) -> dict[Path, Counts]:
    '''Count every matching file and return results keyed by path.'''
    results: dict[Path, Counts] = {}
    for path in iter_source_files(paths, extensions):
        results[path] = count_file(path)
    return results
