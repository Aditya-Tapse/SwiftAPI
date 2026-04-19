import json
from pathlib import Path
from typing import Any, Dict

import yaml


VALID_FIELD_TYPES = {"str", "int", "float", "bool", "datetime", "date", "text", "uuid"}
VALID_RELATIONSHIP_TYPES = {"one_to_one", "one_to_many", "many_to_one", "many_to_many"}


def load_schema(path: str) -> Dict[str, Any]:
    """Load and validate a YAML or JSON schema file."""
    p = Path(path)
    suffix = p.suffix.lower()

    if suffix in (".yaml", ".yml"):
        with open(p) as f:
            raw = yaml.safe_load(f)
    elif suffix == ".json":
        with open(p) as f:
            raw = json.load(f)
    else:
        raise ValueError(f"Unsupported schema format '{suffix}'. Use .yaml, .yml, or .json.")

    if raw is None:
        raise ValueError("Schema file is empty.")

    _validate_schema(raw)
    return raw


def _validate_schema(schema: Dict[str, Any]) -> None:
    """Validate schema structure and raise descriptive errors."""
    if "models" not in schema or not isinstance(schema["models"], list):
        raise ValueError("Schema must contain a top-level 'models' list.")

    if len(schema["models"]) == 0:
        raise ValueError("Schema must define at least one model.")

    model_names = set()
    for model in schema["models"]:
        _validate_model(model, model_names)
        model_names.add(model["name"])

    # Second pass: validate relationship references
    for model in schema["models"]:
        for rel in model.get("relationships", []):
            ref = rel.get("references")
            if ref and ref not in model_names:
                raise ValueError(
                    f"Model '{model['name']}' has a relationship referencing unknown model '{ref}'."
                )


def _validate_model(model: Dict[str, Any], existing_names: set) -> None:
    if "name" not in model:
        raise ValueError("Each model must have a 'name' field.")

    name = model["name"]

    if not name[0].isupper():
        raise ValueError(f"Model name '{name}' should be PascalCase (start with uppercase).")

    if name in existing_names:
        raise ValueError(f"Duplicate model name '{name}'.")

    fields = model.get("fields", [])
    if not isinstance(fields, list) or len(fields) == 0:
        raise ValueError(f"Model '{name}' must have at least one field.")

    field_names = set()
    for field in fields:
        _validate_field(field, name, field_names)
        field_names.add(field["name"])

    for rel in model.get("relationships", []):
        _validate_relationship(rel, name)


def _validate_field(field: Dict[str, Any], model_name: str, existing: set) -> None:
    if "name" not in field:
        raise ValueError(f"Each field in model '{model_name}' must have a 'name'.")
    if "type" not in field:
        raise ValueError(f"Field '{field['name']}' in model '{model_name}' must have a 'type'.")

    fname = field["name"]
    ftype = field["type"]

    if fname in existing:
        raise ValueError(f"Duplicate field '{fname}' in model '{model_name}'.")

    if ftype not in VALID_FIELD_TYPES:
        raise ValueError(
            f"Field '{fname}' in '{model_name}' has unknown type '{ftype}'. "
            f"Valid types: {sorted(VALID_FIELD_TYPES)}"
        )


def _validate_relationship(rel: Dict[str, Any], model_name: str) -> None:
    for required in ("field", "references", "type"):
        if required not in rel:
            raise ValueError(
                f"Relationship in model '{model_name}' is missing required key '{required}'."
            )

    rtype = rel["type"]
    if rtype not in VALID_RELATIONSHIP_TYPES:
        raise ValueError(
            f"Unknown relationship type '{rtype}' in model '{model_name}'. "
            f"Valid types: {sorted(VALID_RELATIONSHIP_TYPES)}"
        )
