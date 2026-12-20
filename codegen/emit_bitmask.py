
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
"""Batch allocators whose output-array length lives inside an input struct.

    vkAllocateCommandBuffers(device, pAllocateInfo, pCommandBuffers)   # len = pAllocateInfo->commandBufferCount
    vkAllocateDescriptorSets(device, pAllocateInfo, pDescriptorSets)   # len = pAllocateInfo->descriptorSetCount

The generic path emitted these as bare passthroughs: the caller had to size and
allocate the output array themselves. The wrapper below reads the count from the
struct, builds the array, calls the command and returns the handles as a list.
"""

import re

_LEN_IN_STRUCT = re.compile(r"^(\w+)->(\w+)$")


def find_struct_counted(cmd):
    """(out_param, struct_param, count_field) if exactly one non-const output array is sized by
    a field of a const struct-pointer parameter, else None."""
    by_name = {p.name: p for p in cmd.params}
    found = []
    for p in cmd.params:
        m = _LEN_IN_STRUCT.match(p.len) if p.len else None
        if not m or p.type.const or p.type.pointer_level != 1 or p.type.name in ("void", "char"):
            continue
        s = by_name.get(m.group(1))
        if s is None or not s.type.const or s.type.pointer_level != 1:
            continue
        found.append((p, s, m.group(2)))
    return found[0] if len(found) == 1 else None


def emit_struct_counted(cmd, found, disp, disp_type, rest, info, registry, pad="    "):
    from .emit_commands_wrapper import hint          # lazy: emit_commands_wrapper imports this module

    assert all(p in cmd.params for p in rest), f"{cmd.name}: stale 'rest'"
    out_p, struct_p, field = found
    rt = cmd.return_type
    is_vkresult = rt is not None and rt.name == "VkResult" and not rt.pointer_level
    codes = info.get("success_codes", (0,))
    elem = hint(out_p.type, registry)

    sig = [(disp, disp_type)] + [(p.name, hint(p.type, registry)) for p in rest if p is not out_p]
    args = [("_" + p.name) if p is out_p else p.name for p in rest]
    call = f"{disp}.{cmd.name}({', '.join(args)})"

    out = [f"def {cmd.name}("]
    out += [f"{pad}{n}: {t}," for n, t in sig]
    out.append(") -> list:")
    # accept the struct itself or a ctypes pointer to it
    out.append(f"{pad}_count = getattr({struct_p.name}, 'contents', {struct_p.name}).{field}")
    out.append(f"{pad}_{out_p.name} = ({elem} * _count)()")
    out.append(f"{pad}check({call}, {codes!r}, {cmd.name!r})" if is_vkresult else f"{pad}{call}")
    out.append(f"{pad}return list(_{out_p.name})")
    out.append("")
    return outfrom scripts.model import Registry
from scripts.resolve import resolve_c_type

def emit_bitmasks(registry: Registry) -> str:
    lines = ["from ctypes import *", ""]

    for bitmask in registry.bitmasks.values():
        base = resolve_c_type(bitmask.type, registry)
        if bitmask.bits:
            lines.append(f"{bitmask.name} = {base}  # bits: {bitmask.bits}")
        else:
            lines.append(f"{bitmask.name} = {base}")

    return "\n".join(lines)