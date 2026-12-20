from pathlib import Path

HEADER = """
<!--
Copyright (C) 2026 StormMGamming41
SPDX-License-Identifier: GPL-3.0-or-later
-->

"""

EXCLUDE = [
    "write_header.py",
    "types.py"
]

def add_header():

    files = [file.name for file in Path.cwd().glob("*.md")]

    for file in files:

        if file in EXCLUDE:
            continue

        write_h(file)

        print(f"Wrote header to {file}")

def write_h(file):

    c = Path(file).read_text("utf-8")

    f_c = HEADER + c

    Path(file).write_text(f_c, "utf-8")

add_header()