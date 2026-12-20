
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

    return "\n".join(lines)from dataclasses import replace

from scripts.model import Registry
from scripts.resolve import resolve_c_type
from .emit_commands import build_command_meta
from .emit_batch_wrappers import find_struct_counted, emit_struct_counted

DISPATCH_CLASS = {"instance": "Instance", "device": "Device"}
OWNER_TYPES = ("VkInstance", "VkDevice")          # wrapper objects prepend these themselves
LOADER_CMDS = {"vkGetInstanceProcAddr", "vkGetDeviceProcAddr"}   # wrapped in loader.py
PAD = "    "


# ---------------------------------------------------------------- helpers

def hint(c_type, registry):
    """Type name for signatures: pointer level dropped, except void*/char*."""
    if c_type.name in ("void", "char"):
        t = replace(c_type, pointer_level=min(c_type.pointer_level, 1))
    else:
        t = replace(c_type, pointer_level=0)
    try:
        return resolve_c_type(t, registry) or "object"
    except ValueError:
        return "object"


def dispatch_for(cmd, registry):
    """'instance', 'device', or None (global / loader command)."""
    if not cmd.params or cmd.params[0].type.pointer_level:
        return None
    h = cmd.params[0].type.name
    for _ in range(8):                      # walk the parent chain
        if h in ("VkInstance", "VkPhysicalDevice"):
            return "instance"
        if h == "VkDevice":
            return "device"
        hd = registry.handles.get(h)
        if hd is None:
            return None
        if hd.alias:
            h = hd.alias
        elif hd.parent:
            h = hd.parent.split(",")[0]
        else:
            return None
    return None


# ---------------------------------------------------------------- enumerate (two-call idiom)

def find_enumerate(cmd):
    """(count_param, array_param) for the two-call idiom, else None."""
    by_name = {p.name: p for p in cmd.params}
    for p in cmd.params:
        c = by_name.get(p.len) if p.len else None
        if (c is not None
                and c.type.pointer_level == 1 and not c.type.const     # in/out count
                and p.type.pointer_level == 1 and not p.type.const     # output array
                and p.type.name not in ("void", "char")):
            return c, p
    return None


def emit_enumerate(cmd, count_p, arr_p, disp, disp_type, rest, info, registry, pad=PAD):
    assert all(p in cmd.params for p in rest), f"{cmd.name}: stale 'rest'"
    rt = cmd.return_type
    is_vkresult = rt is not None and rt.name == "VkResult" and not rt.pointer_level
    codes = info.get("success_codes", (0,))
    elem = hint(arr_p.type, registry)
    ctype = hint(count_p.type, registry)

    def call(arr):
        names = ["_count" if p is count_p else arr if p is arr_p else p.name for p in rest]
        return f"{disp}.{cmd.name}({', '.join(names)})"

    sig = [(disp, disp_type)] + [(p.name, hint(p.type, registry))
                                 for p in rest if p is not count_p and p is not arr_p]
    out = [f"def {cmd.name}("]
    out += [f"{pad}{n}: {t}," for n, t in sig]
    out.append(") -> list:")
    out.append(f"{pad}_count = {ctype}(0)")
    if is_vkresult:
        out += [
            f"{pad}while True:",
            f"{pad*2}check({call('None')}, {codes!r}, {cmd.name!r})",
            f"{pad*2}if _count.value == 0:",
            f"{pad*3}return []",
            f"{pad*2}_items = ({elem} * _count.value)()",
            f"{pad*2}if check({call('_items')}, {codes!r}, {cmd.name!r}) != 5:   # 5 = VK_INCOMPLETE: count changed, retry",
            f"{pad*3}return list(_items)[:_count.value]",
        ]
    else:
        out += [
            f"{pad}{call('None')}",
            f"{pad}if _count.value == 0:",
            f"{pad*2}return []",
            f"{pad}_items = ({elem} * _count.value)()",
            f"{pad}{call('_items')}",
            f"{pad}return list(_items)[:_count.value]",
        ]
    out.append("")
    return out


# ---------------------------------------------------------------- array inputs (python lists)

