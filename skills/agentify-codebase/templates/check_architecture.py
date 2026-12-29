#!/usr/bin/env python3
"""Static architecture, security, & zero-slack ratchet gate (stdlib ast, <60ms).

Adapt the directory paths, ceilings, and rules below to your Python backend.
Usage:
  python scripts/check_architecture.py --self-test
  python scripts/check_architecture.py
  python scripts/check_architecture.py --fix-ratchets
"""

from __future__ import annotations

import ast
import re
import sys
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
APP_DIR = PROJECT_ROOT / "app"

MAX_ROUTE_LINES = 350
MAX_MODULE_LINES = 800
LARGE_MODULE_SHRINK_SLACK = 40

# Thin barrel/facade ceilings so decomposed entrypoints never re-accumulate inline logic.
FACADE_MODULE_CEILINGS: dict[str, int] = {
    # Example: "app/db/repository.py": 260,
}

# One-way zero-slack ratchets for legacy >MAX_MODULE_LINES files.
# Never add new entries manually; run `--fix-ratchets` after shrinking a file.
RATCHET_LARGE_MODULES: dict[str, int] = {}

# Approved auth dependency names for FastAPI/web route handlers.
APPROVED_AUTH_DEPENDENCIES: frozenset[str] = frozenset(
    {
        "get_current_user",
        "get_optional_user",
        "require_admin",
    }
)

# Default-deny public route allowlist: ("app/routes/health.py", "health_check"): "Reason"
PUBLIC_ROUTE_ALLOWLIST: dict[tuple[str, str], str] = {
    ("app/routes/health.py", "health_check"): "Public liveness probe",
}

SUPPRESSION_COMMENT_RE = re.compile(r"#\s*(?:noqa|type:\s*ignore)\b")
FILENAME_VERSION_RE = re.compile(r"(?:^|[._-])v\d+(?:$|[._-])", re.IGNORECASE)


@dataclass(frozen=True)
class Violation:
    file: str
    line: int
    rule: str
    message: str


def _iter_imported_modules(tree: ast.AST) -> list[tuple[int, str]]:
    imports: list[tuple[int, str]] = []
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                imports.append((node.lineno, alias.name))
        elif isinstance(node, ast.ImportFrom) and node.module:
            imports.append((node.lineno, node.module))
    return imports


def _is_router_decorator(dec: ast.AST) -> bool:
    if not isinstance(dec, ast.Call):
        return False
    func = dec.func
    return (
        isinstance(func, ast.Attribute)
        and isinstance(func.value, ast.Name)
        and func.value.id == "router"
        and func.attr in {"get", "post", "put", "patch", "delete"}
    )


def _has_keyword(call: ast.Call, name: str) -> bool:
    return any(kw.arg == name for kw in call.keywords)


def _is_204_decorator(call: ast.Call) -> bool:
    return any(
        kw.arg == "status_code"
        and isinstance(kw.value, ast.Constant)
        and kw.value.value == 204
        for kw in call.keywords
    )


def _ast_contains_name(node: ast.AST, names: frozenset[str]) -> bool:
    for child in ast.walk(node):
        if isinstance(child, ast.Name) and child.id in names:
            return True
        if isinstance(child, ast.Attribute) and child.attr in names:
            return True
    return False


def _handler_has_auth(fn: ast.FunctionDef | ast.AsyncFunctionDef) -> bool:
    for dec in fn.decorator_list:
        if isinstance(dec, ast.Call):
            for kw in dec.keywords:
                if kw.arg == "dependencies" and _ast_contains_name(
                    kw.value, APPROVED_AUTH_DEPENDENCIES
                ):
                    return True
    all_args = [*fn.args.posonlyargs, *fn.args.args, *fn.args.kwonlyargs]
    for arg in all_args:
        if arg.annotation is not None and _ast_contains_name(
            arg.annotation, APPROVED_AUTH_DEPENDENCIES
        ):
            return True
    for default in [
        *fn.args.defaults,
        *(d for d in fn.args.kw_defaults if d is not None),
    ]:
        if _ast_contains_name(default, APPROVED_AUTH_DEPENDENCIES):
            return True
    return False


