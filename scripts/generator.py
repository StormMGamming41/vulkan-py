
"""Generates src/vulkan_py from vulkan/vk.xml and vulkan/video.xml.

Run from the repository root with `python -m scripts.generator` (or `python scripts/generator.py`).
"""
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
if __package__ in (None, ""):          # run as a script: make the repository root importable
    sys.path.insert(0, str(ROOT))

from scripts.resolve import topological_sort_structs, build_extension_map
from scripts.parser import Registry_Parser

from codegen.emit_handles import emit_handles
from codegen.emit_basetypes import emit_basetypes
from codegen.emit_enums import emit_enums
from codegen.emit_bitmask import emit_bitmasks
from codegen.emit_structs_functionpointers import emit_structs_and_funcpointers
from codegen.emit_commands import emit_command_pointers

registry = Registry_Parser(str(ROOT / "vulkan" / "vk.xml")).parse()

# The video codec headers (StdVideo*) live in their own registry; vk.xml's video structs refer to them.
# Merge group by group: both registries fill groups of the same name (e.g. the extension constants).
registry_video = Registry_Parser(str(ROOT / "vulkan" / "video.xml")).parse()
for name, group in registry_video.enums_groups.items():
    if name in registry.enums_groups:
        registry.enums_groups[name].values.extend(group.values)
    else:
        registry.enums_groups[name] = group
registry.structs_unions.update(registry_video.structs_unions)


struct_order = topological_sort_structs(registry)
extension_map = build_extension_map(registry)
counter = Counter()

# print(registry.structs_unions["VkPipelineColorBlendStateCreateInfo"])

def emit_init() -> str:
    lines = ["from .handles import *",
             "from .basetypes import *",
             "from .bitmasks import *",
             "from .enums import *",
             "from .types import *",
             "from .commands import *",
             "from .loader import *",
             "from .wrapper import *"]

    return "\n".join(lines)

out_dir = ROOT / "src" / "vulkan_py"
out_dir.mkdir(exist_ok=True, parents=True)

(out_dir / "handles.py").write_text(emit_handles(registry))
(out_dir / "basetypes.py").write_text(emit_basetypes(registry))
(out_dir / "enums.py").write_text(emit_enums(registry))
(out_dir / "bitmasks.py").write_text(emit_bitmasks(registry))
(out_dir / "types.py").write_text(emit_structs_and_funcpointers(registry, struct_order))
(out_dir / "commands.py").write_text(emit_command_pointers(registry))
(out_dir / "__init__.py").write_text(emit_init())

