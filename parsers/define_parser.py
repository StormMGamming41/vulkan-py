import re

from scripts.model import (
    Registry,
    Enums_Group,
    Enum_Value,
    C_Type,
)
from parsers.base import Base_Parser


_VERSION_RE = re.compile(
    r"\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\)"
)


class Define_Parser(Base_Parser):

    category = "define"

    def parse(self, element, registry: Registry):

        name_el = element.find("name")
        type_el = element.find("type")

        if name_el is None:
            return

        # Handle:
        #
        # #define VK_STD_VULKAN_VIDEO_CODEC_H264_DECODE_API_VERSION_1_0_0
        # VK_MAKE_VIDEO_STD_VERSION(1, 0, 0)
        #
        if (
            type_el is not None
            and type_el.text == "VK_MAKE_VIDEO_STD_VERSION"
        ):
            m = _VERSION_RE.match(type_el.tail or "")
            if not m:
                return

            major = int(m.group(1))
            minor = int(m.group(2))
            patch = int(m.group(3))

            version = (
                (major << 22)
                | (minor << 12)
                | patch
            )

            group = registry.enums_groups.setdefault(
                "Extension Constants",
                Enums_Group(
                    name="Extension Constants",
                    type=None,
                    comment="Extension constants: spec versions, extension names",
                ),
            )

            group.values.append(
                Enum_Value(
                    name=name_el.text,
                    value=str(version),
                    bitpos=None,
                    type=C_Type(name="uint32_t"),
                    alias=None,
                    comment=None,
                )
            )