
from pathlib import Path

MD_HEADER = """
<!--
Copyright (C) 2026 Gorank Panwar
SPDX-License-Identifier: GPL-3.0-or-later
-->

"""

PY_HEADER = """
# Copyright (C) 2026 Gorank Panwar
# SPDX-License-Identifier: GPL-3.0-or-later

"""

PKG_HEADER = """
# Copyright (C) 2026 Gorank Panwar
# SPDX-License-Identifier: GPL-3.0-or-later

"""

EXCLUDE = [
    Path(__file__).resolve()
]

DIRS = [
    "codegen",
    "parsers",
    "scripts",
    "src/vulkan_py",
    "docs"
]

def add_header(): 

    cwd = Path.cwd()

    for dir in DIRS:

        path = cwd.joinpath(dir)

        for file in path.glob("*.py"):

            if file in EXCLUDE:
                print(f"Skipped self {file.name}")
                continue

            if path == Path("src/vulkan_py"):
                write_h(file, PKG_HEADER)      # Just simply for consistency
            else:
                write_h(file, PY_HEADER)

        for file in path.glob("*.md"):

            write_h(file, MD_HEADER)

def write_h(file, header):

    c = file.read_text("utf-8")

    if c.startswith(header):
        print(f"Header already exists in {file.name}")
        return

    f_c = header + c

    file.write_text(f_c, "utf-8")

    print(f"Header written to {file.name}")
