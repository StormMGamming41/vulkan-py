
# Copyright (C) 2026 Gorank Panwar
# SPDX-License-Identifier: GPL-3.0-or-later


from scripts.resolve import topological_sort_structs, build_extension_map
from scripts.parser import Registry_Parser
from scripts.write_header import add_header

from collections import Counter
from pathlib import Path
import xml.etree.ElementTree as ET

from codegen.emit_handles import emit_handles
from codegen.emit_basetypes import emit_basetypes
from codegen.emit_enums import emit_enums
from codegen.emit_bitmask import emit_bitmasks
from codegen.emit_structs_functionpointers import emit_structs_and_funcpointers
from codegen.emit_commands import emit_command_pointers
from codegen.emit_commands_wrapper import emit_commands_wrapper
from codegen.emit_object_wrapper import emit_objects
from codegen.emit_structs_wrp import emit_structs_wrp


registry = Registry_Parser("vulkan/vk.xml").parse()
from scripts.resolve import topological_sort_structs, build_extension_map

registry = Registry_Parser("vulkan/vk.xml").parse()
struct_order = topological_sort_structs(registry)
extension_map = build_extension_map(registry)
counter = Counter()

# print(registry.structs_unions["VkPipelineColorBlendStateCreateInfo"])

def emit_init() -> str:
    lines = [
        "from .handles import *",
        "from .basetypes import *",
        "from .bitmasks import *",
        "from .enums import *",
        # "from .types import *",
        "from .commands import *",
        "from .loader import *",
        "from .wrapper import *",
        "from .commands_wrp import *",
        "from .objects import *",
        "from .structs_wrp import *",   # must stay last: commands_wrp / objects re-export the raw struct names
    ]

    return "\n".join(lines)

out_dir = Path("src/vulkan_py")
out_dir.mkdir(exist_ok=True)
struct_report = {}

(out_dir / "handles.py").write_text(emit_handles(registry))
(out_dir / "basetypes.py").write_text(emit_basetypes(registry))
(out_dir / "enums.py").write_text(emit_enums(registry))
(out_dir / "bitmasks.py").write_text(emit_bitmasks(registry))
(out_dir / "types.py").write_text(emit_structs_and_funcpointers(registry, struct_order))
(out_dir / "commands.py").write_text(emit_command_pointers(registry))
(out_dir / "commands_wrp.py").write_text(emit_commands_wrapper(registry))
(out_dir / "objects.py").write_text(emit_objects(registry))
(out_dir / "structs_wrp.py").write_text(emit_structs_wrp(registry, struct_report))
(out_dir / "__init__.py").write_text(emit_init())

print(f"structs_wrp: {struct_report['wrapped']}/{struct_report['total']} structs wrapped, members by kind: {struct_report['kinds']}, "
      f"{len(struct_report['left_raw'])} pointer members left raw")

add_header()