def find_array_groups(cmd):
    """{count_name: [array params]} for by-value counts that size arrays."""
    by_name = {p.name: p for p in cmd.params}
    groups = {}
    for p in cmd.params:
        c = by_name.get(p.len) if p.len else None
        if c is None or c.type.pointer_level != 0:
            continue
        if p.type.pointer_level != 1 or p.type.name in ("void", "char"):
            continue
        groups.setdefault(c.name, []).append(p)
    return groups


def emit_array_wrapper(cmd, groups, disp, disp_type, rest, info, registry, pad=PAD):
    assert all(p in cmd.params for p in rest), f"{cmd.name}: stale 'rest'"
    in_arrs = [p for ps in groups.values() for p in ps if p.type.const]
    out_arrs = [p for ps in groups.values() for p in ps if not p.type.const]
    in_names, out_names = {p.name for p in in_arrs}, {p.name for p in out_arrs}
    counts = set(groups)

    rt = cmd.return_type
    is_vkresult = rt is not None and rt.name == "VkResult" and not rt.pointer_level
    is_void = rt is None or (rt.name == "void" and not rt.pointer_level)
    codes = info.get("success_codes", (0,))

    sig = [(disp, disp_type)]
    for p in rest:
        if p.name in counts or p.name in out_names:
            continue                                   # derived from the lists
        h = hint(p.type, registry)
        sig.append((p.name, f"list[{h}]" if p.name in in_names else h))

    if out_arrs:
        ret_hint = "list" if len(out_arrs) == 1 else "tuple"
    elif is_vkresult:
        ret_hint = "int"
    elif is_void:
        ret_hint = None
    else:
        ret_hint = hint(rt, registry)

    out = [f"def {cmd.name}("]
    out += [f"{pad}{n}: {t}," for n, t in sig]
    out.append(f") -> {ret_hint}:" if ret_hint else "):")

    for cname, ps in groups.items():
        ins = [p for p in ps if p.type.const]
        names = ", ".join(p.name for p in ins)
        out.append(f"{pad}_lens = {{len(a) for a in ({names},) if a is not None}}")
        out.append(f"{pad}if len(_lens) > 1:")
        out.append(f"{pad*2}raise ValueError('{cmd.name}: {names} must have the same length')")
        out.append(f"{pad}{cname} = _lens.pop() if _lens else 0")
        for p in ps:
            elem = hint(p.type, registry)
            if p.type.const:
                out.append(f"{pad}_{p.name} = ({elem} * {cname})(*{p.name}) if {p.name} is not None else None")
            else:
                out.append(f"{pad}_{p.name} = ({elem} * {cname})()")

    args = [("_" + p.name) if (p.name in in_names or p.name in out_names) else p.name for p in rest]
    call = f"{disp}.{cmd.name}({', '.join(args)})"

    if out_arrs:
        rets = [f"list(_{p.name})" for p in out_arrs]
        ret = rets[0] if len(rets) == 1 else f"({', '.join(rets)})"
        if is_vkresult:
            out.append(f"{pad}check({call}, {codes!r}, {cmd.name!r})")
        else:
            out.append(f"{pad}{call}")
        out.append(f"{pad}return {ret}")
    elif is_vkresult:
        out.append(f"{pad}return check({call}, {codes!r}, {cmd.name!r})")
    elif is_void:
        out.append(f"{pad}{call}")
    else:
        out.append(f"{pad}return {call}")
    out.append("")
    return out


# ---------------------------------------------------------------- output values (filled structs / scalars)

def find_out_values(cmd, registry):
    counted = {p.len for p in cmd.params if p.len}
    outs = []
    for p in cmd.params:
        t = p.type
        if (t.pointer_level != 1 or t.const or p.len or p.name in counted
                or t.name in ("void", "char") or t.name in registry.handles):
            continue
        if hint(t, registry) == "object":      # unresolved type
            continue
        outs.append(p)
    return outs


