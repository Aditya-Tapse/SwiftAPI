import shutil
from pathlib import Path
from typing import Any, Dict

import click

from .renderer import TemplateRenderer


class ProjectGenerator:
    """Orchestrates generation of the full FastAPI project from a schema."""

    def __init__(
        self,
        schema: Dict[str, Any],
        output_dir: Path,
        db_type: str,
        auth: bool,
        dry_run: bool,
        force: bool,
    ):
        self.schema = schema
        self.output_dir = output_dir
        self.db_type = db_type
        self.auth = auth
        self.dry_run = dry_run
        self.force = force
        self.project_name = schema.get("project", {}).get("name", "my_project").lower().replace(" ", "_")
        self.renderer = TemplateRenderer()
        self.project_root = output_dir / self.project_name

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def preview(self) -> None:
        """Print the file tree that would be generated."""
        files = self._collect_files()
        click.echo(f"  📁 {self.project_root}/")
        for path, _ in files:
            rel = path.relative_to(self.project_root)
            depth = len(rel.parts)
            indent = "  " + "  " * depth
            is_last_depth = True  # simplified – just indent nicely
            click.echo(f"{indent}{'└─' if is_last_depth else '├─'} {rel.name}")
        click.echo(f"\n  Total: {len(files)} file(s) would be created.\n")

    def generate(self) -> None:
        """Write all project files to disk."""
        if self.project_root.exists():
            if not self.force:
                raise FileExistsError(f"Directory '{self.project_root}' already exists.")
            shutil.rmtree(self.project_root)

        files = self._collect_files()

        click.echo(f"  📁 Creating project structure ...\n")
        for path, content in files:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
            rel = path.relative_to(self.project_root)
            click.echo(f"     {click.style('✔', fg='green')}  {rel}")

    # ------------------------------------------------------------------
    # Internal helpers
    # ------------------------------------------------------------------

    def _collect_files(self):
        """Return list of (Path, content_str) for every file to generate."""
        models = self.schema.get("models", [])
        project_info = self.schema.get("project", {})
        ctx = {
            "project_name": self.project_name,
            "project_description": project_info.get("description", ""),
            "project_version": project_info.get("version", "0.1.0"),
            "db_type": self.db_type,
            "auth": self.auth,
            "models": models,
        }

        files = []
        root = self.project_root
        app = root / "app"

        # Top-level files
        files += [
            (root / "requirements.txt", self.renderer.render("requirements.txt.j2", ctx)),
            (root / ".env.example", self.renderer.render("env_example.j2", ctx)),
            (root / "README.md", self.renderer.render("readme.md.j2", ctx)),
            (root / "alembic.ini", self.renderer.render("alembic_ini.j2", ctx)),
        ]

        # app/
        files += [
            (app / "__init__.py", ""),
            (app / "main.py", self.renderer.render("main.py.j2", ctx)),
            (app / "config.py", self.renderer.render("config.py.j2", ctx)),
            (app / "database.py", self.renderer.render("database.py.j2", ctx)),
            (app / "dependencies.py", self.renderer.render("dependencies.py.j2", ctx)),
        ]

        # models / schemas / routes per model
        for model in models:
            model_ctx = {**ctx, "model": model}
            name_lower = model["name"].lower()

            files.append((app / "models" / f"{name_lower}.py", self.renderer.render("model.py.j2", model_ctx)))
            files.append((app / "schemas" / f"{name_lower}.py", self.renderer.render("schema.py.j2", model_ctx)))
            files.append((app / "routes" / f"{name_lower}.py", self.renderer.render("route.py.j2", model_ctx)))

        # __init__ stubs for sub-packages
        for pkg in ("models", "schemas", "routes"):
            files.append((app / pkg / "__init__.py", ""))

        # Optional auth scaffold
        if self.auth:
            files += [
                (app / "auth" / "__init__.py", ""),
                (app / "auth" / "jwt.py", self.renderer.render("auth_jwt.py.j2", ctx)),
                (app / "auth" / "routes.py", self.renderer.render("auth_routes.py.j2", ctx)),
                (app / "auth" / "schemas.py", self.renderer.render("auth_schemas.py.j2", ctx)),
            ]

        # tests/
        files += [
            (root / "tests" / "__init__.py", ""),
            (root / "tests" / "conftest.py", self.renderer.render("conftest.py.j2", ctx)),
        ]
        for model in models:
            model_ctx = {**ctx, "model": model}
            name_lower = model["name"].lower()
            files.append((root / "tests" / f"test_{name_lower}.py", self.renderer.render("test_model.py.j2", model_ctx)))

        return files