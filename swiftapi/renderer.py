from pathlib import Path
from typing import Any, Dict

from jinja2 import Environment, FileSystemLoader, StrictUndefined


TEMPLATES_DIR = Path(__file__).parent / "templates"

# Type mapping: schema type → Python type → SQLAlchemy column type
PYTHON_TYPE_MAP = {
    "str": "str",
    "int": "int",
    "float": "float",
    "bool": "bool",
    "datetime": "datetime",
    "date": "date",
    "text": "str",
    "uuid": "str",
}

SQLALCHEMY_TYPE_MAP = {
    "str": "String",
    "int": "Integer",
    "float": "Float",
    "bool": "Boolean",
    "datetime": "DateTime",
    "date": "Date",
    "text": "Text",
    "uuid": "String(36)",
}


def _to_snake(name: str) -> str:
    import re
    s1 = re.sub("(.)([A-Z][a-z]+)", r"\1_\2", name)
    return re.sub("([a-z0-9])([A-Z])", r"\1_\2", s1).lower()


def _to_plural(name: str) -> str:
    name = _to_snake(name)
    if name.endswith("y"):
        return name[:-1] + "ies"
    elif name.endswith(("s", "x", "z", "ch", "sh")):
        return name + "es"
    return name + "s"


class TemplateRenderer:
    def __init__(self):
        self.env = Environment(
            loader=FileSystemLoader(str(TEMPLATES_DIR)),
            undefined=StrictUndefined,
            trim_blocks=True,
            lstrip_blocks=True,
        )
        self.env.filters["snake"] = _to_snake
        self.env.filters["plural"] = _to_plural
        self.env.filters["py_type"] = lambda t: PYTHON_TYPE_MAP.get(t, "str")
        self.env.filters["sa_type"] = lambda t: SQLALCHEMY_TYPE_MAP.get(t, "String")

    def render(self, template_name: str, context: Dict[str, Any]) -> str:
        tmpl = self.env.get_template(template_name)
        return tmpl.render(**context)
