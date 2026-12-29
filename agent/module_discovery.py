import re
from pathlib import Path

SKIP_DIRS = {
    ".git", ".terraform", ".venv", "venv", "__pycache__",
    "terraform-agent-generated", "node_modules",
}


def _read_text(path: Path, limit: int = 16000) -> str:
    try:
        return path.read_text(encoding="utf-8", errors="replace")[:limit]
    except OSError:
        return ""


def _blocks(source: str, kind: str) -> list[str]:
    # Lightweight interface extraction, not a full HCL parser.
    pattern = rf'{kind}\s+"([^"]+)"'
    return re.findall(pattern, source)


def discover_modules(modules_dir: Path) -> list[dict]:
    root = Path(modules_dir).expanduser()

    if not root.exists():
        print(f"Module directory does not exist: {root}")
        return []

    module_dirs = []
    for tf_file in root.rglob("*.tf"):
        if any(part in SKIP_DIRS for part in tf_file.parts):
            continue
        module_dirs.append(tf_file.parent)

    unique_dirs = sorted(set(module_dirs))
    modules = []

    for directory in unique_dirs:
        tf_files = sorted(directory.glob("*.tf"))
        if not tf_files:
            continue

        combined = "\n\n".join(_read_text(p, 12000) for p in tf_files)
        variables = _blocks(combined, "variable")
        outputs = _blocks(combined, "output")
        resources = re.findall(
            r'resource\s+"([^"]+)"\s+"([^"]+)"',
            combined,
        )
        modules.append({
            "name": directory.name,
            "path": str(directory.resolve()),
            "relative_path": str(directory.relative_to(root)),
            "terraform_files": [p.name for p in tf_files],
            "variables": variables,
            "outputs": outputs,
            "resources": [
                {"type": resource_type, "name": resource_name}
                for resource_type, resource_name in resources
            ],
            "interface_excerpt": combined[:14000],
        })

    return modules
