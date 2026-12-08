from dataclasses import dataclass, field
from enum import Enum
from typing import Any



class FieldType(str, Enum):
    TEXT = "text"
    TEXTAREA = "textarea"
    SELECT = "select"
    RADIO = "radio"
    CHECKBOX = "checkbox"
    FILE = "file"


class FieldSource(str, Enum):
    PROFILE = "profile"
    GENERATED = "generated"
    MISSING = "missing"


@dataclass
class FieldSpec:
    marker_id: str
    label: str
    field_type: FieldType
    required: bool = False
    options: list[str] = field(default_factory=list)


@dataclass
class FieldPlan:
    field: FieldSpec
    value: Any
    source: FieldSource


def describe_missing_field(f: FieldSpec) -> str:
    """Label for a still-missing field, appending its choices for a select/radio
    group (e.g. "Pizza Size (Small/Medium/Large)") so the user knows what answer
    is expected instead of just the bare group label. Used by the agent and follow-up input handler."""
    label = f.label or f.marker_id
    return f"{label} ({'/'.join(f.options)})" if f.options else label


def describe_fields_for_llm(fields: list[FieldSpec], include_required: bool = False) -> list[dict]:
    """Compact field descriptors for LLM prompts — marker_id, label, field_type,
    options, and optionally required. Shared by mapper.py's profile-mapping call
    and reply_matcher.py's reply-matching call, which each build their own prompt
    around the same underlying field shape."""
    descriptions = []
    for f in fields:
        d = {"marker_id": f.marker_id, "label": f.label, "field_type": f.field_type.value, "options": f.options}
        if include_required:
            d["required"] = f.required
        descriptions.append(d)
    return descriptions
