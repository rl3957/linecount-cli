'''Count code, comment and blank lines across source files.'''
from .counter import (
    Counts,
    UnsupportedExtension,
    count_file,
    count_paths,
    iter_source_files,
    normalize_extensions,
)

__all__ = [
    'Counts',
    'UnsupportedExtension',
    'count_file',
    'count_paths',
    'iter_source_files',
    'normalize_extensions',
]
__version__ = '0.1.0'