def emit_out_values(cmd, outs, disp, disp_type, rest, info, registry, pad=PAD):
    assert all(p in cmd.params for p in rest), f"{cmd.name}: stale 'rest'"
    rt = cmd.return_type
    is_vkresult = rt is not None and rt.name == "VkResult" and not rt.pointer_level
    codes = info.get("success_codes", (0,))
    multi = is_vkresult and len(codes) > 1          # caller may need to know which success code
    names = {p.name for p in outs}

    sig = [(disp, disp_type)] + [(p.name, hint(p.type, registry)) for p in rest if p.name not in names]
    out = [f"def {cmd.name}("]
    out += [f"{pad}{n}: {t}," for n, t in sig]
    out.append(") -> object:")

    for p in outs:
        out.append(f"{pad}_{p.name} = {hint(p.type, registry)}()")

    args = [("_" + p.name) if p.name in names else p.name for p in rest]
    call = f"{disp}.{cmd.name}({', '.join(args)})"

    vals = [f"_{p.name}.value" if hint(p.type, registry).startswith("c_") else f"_{p.name}" for p in outs]
    ret = vals[0] if len(vals) == 1 else f"({', '.join(vals)})"

    if is_vkresult:
        out.append(f"{pad}_res = check({call}, {codes!r}, {cmd.name!r})")
        if multi:
            ret = f"({ret}, _res)"
    else:
        out.append(f"{pad}{call}")
    out.append(f"{pad}return {ret}")
    out.append("")
    return out


# ---------------------------------------------------------------- main emitter

def emit_commands_wrapper(registry: Registry) -> str:
    from collections import Counter

    meta = build_command_meta(registry)
    stats = Counter()
    leftovers = []

    lines = [
        "from ctypes import *",
        "from .types import *",
        "from .handles import *",
        "from .basetypes import *",
        "from .wrapper import Instance, Device",
        "",
        "def check(result, success_codes, cmd_name):",
        "    if result not in success_codes:",
        "        raise RuntimeError(f'Command {cmd_name} failed with result: {result}')",
        "    return result",
        "",
    ]
    wrapped = set()

    for cmd in registry.commands.values():
        if cmd.alias or cmd.name in LOADER_CMDS:
            continue
        kind = dispatch_for(cmd, registry)
        if kind is None:
            continue                         # global commands

        info = meta.get(cmd.name, {})
        out = info.get("output_handle_index")
        out_param = cmd.params[out] if out is not None else None

        # dispatcher + what the raw call receives (must be set before any hook)
        if cmd.params[0].type.name in OWNER_TYPES:
            disp, rest = cmd.params[0].name, cmd.params[1:]
        else:
            disp, rest = kind, cmd.params
            if any(p.name == disp for p in rest):
                raise ValueError(f"{cmd.name}: param name clashes with '{disp}'")
        disp_type = DISPATCH_CLASS[kind]

        # ---- hooks, in priority order: enumerate -> array inputs -> output values
        if out_param is None:
            sc = find_struct_counted(cmd)                # vkAllocateCommandBuffers / vkAllocateDescriptorSets
            if sc:
                lines += emit_struct_counted(cmd, sc, disp, disp_type, rest, info, registry)
                wrapped.add(cmd.name)
                stats["struct_counted"] += 1
                continue

            enum = find_enumerate(cmd)
            if enum and "object" not in (hint(enum[0].type, registry), hint(enum[1].type, registry)):
                lines += emit_enumerate(cmd, *enum, disp, disp_type, rest, info, registry)
                wrapped.add(cmd.name)
                stats["enumerate"] += 1
                continue

            groups = {c: ps for c, ps in find_array_groups(cmd).items()
                      if any(p.type.const for p in ps)}           # need at least one input list
            if groups and all(hint(p.type, registry) != "object"
                              for ps in groups.values() for p in ps):
                lines += emit_array_wrapper(cmd, groups, disp, disp_type, rest, info, registry)
                wrapped.add(cmd.name)
                stats["array"] += 1
                continue

            outs = find_out_values(cmd, registry)
            if outs:
                lines += emit_out_values(cmd, outs, disp, disp_type, rest, info, registry)
                wrapped.add(cmd.name)
                stats["out_value"] += 1
                continue

        # ---- generic path: creators, destroyers, vkCmd*, plain passthrough
        call = rest                          # includes the output param, if any
        sig = [(disp, disp_type)] + [(p.name, hint(p.type, registry)) for p in rest if p is not out_param]

        rt = cmd.return_type
        is_vkresult = rt is not None and rt.name == "VkResult" and not rt.pointer_level
        is_void = rt is None or (rt.name == "void" and not rt.pointer_level)

        if out_param:
            ret_hint = info["output_handle_type"]
        elif is_vkresult:
            ret_hint = "int"
        elif is_void:
            ret_hint = None
        else:
            ret_hint = hint(rt, registry)

        lines.append(f"def {cmd.name}(")
        lines += [f"{PAD}{n}: {t}," for n, t in sig]
        lines.append(f") -> {ret_hint}:" if ret_hint else "):")

        if out_param:
            lines.append(f"{PAD}{out_param.name} = {info['output_handle_type']}()")

        if is_vkresult:
            codes = info.get("success_codes", (0,))
            lines.append(f"{PAD}{'' if out_param else 'return '}check(")
            lines.append(f"{PAD*2}{disp}.{cmd.name}(")
            lines += [f"{PAD*3}{p.name}," for p in call]
            lines.append(f"{PAD*2}), {codes!r}, {cmd.name!r}")
            lines.append(f"{PAD})")
        else:
            prefix = "return " if (not is_void and not out_param) else ""
            lines.append(f"{PAD}{prefix}{disp}.{cmd.name}(")
            lines += [f"{PAD*2}{p.name}," for p in call]
            lines.append(f"{PAD})")

        if out_param:
            lines.append(f"{PAD}return {out_param.name}")
        lines.append("")
        wrapped.add(cmd.name)

        if out_param:
            stats["creator"] += 1
        elif cmd.name.startswith(("vkDestroy", "vkFree")):
            stats["destroy"] += 1
        elif cmd.name.startswith("vkCmd"):
            stats["cmd"] += 1
        else:
            stats["passthrough"] += 1
            leftovers.append(cmd.name)

    for cmd in registry.commands.values():   # aliases point at their wrapper
        if cmd.alias in wrapped:
            lines.append(f"{cmd.name} = {cmd.alias}")
            stats["alias"] += 1

    print(dict(stats))

    return "\n".join(lines) + "\n"from enum import IntEnum
