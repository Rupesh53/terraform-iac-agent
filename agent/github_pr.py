import shutil
import subprocess
import tempfile
from pathlib import Path
from .config import GITHUB_BASE_BRANCH


def _run(command, cwd=None):
    print(">", " ".join(map(str, command)))
    subprocess.run(command, cwd=cwd, check=True)


def create_pr(target: str, generated_dir: Path, base_branch: str = GITHUB_BASE_BRANCH) -> None:
    if not shutil.which("git") or not shutil.which("gh"):
        raise RuntimeError("Both git and GitHub CLI (gh) must be installed and on PATH.")
    with tempfile.TemporaryDirectory(prefix="terraform-agent-") as temp:
        repo_dir = Path(temp) / "repo"
        _run(["gh", "repo", "clone", target, str(repo_dir)])
        branch = "terraform-agent/generated-iac"
        _run(["git", "checkout", "-b", branch], cwd=repo_dir)

        destination = repo_dir / "terraform-agent-generated"
        if destination.exists():
            shutil.rmtree(destination)
        shutil.copytree(generated_dir, destination)

        _run(["git", "add", "terraform-agent-generated"], cwd=repo_dir)
        status = subprocess.run(["git", "status", "--porcelain"], cwd=repo_dir, text=True, capture_output=True, check=True)
        if not status.stdout.strip():
            print("No changes to commit; skipping PR.")
            return
        _run(["git", "-c", "user.name=Terraform IaC Agent", "-c", "user.email=terraform-agent@localhost",
              "commit", "-m", "Add LLM-generated Terraform configuration"], cwd=repo_dir)
        _run(["git", "push", "-u", "origin", branch], cwd=repo_dir)
        _run(["gh", "pr", "create", "--repo", target, "--base", base_branch, "--head", branch,
              "--title", "Add generated Terraform configuration",
              "--body", "Generated locally with Ollama. Terraform fmt/init/validate passed. Please review before merge; no apply was run."], cwd=repo_dir)
