# SwiftAPI

> CLI scaffolding tool that auto-generates production-ready FastAPI projects from a YAML/JSON schema — eliminating repetitive boilerplate for backend developers.

---

## Features

- **Schema-driven generation** — define your data models once in YAML or JSON
- **Full CRUD scaffold** — routes, Pydantic schemas, and SQLAlchemy models per model
- **Relationship support** — `one_to_one`, `one_to_many`, `many_to_one`, `many_to_many`
- **Database flexibility** — SQLite (default) or PostgreSQL
- **JWT Auth scaffold** — register, login, token endpoints via `--auth`
- **Dry-run mode** — preview the file tree before committing
- **Test stubs** — per-model pytest files with full CRUD coverage generated automatically

---

## Installation

```bash
pip install swiftapi
# or from source:
git clone https://github.com/Aditya-Tapse/SwiftAPI.git
cd swiftapi && pip install -e .
```

---

## Quick Start

### 1. Create a schema

```bash
swiftapi init-schema          # generates schema.yaml starter
```

### 2. Generate the project

```bash
# Basic (SQLite)
swiftapi generate schema.yaml ./projects

# With PostgreSQL + JWT auth
swiftapi generate schema.yaml ./projects --db postgresql --auth

# Preview without writing files
swiftapi generate schema.yaml ./projects --dry-run
```

### 3. Run your API

```bash
cd projects/{your_project}
pip install -r requirements.txt
uvicorn app.main:app --reload
# → http://localhost:8000/docs
```

---

## CLI Reference

```
Usage: swiftapi [OPTIONS] COMMAND [ARGS]...

Commands:
  generate     Generate a FastAPI project from a schema file
  validate     Validate a schema file without generating
  init-schema  Create a starter schema.yaml template
```

### `generate` flags

| Flag | Default | Description |
|------|---------|-------------|
| `--db` | `sqlite` | Database backend (`sqlite` or `postgresql`) |
| `--auth` | off | Scaffold JWT authentication endpoints |
| `--dry-run` | off | Preview file tree without writing |
| `--force` | off | Overwrite existing output directory |

---
