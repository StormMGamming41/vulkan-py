
# Copyright (C) 2026 Gorank Panwar
# SPDX-License-Identifier: GPL-3.0-or-later


from scripts.model import Registry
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
    return "\n".join(lines) + "\n"