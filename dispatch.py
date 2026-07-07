#!/usr/bin/env python3
import sys
import re
import subprocess
import os

def detect_format(text):
    """Return 'zoom' if the input matches Zoom timestamp pattern, else 'meetn'."""
    zoom_pat = re.compile(r'^\d{2}:\d{2}:\d{2}\t From .+? : ', re.MULTILINE)
    return 'zoom' if zoom_pat.search(text) else 'meetn'

def main():
    if len(sys.argv) > 1:
        text = sys.argv[1]
    else:
        text = sys.stdin.read()
    fmt = detect_format(text)

    base_dir = os.path.dirname(os.path.abspath(__file__))

    if fmt == 'zoom':
        parser = os.path.join(base_dir, 'zoom_to_html.py')
    else:
        parser = os.path.join(base_dir, 'meetn_to_html.py')

    result = subprocess.run(
        [sys.executable, parser],
        input=text,
        capture_output=True,
        text=True
    )
    print(result.stdout, end='')

if __name__ == '__main__':
    main()
