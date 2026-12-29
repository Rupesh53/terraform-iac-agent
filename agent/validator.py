import shutil
import subprocess
from pathlib import Path


def validate(directory: Path) -> None:
    if not shutil.which("terraform"):
        raise RuntimeError("terraform was not found on PATH.")
    commands = [
        ["terraform", "fmt", "-recursive"],
        ["terraform", "init", "-backend=false", "-input=false"],
        ["terraform", "validate", "-no-color"],
    ]
    for command in commands:
        print("\n>", " ".join(command))
        result = subprocess.run(command, cwd=directory, text=True, capture_output=True)
        if result.stdout:
            print(result.stdout)
        if result.stderr:
            print(result.stderr)
        if result.returncode:
            raise RuntimeError(f"Terraform command failed: {' '.join(command)}")