from scripts.model import Registry
from scripts.resolve import resolve_group_values

def emit_constants_body(registry: Registry) -> str:
    group = registry.enums_groups.get("API Constants")
    if group is None:
        return ""

    lines = [""]

    for ev in group.values:
        raw = ev.value
        if raw is None:
            continue  # alias entries - handle separately if needed later

        if raw.endswith(("F", "f")):
            value = float(raw[:-1])
        elif raw.startswith("(~") and raw.endswith(")"):
            inner = raw[2:-1]  # strip "(~" and ")"
            bits = 64 if "ULL" in inner else 32
            value = (1 << bits) - 1
        else:
            value = int(raw, 0)

        lines.append(f"{ev.name} = {value}")

    return "\n".join(lines)

def emit_enums(registry: Registry) -> str:
    lines = ["from enum import IntEnum"]

    lines.append(emit_constants_body(registry))
    lines.append("")

    for group in registry.enums_groups.values():
        if group.type == "constants" or group.name == "API Constants":
            continue

        values = resolve_group_values(group)

        lines.append(f"class {group.name}(IntEnum):")
        seen = set()
        emitted = False
        for ev in group.values:
            if ev.name not in values:
                continue
            if ev.name in seen:
                continue
            seen.add(ev.name)
            lines.append(f"    {ev.name} = {values[ev.name]}")
            emitted = True
        if not emitted:
            lines.append("    pass")
        lines.append("")

    return "\n".join(lines)

from scripts.model import Registry

def emit_handles(registry: Registry) -> str:
    lines = ["from ctypes import *", ""]
    for handle in registry.handles.values():
        if handle.alias:
            lines.append(f"{handle.name} = {handle.alias}")
            continue
        base = "c_void_p" if handle.dispatchable else "c_uint64"
        lines.append(f"class {handle.name}({base}):")
        lines.append("    pass")
        lines.append("")
    return "\n".join(lines)from scripts.model import Registry
from .emit_commands import build_command_meta

OWNERS = ("VkInstance", "VkDevice")      # hand-written roots (wrapper.Instance / wrapper.Device)
OPTIONAL_INFO = {"VkSemaphoreCreateInfo", "VkFenceCreateInfo", "VkEventCreateInfo"}
PREFERRED = {"VkQueue": "vkGetDeviceQueue"}      # when several commands could produce the handle

