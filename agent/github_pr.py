import subprocess


def run(args, cwd=None):
    return subprocess.run(args, cwd=cwd, text=True, capture_output=True, check=True)


def create_pr(repo: str, branch: str, request: str, cwd):
    run(["gh", "auth", "status"], cwd=cwd)
    run(["git", "checkout", "-b", branch], cwd=cwd)
    run(["git", "add", "terraform-agent-generated"], cwd=cwd)
    status = run(["git", "status", "--porcelain"], cwd=cwd).stdout.strip()
    if not status:
        raise RuntimeError("No generated changes; refusing to create an empty PR.")
    run(["git", "commit", "-m", "chore(terraform): generate infrastructure configuration"], cwd=cwd)
    run(["git", "push", "-u", "origin", branch], cwd=cwd)
    body = ("## Generated Terraform\\n\\n" + request +
            "\\n\\n## Review\\n- Review generated module inputs and outputs.\\n"
            "- Run an approved Terraform plan.\\n- No terraform apply was run by this agent.")
    result = run(["gh", "pr", "create", "--repo", repo, "--base", "main",
                  "--head", branch, "--title", "Terraform IaC Agent generated configuration",
                  "--body", body], cwd=cwd)
    return result.stdout.strip()
