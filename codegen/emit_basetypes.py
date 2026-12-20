
# Copyright (C) 2026 Gorank Panwar
# SPDX-License-Identifier: GPL-3.0-or-later


from scripts.model import Registry
from scripts.resolve import resolve_c_type

def emit_basetypes(registry: Registry) -> str:
    lines = ["from ctypes import *", ""]

    for basetype in registry.basetypes.values():
        base = resolve_c_type(basetype.type, registry)
        lines.append(f"{basetype.name} = {base}")

    return "\n".join(lines)
