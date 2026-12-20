"""Where a Systems42 vault keeps what (DR-049), in one place for every script.

A vault is the `sys42/` folder of a repository:

    sys42/
    ├── sys42.yaml      config()
    ├── method/         method()   schema, anchors, metamodel, templates, scripts
    ├── spec/           spec()     index.md, inbox/, archive/, wiki/
    └── custom/         custom()   the project's own rules and variants

Page folders in the metamodel (`folder: wiki/goals`) are relative to spec().
"""
from __future__ import annotations

from pathlib import Path

# This file sits in sys42/method/scripts/, so the vault is two levels up.
VAULT = Path(__file__).resolve().parents[2]


def method(vault: Path = VAULT) -> Path:
    return Path(vault) / "method"


def spec(vault: Path = VAULT) -> Path:
    return Path(vault) / "spec"


def custom(vault: Path = VAULT) -> Path:
    return Path(vault) / "custom"


def config(vault: Path = VAULT) -> Path:
    return Path(vault) / "sys42.yaml"


def wiki(vault: Path = VAULT) -> Path:
    return spec(vault) / "wiki"


def inbox(vault: Path = VAULT) -> Path:
    return spec(vault) / "inbox"


def archive(vault: Path = VAULT) -> Path:
    return spec(vault) / "archive"


def sources(vault: Path = VAULT) -> Path:
    return archive(vault) / "sources"


def index(vault: Path = VAULT) -> Path:
    return spec(vault) / "index.md"
