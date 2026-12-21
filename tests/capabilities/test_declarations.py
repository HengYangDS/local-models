"""Every capability's declared evaluations resolve, and every measurement script stays runnable.

The scripts run in their runtimes' own interpreters, so the suite checks them statically: each is
declared, its runtime is a declared interpreter, it parses as Python 3.11, and it imports nothing
of this package beyond the shared core modules those interpreters can load: the paths, the
fixtures, the host readings, the catalog and the screen logger.
"""

import ast
import subprocess
from pathlib import Path

import pytest

from local_models import cli
from local_models.core import catalog, evaluations, paths

CAPABILITIES = cli.capability_modules()
SCRIPTS = sorted(Path(paths.CAPABILITIES).glob("*/scripts/*.py"))
ALLOWED = {
    "local_models.core.paths",
    "local_models.core.fixtures",
    "local_models.core.host",
    "local_models.core.catalog",
    "local_models.core.screen",
    "local_models.core",
}


def declared():
    for capability, module in CAPABILITIES.items():
        for name, entry in module.EVALUATIONS.items():
            yield capability, name, entry


def test_every_capability_with_scripts_declares_evaluations():
    with_scripts = {path.parent.parent.name.replace("_", "-") for path in SCRIPTS}
    assert with_scripts <= set(CAPABILITIES)


def test_every_capability_package_is_in_the_catalog():
    assert set(CAPABILITIES) <= set(catalog.load().capabilities)


@pytest.mark.parametrize(("capability", "name", "entry"), list(declared()))
def test_each_declaration_resolves(capability, name, entry):
    if isinstance(entry, evaluations.Module):
        assert callable(entry.module.main)
        return
    command = evaluations.command(entry, capability, catalog.load())
    assert Path(command[command.index("-I") + 1]).is_file(), f"{capability} {name}"


def test_every_script_is_declared_or_imported_by_one():
    used = {
        (capability, entry.file)
        for capability, _, entry in declared()
        if isinstance(entry, evaluations.Script)
    }
    imported = set()
    for path in SCRIPTS:
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import | ast.ImportFrom):
                names = [node.module] if isinstance(node, ast.ImportFrom) else []
                names += [alias.name for alias in getattr(node, "names", [])]
                imported.update(f"{name}.py" for name in names if name)
    for path in SCRIPTS:
        capability = path.parent.parent.name.replace("_", "-")
        assert (capability, path.name) in used or path.name in imported, path


@pytest.mark.parametrize("path", SCRIPTS, ids=lambda path: path.name)
def test_each_script_parses_as_python_311_and_imports_only_the_shared_core(path):
    tree = ast.parse(path.read_text(encoding="utf-8"), feature_version=(3, 11))
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                if alias.name.startswith("local_models"):
                    assert alias.name in ALLOWED - {"local_models.core"}, (path.name, alias.name)
        if isinstance(node, ast.ImportFrom) and (node.module or "").startswith("local_models"):
            assert node.module in ALLOWED, f"{path.name} imports {node.module}"
            if node.module == "local_models.core":
                assert {alias.name for alias in node.names} <= {
                    "paths",
                    "fixtures",
                    "host",
                    "catalog",
                    "screen",
                }


@pytest.mark.parametrize("path", SCRIPTS, ids=lambda path: path.name)
def test_a_script_that_imports_local_models_puts_src_on_sys_path_first(path):
    tree = ast.parse(path.read_text(encoding="utf-8"))
    local = [
        node
        for node in ast.walk(tree)
        if (isinstance(node, ast.ImportFrom) and (node.module or "").startswith("local_models"))
        or (
            isinstance(node, ast.Import)
            and any(alias.name.startswith("local_models") for alias in node.names)
        )
    ]
    if not local:
        return
    first = min(node.lineno for node in local)
    inserts = [
        node.lineno
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and node.func.attr == "insert"
        and isinstance(node.func.value, ast.Attribute)
        and node.func.value.attr == "path"
        and len(node.args) >= 2
        and "../../../../.." in ast.unparse(node.args[1])
    ]
    assert inserts and min(inserts) < first, path.name


IMPORTED_BY_SCRIPTS = [
    "__init__.py",
    "core/__init__.py",
    "core/paths.py",
    "core/fixtures.py",
    "core/host.py",
    "core/catalog.py",
    "core/screen.py",
]


@pytest.mark.parametrize("name", IMPORTED_BY_SCRIPTS)
def test_what_scripts_import_parses_as_python_311(name):
    source = (Path(paths.CAPABILITIES).parent / name).read_text(encoding="utf-8")
    ast.parse(source, feature_version=(3, 11))


def test_the_oldest_runtime_compiles_every_script():
    """`feature_version` misses grammar that only a newer release accepts, such as 3.12 f-strings.

    The oldest declared interpreter compiles them, when it is present on this host.
    """
    oldest = catalog.load().runtimes["ltx-2-mlx"].path()  # Python 3.11, the oldest runtime
    if not oldest.exists():
        pytest.skip(f"{oldest} is not on this host")
    package = Path(paths.CAPABILITIES).parent
    files = [*map(str, SCRIPTS), *(str(package / name) for name in IMPORTED_BY_SCRIPTS)]
    source = (
        "import sys\nfor f in sys.argv[1:]: compile(open(f, encoding='utf-8').read(), f, 'exec')"
    )
    done = subprocess.run(
        [str(oldest), "-I", "-c", source, *files], capture_output=True, text=True, timeout=60
    )
    assert done.returncode == 0, done.stderr
