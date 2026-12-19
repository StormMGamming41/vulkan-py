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

    bit_width = None
    m = re.match(r":\s*(\d+)", after)
    if m:
        bit_width = int(m.group(1))
        
    enum_els = member_el.findall("enum")

    if enum_els:
        array_len = [e.text for e in enum_els]

        # handle numeric dimensions written after the name
        dims = re.findall(r"\[([^\]]+)\]", after)
        array_len.extend(dims)

    elif after:
        dims = re.findall(r"\[([^\]]+)\]", after)
        array_len = dims if dims else None

    else:
        array_len = None

    c_type = C_Type(
        name=type_el.text,
        pointer_level=pointer_level,
        const=const
    )

    return Member(
        name=name_el.text,
        type=c_type,
        array_len=array_len,
        bit_width=bit_width,
        len=member_el.get("len"),
        optional=member_el.get("optional") == "true",
        comment=member_el.findtext("comment"),
        default_value=member_el.get("values")
    )