# handles allocated in batches from a pool: (allocate command, count field, freed one by one?)
BATCH = {
    "VkCommandBuffer": ("vkAllocateCommandBuffers", "commandBufferCount", True),
    "VkDescriptorSet": ("vkAllocateDescriptorSets", "descriptorSetCount", False),   # freed with the pool
}


def pick(cands, handle, prefixes):
    for c in cands:
        if c.name == PREFERRED.get(handle):
            return c
    exact = [c for c in cands if c.name in {p + handle[2:] for p in prefixes}]
    if exact:
        return exact[0]
    return cands[0] if len(cands) == 1 else None


def find_destroyer(handle, registry):
    cands = []
    for c in registry.commands.values():
        if c.alias or len(c.params) not in (2, 3):
            continue
        if not c.name.startswith(("vkDestroy", "vkFree", "vkRelease")):
            continue
        owner, h = c.params[0], c.params[1]
        if owner.type.name not in OWNERS or owner.type.pointer_level:
            continue
        if h.type.name != handle or h.type.pointer_level:
            continue
        if len(c.params) == 3 and c.params[2].name != "pAllocator":
            continue
        if len(c.params) == 2 and not c.name.startswith("vkRelease"):
            continue
        cands.append(c)
    return pick(cands, handle, ("vkDestroy", "vkFree", "vkRelease"))


def find_creator(handle, registry, meta, prefixes):
    cands = [c for c in registry.commands.values()
             if not c.alias and c.params
             and c.name.startswith(prefixes)
             and meta.get(c.name, {}).get("output_handle_type") == handle
             and c.params[0].type.name in OWNERS and not c.params[0].type.pointer_level]
    return pick(cands, handle, prefixes)


ADOPT = [
    "    @classmethod",
    "    def adopt(cls, parent, value, allocator=None):",
    "        self = cls.__new__(cls)",
    "        {h}.__init__(self, int(getattr(value, 'value', value)))",
    "        self._init_node(parent)",
    "        self._alloc = allocator",
    "        return self",
    "",
]


def adopt_lines(handle):
    return [l.format(h=handle) for l in ADOPT]


def emit_batch(handle):
    name = handle[2:]
    cmd, count, free_each = BATCH[handle]
    lines = [
        f"class {name}(Node, {handle}):",
        "    def __init__(self, *a, **k):",
        f"        raise TypeError('use {name}.allocate(pool, allocate_info)')",
        "",
        "    @classmethod",
        "    def allocate(cls, pool, allocate_info):",
        "        # pool must be the pool object (the parent), not a raw handle",
        f"        raw = _cw.{cmd}(pool._parent, allocate_info)",
        "        return [cls.adopt(pool, h.value) for h in raw]",
        "",
    ]
    lines += adopt_lines(handle)
    lines.append("    def _destroy_self(self):")
    if free_each:
        lines.append(f"        self._parent._parent.vkFreeCommandBuffers(self._parent, 1, ({handle} * 1)(self))")
    else:
        lines.append("        pass    # freed together with its pool")
    lines += ["", ""]
    return lines


def emit_class(handle, creator, destroyer, meta):
    name = handle[2:]
    lines = [f"class {name}(Node, {handle}):"]

    if creator:
        out = meta[creator.name]["output_handle_index"]
        owner = creator.params[0].name
        params = [p for i, p in enumerate(creator.params) if i not in (0, out)]
        args = [owner] + [p.name + ("=None" if p.name == "pAllocator" or p.type.name in OPTIONAL_INFO else "")
                          for p in params]
        lines.append(f"    def __init__(self, {', '.join(args)}):")
        for p in params:
            if p.type.name in OPTIONAL_INFO:
                lines.append(f"        if {p.name} is None:")
                lines.append(f"            {p.name} = {p.type.name}()")
        call = ", ".join([owner] + [p.name for p in params])
        has_alloc = any(p.name == "pAllocator" for p in params)
        lines.append(f"        raw = _cw.{creator.name}({call})")
        lines.append(f"        {handle}.__init__(self, raw.value)")
        lines.append(f"        self._init_node({owner})")
        lines.append(f"        self._alloc = {'pAllocator' if has_alloc else 'None'}")
    else:
        lines.append("    def __init__(self, *a, **k):")
        lines.append(f"        raise TypeError('{name} has no single create command: use {name}.adopt(parent, handle)')")
    lines.append("")

    if handle == "VkPhysicalDevice":
        lines += [
            "    @classmethod",
            "    def enumerate(cls, instance):",
            "        return [cls.adopt(instance, h.value) for h in _cw.vkEnumeratePhysicalDevices(instance)]",
            "",
        ]

    lines += adopt_lines(handle)
    lines.append("    def _destroy_self(self):")
    if destroyer is None:
        lines.append("        pass    # not owned: queues, physical devices, displays, ...")
    elif len(destroyer.params) == 3:
        lines.append(f"        _cw.{destroyer.name}(self._parent, self, self._alloc)")
    else:
        lines.append(f"        _cw.{destroyer.name}(self._parent, self)")
    lines += ["", ""]
    return lines


