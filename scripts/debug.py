
# Copyright (C) 2026 Gorank Panwar
# SPDX-License-Identifier: GPL-3.0-or-later


def dump(element, depth=0):
    print(" " * depth, element.tag)
    print(" " * depth, "text:", repr(element.text))

    for child in element:
        dump(child, depth + 2)
        print(" " * (depth + 2), "tail:", repr(child.tail))