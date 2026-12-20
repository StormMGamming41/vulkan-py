
# Copyright (C) 2026 Gorank Panwar
# SPDX-License-Identifier: GPL-3.0-or-later


from abc import ABC, abstractmethod

class Base_Parser(ABC):

    selection = "types"
    category = None

    @abstractmethod
    def parse(self, element, registry):
        raise NotImplementedError
from scripts.model import Base_Type, Registry
from parsers.c_type_parser import C_Type_Parser
from .base import Base_Parser

class Base_Type_Parser(Base_Parser):

    category: str = "basetype"

    def parse(self, element, registry: Registry):

        type_elem = element.find("type")

        if type_elem is None:
            return

        c_type = C_Type_Parser.from_xml(type_elem)
        
        if c_type is None:
            return
        
        basetype = Base_Type(
            name=element.findtext("name"),
            type=c_type
        )

        registry.basetypes[basetype.name] = basetype
from scripts.model import Registry, Bitmask
from parsers.c_type_parser import C_Type_Parser
from .base import Base_Parser

class Bitmask_Parser(Base_Parser):

    category: str = "bitmask"

    def parse(self, element, registry: Registry):

        #skip aliases for now
        if element.get("alias"):
            return
        
        type_element = element.find("type")

        if type_element is None:
            return
        
        c_type = C_Type_Parser.from_xml(element.find("type"))

        if c_type is None:
            return
        
        bitmask = Bitmask(
            name=element.findtext("name"),
            type=c_type,
            bits=element.get("bitvalues") or element.get("requires")
        )

        registry.bitmasks[bitmask.name] = bitmask
from scripts.model import Registry, Command
from .common import parse_member
from .base import Base_Parser

class Command_Parser(Base_Parser):
    selection = "commands"

    def parse(self, element, registry: Registry):
        
        for command_el in element.findall("command"):
            if "vulkan" not in command_el.get("api", "vulkan").split(","):
                continue  # vulkansc-only command variant, skip

            alias = command_el.get("alias")
            if alias:
                registry.commands[command_el.get("name")] = Command(
                    name=command_el.get("name"),
                    alias=alias,
                )
                continue

            proto = parse_member(command_el.find("proto"))
            params = [
                parse_member(p) for p in command_el.findall("param")
                if "vulkan" in p.get("api", "vulkan").split(",")
            ]
            success_codes=[c for c in command_el.get("successcodes", "").split(",") if c]

            registry.commands[proto.name] = Command(
                name=proto.name,
                return_type=proto.type,
                params=params,
                success_codes=success_codes
            )
from scripts.model import C_Type, Member
import re

def parse_member(member_el) -> Member:
    type_el = member_el.find("type")
    name_el = member_el.find("name")

    pre_text = (member_el.text or "")
    const = "const" in pre_text

    between = (type_el.tail or "")
    pointer_level = between.count("*")

    after = (name_el.tail or "").strip()

    array_len = None
    enum_el = member_el.find("enum")
    if enum_el is not None:
        array_len = [enum_el.text]
    elif after:
        dims = re.findall(r"\[([^\]]+)\]", after)
        array_len = dims if dims else None
    else:
        array_len = None    # e.g. "[4]" -> "4"

    c_type = C_Type(name=type_el.text, pointer_level=pointer_level, const=const)

    return Member(
        name=name_el.text,
        type=c_type,
        array_len=array_len,
        len=member_el.get("len"),
        optional=member_el.get("optional") == "true",
        comment=member_el.findtext("comment"),
        default_value = member_el.get("values")
    )from scripts.model import C_Type

class C_Type_Parser:
    
    @staticmethod
    def from_xml(type_element):
        
        if type_element is None:
            return None
        
        text = type_element.text or ""

        if type_element.tail:
            text += type_element.tail.strip()
        
        return C_Type_Parser.parse(text)
    
    @staticmethod
    def parse(name: str) -> C_Type:

        pointer_level = name.count("*")

        name = name.replace("*", "").strip()

        const = False

        if name.startswith("const"):
            const = True
            name = name[6:]
        
        return C_Type(
            name=name,
            pointer_level=pointer_level,
            const=const
        )from scripts.model import Registry, Enums_Group, Enum_Value, C_Type
from .base import Base_Parser

class Enums_Group_Parser(Base_Parser):

    selection = "enums"

    def parse(self, element, registry: Registry):
        name = element.get("name")
        enum_type = element.get("type")   # "enum" | "bitmask" | None (constants group)
        comment = element.get("comment")

        group = Enums_Group(name=name, type=enum_type, comment=comment)

        for enum_el in element.findall("enum"):
            ev_name = enum_el.get("name")
            value = enum_el.get("value")
            bitpos = enum_el.get("bitpos")
            alias = enum_el.get("alias")
            comment = enum_el.get("comment")
            type_attr = enum_el.get("type")
            ev_type = C_Type(name=type_attr) if type_attr else None

            group.values.append(Enum_Value(
                name=ev_name,
                value=value,
                bitpos=int(bitpos) if bitpos is not None else None,
                type=ev_type,
                alias=alias,
                comment=comment,
            ))

        registry.enums_groups[name] = group