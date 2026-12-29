import shutil
import subprocess
from pathlib import Path


def validate(path: Path):
    terraform = shutil.which("terraform")
    if not terraform:
        raise RuntimeError("Terraform CLI not found. Install Terraform before running.")
    for command in ([terraform, "fmt", "-recursive"],
                    [terraform, "init", "-backend=false", "-input=false"],
                    [terraform, "validate", "-no-color"]):
        result = subprocess.run(command, cwd=path, text=True, capture_output=True)
        if result.returncode:
            raise RuntimeError(result.stdout + result.stderr)
    print("Terraform fmt, init and validate passed.")
