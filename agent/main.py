import argparse
import re
import subprocess
import tempfile
import uuid
from pathlib import Path

from .generator import write_configuration
from .validator import validate
from .github_pr import create_pr


def main():
    parser = argparse.ArgumentParser(description="Terraform IaC GitHub PR agent")
    parser.add_argument("--target", default="Rupesh53/terraform-iac-agent")
    parser.add_argument("--request", required=True)
    args = parser.parse_args()

    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", args.target):
        parser.error("--target must be OWNER/REPO")

    with tempfile.TemporaryDirectory(prefix="terraform-agent-") as tmp:
        repo = Path(tmp) / "repo"
        subprocess.run(["gh", "auth", "status"], check=True)
        subprocess.run(["gh", "repo", "clone", args.target, str(repo)], check=True)

        generated = write_configuration(repo, args.request)
        validate(generated)

        slug = re.sub(r"[^a-z0-9-]", "-", args.request.lower())[:24].strip("-")
        branch = f"terraform-agent/{slug}-{uuid.uuid4().hex[:6]}"
        url = create_pr(args.target, branch, args.request, repo)
        print("Pull Request:", url)


if __name__ == "__main__":
    main()
