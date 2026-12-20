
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
from scripts.model import Registry
from scripts.resolve import resolve_c_type, resolve_group_values

def build_command_meta(registry: Registry) -> dict:
    meta = {}
    vkresult = resolve_group_values(registry.enums_groups["VkResult"])

    for cmd in registry.commands.values():
        if cmd.alias:
            continue  # handled in a second pass below

        info = {
            "returns_vkresult": cmd.return_type is not None and cmd.return_type.name == "VkResult",
        }

        params = cmd.params

        # Pattern 1: single output handle - non-const pointer to a Handle, no len (not an array)
        for i, p in enumerate(params):
            if (p.type.pointer_level == 1 and not p.type.const
                    and p.type.name in registry.handles and p.len is None):
                info["output_handle_index"] = i
                info["output_handle_type"] = p.type.name
                break

        # Pattern 2: count+array idiom - a param whose `len` names a sibling param
        for i, p in enumerate(params):
            if p.len and p.len != "null-terminated":
                for j, p2 in enumerate(params):
                    if p2.name == p.len:
                        info["count_index"] = j
                        info["array_index"] = i
                        info["array_element_type"] = p.type.name
                        break
                break

        if info["returns_vkresult"]:
            info["success_codes"] = tuple(vkresult[c] for c in cmd.success_codes)

        if len(info) > 1 or info["returns_vkresult"]:
            meta[cmd.name] = info

    # aliases share their target's metadata
    for cmd in registry.commands.values():
        if cmd.alias and cmd.alias in meta:
            meta[cmd.name] = meta[cmd.alias]

    return meta

def emit_command_meta(registry: Registry) -> str:
    meta = build_command_meta(registry)
    return f"COMMAND_META = {meta!r}\n"

def emit_command_pointers(registry: Registry) -> str:
    lines = ["from ctypes import *", "from .types import *", "from .handles import *", "from .basetypes import *", ""]
    skipped = []

    skipped_names = set()

    for cmd in registry.commands.values():
        if cmd.alias:
            if cmd.alias in skipped_names:
                skipped.append(cmd.name)
                skipped_names.add(cmd.name)
                continue
            lines.append(f"PFN_{cmd.name} = PFN_{cmd.alias}")
            continue

        try:
            restype = resolve_c_type(cmd.return_type, registry)
            argtypes = [resolve_c_type(p.type, registry) for p in cmd.params]
        except ValueError:
            skipped.append(cmd.name)
            skipped_names.add(cmd.name)
            continue

        restype_str = restype if restype is not None else "None"
        args_str = ", ".join([restype_str] + argtypes)
        lines.append(f"PFN_{cmd.name} = CFUNCTYPE({args_str})")

    lines.append("")
    lines.append(emit_command_meta(registry))

    if skipped:
        print(f"Skipped {len(skipped)} commands (unresolvable types): {skipped}")

    return "\n".join(lines)