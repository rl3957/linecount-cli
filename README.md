# linecount-cli

Counts code, comment and blank lines for selected file extensions. Built for quick repo audits where a full metrics service is overkill.

## What it does
- Walks files or directories and filters by extension.
- Classifies each line as code, comment or blank.
- Treats a line with code before an inline comment as code.
- Skips common vendor directories: .git, node_modules, __pycache__, .venv, dist, build.
- Prints a fixed-width table or JSON with --json.

## Usage
```
linecount src/ --ext py,sh
```

Sample output:
```
path              code  comment  blank  total
linecount.py        42        6      8     56
TOTAL               42        6      8     56
```

JSON output:
```
linecount src/ --ext py --json
```

## Edge cases
- Unknown extensions are rejected before scanning.
- Missing files are ignored; a run with no matches exits 1.
- UTF-8 read errors are replaced instead of aborting.
- Only line comments are detected; block comments are counted as code.
- Inline comments stay in the code count.

## Tests
```
python -m unittest discover -s tests
```