def emit_objects(registry: Registry) -> str:
    meta = build_command_meta(registry)
    lines = [
        "from .handles import *",
        "from .types import *",
        "from .node import Node",
        "from .wrapper import Instance, Device      # hand-written roots, re-exported",
        "from . import commands_wrp as _cw",
        "",
        "",
    ]
    names = ["Instance", "Device"]

    for handle in sorted(registry.handles):
        if registry.handles[handle].alias or handle in OWNERS:
            continue

        if handle in BATCH:
            lines += emit_batch(handle)
        else:
            destroyer = find_destroyer(handle, registry)
            prefixes = ("vkCreate", "vkAllocate", "vkAcquire") if destroyer else ("vkGet", "vkCreate", "vkAcquire")
            creator = find_creator(handle, registry, meta, prefixes)
            if creator and destroyer and creator.params[0].type.name != destroyer.params[0].type.name:
                creator = None
            lines += emit_class(handle, creator, destroyer, meta)
        names.append(handle[2:])

    for handle in sorted(registry.handles):
        alias = registry.handles[handle].alias
        if alias and alias[2:] in names:
            lines.append(f"{handle[2:]} = {alias[2:]}")
            names.append(handle[2:])

    lines.append(f"__all__ = {names!r}")
    return "\n".join(lines) + "\n"from scripts.model import Registry, Member
from scripts.resolve import resolve_c_type

def emit_member_field(member: Member, registry: Registry) -> str:
    base = resolve_c_type(member.type, registry)
    if member.array_len:
        for dim in reversed(member.array_len):
            base = f"({base} * {dim})"
    return f'    ("{member.name}", {base}),'

def emit_structs_and_funcpointers(registry: Registry, order: list[str]) -> str:
    lines = ["from ctypes import *", "from .enums import *", "from .handles import *", ""]

    # Phase 1: struct/union stubs
    for name in order:
        struct = registry.structs_unions[name]
        base = "Union" if struct.is_union else "Structure"
        lines.append(f"class {name}({base}):")

        defaults = [m for m in struct.members if m.default_value is not None]

        if not defaults:
            lines.append("    pass")
        else:
            lines.append("    def __init__(self, *args, **kwargs):")
            lines.append("        super().__init__(*args, **kwargs)")
            for member in defaults:
                default = member.default_value.split(",")[0]
                qualified = f"{member.type.name}.{default}"
                lines.append(f"        if '{member.name}' not in kwargs:")
                lines.append(f"            self.{member.name} = {qualified}")
    lines.append("")

    # Phase 2: funcpointers (can reference struct stubs now)
    for fp in registry.function_pointers.values():
        restype = resolve_c_type(fp.return_type, registry)
        restype_str = restype if restype is not None else "None"
        argtypes = [resolve_c_type(p.type, registry) for p in fp.params]
        args_str = ", ".join([restype_str] + argtypes)
        lines.append(f"{fp.name} = CFUNCTYPE({args_str})")
    lines.append("")

    # Phase 3: struct/union fields (can reference PFN_* names now)
    skipped = []
    for name in order:
        struct = registry.structs_unions[name]
        try:
            fields = [emit_member_field(m, registry) for m in struct.members]
        except ValueError:
            skipped.append(name)
            continue
        lines.append(f"{name}._fields_ = [")
        lines.extend(fields)
        lines.append("]")
        lines.append("")

    if skipped:
        print(f"Skipped {len(skipped)} structs: {skipped}")

    return "\n".join(lines)