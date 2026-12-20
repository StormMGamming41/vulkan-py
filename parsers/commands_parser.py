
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