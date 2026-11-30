"""Regression tests for the Gemini response-schema sanitizer.

Two real bugs this guards against:
1. A field literally named ``title`` (or ``default``) was dropped from the schema
   because those strings are also JSON-Schema metadata keywords — so Gemini
   omitted the field and structured validation always fell back.
2. ``required`` could reference a property that had been dropped, which the
   Gemini Developer API rejects ("required[i]: property is not defined").
"""

from app.integrations.llm.gemini import _gemini_schema
from pydantic import BaseModel, Field


class Day(BaseModel):
    day: int
    title: str  # a property whose NAME collides with a schema keyword
    default: str = "x"  # ditto
    note: str | None = None


class Outline(BaseModel):
    focus: str
    days: list[Day] = Field(default_factory=list)
    freeform: dict[str, str] = Field(default_factory=dict)  # dropped (free-form map)


def _find_objects(node: object):
    if isinstance(node, dict):
        yield node
        for v in node.values():
            yield from _find_objects(v)
    elif isinstance(node, list):
        for v in node:
            yield from _find_objects(v)


def test_property_named_title_and_default_survive() -> None:
    schema = _gemini_schema(Outline)
    day_props = schema["properties"]["days"]["items"]["properties"]
    assert "title" in day_props
    assert "default" in day_props
    assert set(schema["properties"]["days"]["items"]["required"]) >= {"day", "title"}


def test_no_dangling_required_and_no_unsupported_keys() -> None:
    schema = _gemini_schema(Outline)
    unsupported = {"additionalProperties", "$schema", "$defs", "$ref", "discriminator"}
    for obj in _find_objects(schema):
        # required only lists properties that exist
        if obj.get("type") == "object" and isinstance(obj.get("required"), list):
            props = set(obj.get("properties", {}) or {})
            assert all(r in props for r in obj["required"])
        # no unsupported schema keywords leaked through
        assert not (set(obj) & unsupported)


def test_freeform_dict_field_is_dropped() -> None:
    # Free-form maps become additionalProperties which Gemini rejects — dropped.
    schema = _gemini_schema(Outline)
    assert "freeform" not in schema["properties"]
