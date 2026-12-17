"""Fitness function: fa rispettare le regole di dipendenza della Clean Architecture."""

import ast
from pathlib import Path

import pytest

PACKAGE_ROOT = Path(__file__).resolve().parents[1] / "src" / "maneggio"

FORBIDDEN_IMPORTS: dict[str, tuple[str, ...]] = {
    "domain": (
        "maneggio.application",
        "maneggio.infrastructure",
        "maneggio.api",
        "fastapi",
        "starlette",
        "sqlalchemy",
        "alembic",
        "pydantic",
    ),
    "application": (
        "maneggio.infrastructure",
        "maneggio.api",
        "fastapi",
        "starlette",
        "sqlalchemy",
        "alembic",
    ),
    "infrastructure": ("maneggio.api", "fastapi", "starlette"),
}


def _imported_modules(path: Path) -> set[str]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    modules: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            modules.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom) and node.module and node.level == 0:
            modules.add(node.module)
    return modules


@pytest.mark.parametrize("layer", sorted(FORBIDDEN_IMPORTS))
def test_layer_does_not_import_forbidden_modules(layer: str) -> None:
    forbidden = FORBIDDEN_IMPORTS[layer]
    violations = [
        f"{path.relative_to(PACKAGE_ROOT)} -> {module}"
        for path in (PACKAGE_ROOT / layer).rglob("*.py")
        for module in _imported_modules(path)
        if any(module == f or module.startswith(f"{f}.") for f in forbidden)
    ]
    assert not violations, f"Violazioni di dipendenza nel layer '{layer}':\n" + "\n".join(
        violations
    )