def scan_source(
    rel_path: str, source: str, *, enforce_ratchets: bool = True
) -> list[Violation]:
    tree = ast.parse(source, filename=rel_path)
    lines = source.splitlines()
    violations: list[Violation] = []
    imports = _iter_imported_modules(tree)

    # 0. Unversioned module filenames
    path_obj = Path(rel_path)
    for part in [*path_obj.parts[:-1], path_obj.stem]:
        if FILENAME_VERSION_RE.search(part):
            violations.append(
                Violation(
                    rel_path,
                    1,
                    "no-version-prefixes",
                    f"Keep module/dir name '{part}' unversioned.",
                )
            )
            break

    # 1. No ORM / SQLAlchemy in routes
    if rel_path.startswith("app/routes/"):
        for lineno, mod in imports:
            if (
                mod == "sqlalchemy"
                or mod.startswith("sqlalchemy.")
                or mod == "app.db.models"
            ):
                violations.append(
                    Violation(
                        rel_path,
                        lineno,
                        "no-route-sqlalchemy",
                        "Routes must not import sqlalchemy or ORM models; delegate to app/db/repos/ or app/services/.",
                    )
                )
            if mod.startswith("app.routes."):
                violations.append(
                    Violation(
                        rel_path,
                        lineno,
                        "no-cross-route-import",
                        "Routes must not import sibling routes; move shared deps to app/deps.py and logic to app/services/.",
                    )
                )

    # 2. Pure domain engine boundary
    if rel_path.startswith("app/engine/"):
        for lineno, mod in imports:
            if mod.startswith(("app.db", "app.routes", "app.runtime")):
                violations.append(
                    Violation(
                        rel_path,
                        lineno,
                        "no-engine-db-import",
                        "app/engine/ must remain pure domain logic; define Protocols/dataclasses instead of importing DB/routes.",
                    )
                )

    # 3. Thin route line ceiling
    if rel_path.startswith("app/routes/") and rel_path != "app/routes/__init__.py":
        if len(lines) > MAX_ROUTE_LINES:
            violations.append(
                Violation(
                    rel_path,
                    len(lines),
                    "max-route-lines",
                    f"Route has {len(lines)} lines (max {MAX_ROUTE_LINES}); move orchestration/schemas to app/services/.",
                )
            )

    # 4. Async SQLAlchemy lazy="raise"
    if rel_path == "app/db/models.py":
        for node in ast.walk(tree):
            if (
                isinstance(node, ast.Call)
                and isinstance(node.func, ast.Name)
                and node.func.id == "relationship"
                and not _has_keyword(node, "lazy")
            ):
                violations.append(
                    Violation(
                        rel_path,
                        node.lineno,
                        "require-lazy-raise",
                        "Add lazy='raise' to relationship() to prevent async MissingGreenlet crashes; use selectinload().",
                    )
                )

    # 5. Typed response_model= & Default-Deny Route Auth
    if rel_path.startswith("app/routes/"):
        for stmt in tree.body:
            if not isinstance(stmt, (ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            route_decs = [
                d
                for d in stmt.decorator_list
                if _is_router_decorator(d) and isinstance(d, ast.Call)
            ]
            if not route_decs:
                continue
            for dec in route_decs:
                if not _has_keyword(dec, "response_model") and not _is_204_decorator(
                    dec
                ):
                    violations.append(
                        Violation(
                            rel_path,
                            stmt.lineno,
                            "require-response-model",
                            "Declare response_model=<PydanticModel> (or status_code=204) on every @router.* handler.",
                        )
                    )
            allow_key = (rel_path, stmt.name)
            has_auth = _handler_has_auth(stmt)
            is_public = enforce_ratchets and allow_key in PUBLIC_ROUTE_ALLOWLIST
            if not has_auth and not is_public:
                violations.append(
                    Violation(
                        rel_path,
                        stmt.lineno,
                        "require-route-auth",
                        f"Handler '{stmt.name}' lacks an approved auth dependency; inject one or audit in PUBLIC_ROUTE_ALLOWLIST.",
                    )
                )
            elif has_auth and is_public:
                violations.append(
                    Violation(
                        rel_path,
                        stmt.lineno,
                        "stale-ratchet",
                        f"Handler '{stmt.name}' now has auth; remove {allow_key} from PUBLIC_ROUTE_ALLOWLIST.",
                    )
                )

    # 6. Ban silent broad except: pass/continue
    for node in ast.walk(tree):
        if isinstance(node, ast.ExceptHandler):
            is_broad = node.type is None or (
                isinstance(node.type, ast.Name)
                and node.type.id in {"Exception", "BaseException"}
            )
            if (
                is_broad
                and len(node.body) == 1
                and isinstance(node.body[0], (ast.Pass, ast.Continue))
            ):
                violations.append(
                    Violation(
                        rel_path,
                        node.lineno,
                        "no-silent-except",
                        "Silent `except Exception: pass/continue` is banned; narrow the exception type or log telemetry.",
                    )
                )

    # 7. Ban inline # noqa and # type: ignore escape hatches
    for idx, line in enumerate(lines, start=1):
        if SUPPRESSION_COMMENT_RE.search(line):
            violations.append(
                Violation(
                    rel_path,
                    idx,
                    "no-untracked-suppressions",
                    "Inline `# noqa` and `# type: ignore` are banned in app/; fix the root lint/type issue.",
                )
            )

    # 8. Module line ceiling, thin-facade lock, & zero-slack ratchet
    facade_ceiling = FACADE_MODULE_CEILINGS.get(rel_path)
    ceiling = RATCHET_LARGE_MODULES.get(rel_path) if enforce_ratchets else None
    effective_max = (
        facade_ceiling
        if facade_ceiling is not None
        else (ceiling if ceiling is not None else MAX_MODULE_LINES)
    )
    if len(lines) > effective_max:
        violations.append(
            Violation(
                rel_path,
                len(lines),
                "max-module-lines",
                f"Module has {len(lines)} lines (ceiling {effective_max}); split into focused domain modules.",
            )
        )
    elif ceiling is not None:
        if len(lines) <= MAX_MODULE_LINES:
            violations.append(
                Violation(
                    rel_path,
                    len(lines),
                    "stale-ratchet",
                    f"Module shrank to {len(lines)} lines (<= {MAX_MODULE_LINES}); run --fix-ratchets to remove it.",
                )
            )
        elif ceiling - len(lines) >= LARGE_MODULE_SHRINK_SLACK:
            violations.append(
                Violation(
                    rel_path,
                    len(lines),
                    "stale-ratchet",
                    f"Module shrank from {ceiling} to {len(lines)} lines; run --fix-ratchets to tighten ceiling.",
                )
            )

    return violations


def run_self_test() -> None:
    sample_route = (
        "from sqlalchemy import select\n"
        "from app.routes.auth import helper\n"
        "@router.get('/items')\n"
        "async def list_items():\n"
        "    try:\n"
        "        return []  # type: ignore\n"
        "    except Exception:\n"
        "        pass\n"
    )
    got = {
        v.rule
        for v in scan_source(
            "app/routes/v2_items.py", sample_route, enforce_ratchets=False
        )
    }
    expected = {
        "no-version-prefixes",
        "no-route-sqlalchemy",
        "no-cross-route-import",
        "require-response-model",
        "require-route-auth",
        "no-silent-except",
        "no-untracked-suppressions",
    }
    if not expected.issubset(got):
        raise SystemExit(f"Self-test failed: missing {expected - got}")

    clean_route = (
        "from fastapi import Depends\n"
        "@router.get('/items', response_model=list[str])\n"
        "async def list_items(user=Depends(get_current_user)):\n"
        "    return []\n"
    )
    if scan_source("app/routes/items.py", clean_route, enforce_ratchets=False):
        raise SystemExit("Self-test failed: clean route produced false positive")

    print("check_architecture self-test: all rules verified.")


def fix_ratchets() -> int:
    script_path = Path(__file__).resolve()
    src = script_path.read_text(encoding="utf-8")
    next_entries: list[tuple[str, int]] = []
    for rel_path, old_ceiling in sorted(RATCHET_LARGE_MODULES.items()):
        full = PROJECT_ROOT / rel_path
        if not full.exists():
            continue
        actual = len(full.read_text(encoding="utf-8").splitlines())
        if actual <= MAX_MODULE_LINES:
            continue
        next_entries.append((rel_path, min(old_ceiling, actual)))
    body = "\n".join(f'    "{p}": {c},' for p, c in next_entries)
    replacement = (
        f"RATCHET_LARGE_MODULES: dict[str, int] = {{\n{body}\n}}"
        if next_entries
        else "RATCHET_LARGE_MODULES: dict[str, int] = {}"
    )
    updated = re.sub(
        r"RATCHET_LARGE_MODULES: dict\[str, int\] = \{[\s\S]*?\}",
        replacement,
        src,
        count=1,
    )
    script_path.write_text(updated, encoding="utf-8")
    print(f"Tightened ratchets: {len(next_entries)} legacy module(s) remaining.")
    return 0


def main() -> int:
    if "--self-test" in sys.argv:
        run_self_test()
        return 0
    if "--fix-ratchets" in sys.argv:
        return fix_ratchets()

    violations: list[Violation] = []
    for py_file in sorted(APP_DIR.rglob("*.py")):
        rel = py_file.relative_to(PROJECT_ROOT).as_posix()
        violations.extend(scan_source(rel, py_file.read_text(encoding="utf-8")))

    if violations:
        for v in violations:
            print(f"{v.file}:{v.line}: [{v.rule}] {v.message}", file=sys.stderr)
        print(
            f"check_architecture failed with {len(violations)} violation(s).",
            file=sys.stderr,
        )
        return 1

    print("check_architecture: all static invariants & ratchets passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
