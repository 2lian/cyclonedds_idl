from dataclasses import dataclass, field, fields
from typing import Optional

import pytest

import cyclonedds_idl as idl
from cyclonedds_idl import annotations, types


@dataclass
class Child(idl.IdlStruct):
    value: types.int32 = 0


@dataclass
class Message(idl.IdlStruct, typename="example/Message"):
    identifier: types.uint32 = 0
    child: Child = field(default_factory=Child)
    values: types.sequence[types.int16] = ()
    label: types.bounded_str[32] = ""
    maybe_count: Optional[types.int64] = None

    annotations.key("identifier")


class Choice(idl.IdlUnion, discriminator=types.int8):
    number: types.case[1, types.int32]
    text: types.default[str]


@dataclass
class Flags(idl.IdlBitmask):
    readable: bool = False
    writable: bool = False


@dataclass
class Base(idl.IdlStruct):
    base_value: types.int16 = 0


@dataclass
class Derived(Base):
    derived_value: str = ""


@dataclass
class DeferredReference(idl.IdlStruct):
    target: "LaterType"


@dataclass
class LaterType(idl.IdlStruct):
    value: int = 0


def roundtrip(value):
    return value.__class__.deserialize(value.serialize())


def test_source_declaration_syntax_and_roundtrip_are_unchanged():
    value = Message(
        identifier=7,
        child=Child(value=11),
        values=[1, 2, 3],
        label="hello",
        maybe_count=99,
    )

    assert roundtrip(value) == value
    assert Message.__idl_typename__ == "example/Message"
    assert Message.__idl__.get_member_id("identifier") == 0


def test_deferred_forward_reference_roundtrip():
    value = DeferredReference(target=LaterType(value=42))
    assert roundtrip(value) == value


def test_union_declaration_and_usage_are_unchanged():
    number = Choice(number=42)
    text = Choice(text="fallback")

    assert roundtrip(number) == number
    text_out = roundtrip(text)
    assert text_out.value == text.value
    assert text_out.text == text.text


def test_bitmask_declaration_and_usage_are_unchanged():
    value = Flags(readable=True, writable=False)

    assert value.as_mask() == 1
    assert Flags.from_mask(value.as_mask()) == value


def test_inherited_dataclass_fields_are_preserved():
    value = Derived(base_value=3, derived_value="child")

    assert [field.name for field in fields(Derived)] == [
        "base_value",
        "derived_value",
    ]
    assert roundtrip(value) == value


def test_dynamic_factory_declaration_and_usage_are_unchanged():
    Dynamic = idl.make_idl_struct(
        "Dynamic",
        "example/Dynamic",
        {"count": types.int32, "name": str},
    )
    value = Dynamic(count=5, name="factory")

    assert roundtrip(value) == value

    DynamicChoice = idl.make_idl_union(
        "DynamicChoice",
        "example/DynamicChoice",
        {"count": types.case[1, types.int32], "name": types.default[str]},
        types.int8,
    )
    choice = DynamicChoice(count=8)
    assert roundtrip(choice) == choice

    DynamicFlags = idl.make_idl_bitmask(
        "DynamicFlags",
        "example/DynamicFlags",
        ["first", "second"],
    )
    flags = DynamicFlags(first=False, second=True)
    assert flags.as_mask() == 2


def test_unknown_field_annotation_still_fails_at_class_creation():
    with pytest.raises(TypeError, match="Member missing is not defined"):

        class Invalid(idl.IdlStruct):
            value: int

            annotations.key("missing")
