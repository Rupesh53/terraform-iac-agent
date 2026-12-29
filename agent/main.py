import argparse
import sys

from .config import MODULES_DIR, OLLAMA_MODEL
from .generator import generate
from .github_pr import create_pr
from .llm_client import OllamaClient
from .module_discovery import discover_modules
from .validator import validate


def main():
    parser = argparse.ArgumentParser(description="Local Ollama-powered Terraform IaC agent")
    parser.add_argument("--request", required=True, help="Infrastructure request in plain English")
    parser.add_argument("--target", help="GitHub repository, for example Rupesh53/terraform-iac-agent")
    parser.add_argument("--no-pr", action="store_true", help="Generate and validate locally; do not create a GitHub PR")
    args = parser.parse_args()

    print(f"Using Ollama model: {OLLAMA_MODEL}")
    modules = discover_modules(MODULES_DIR)
    print(f"Discovered {len(modules)} local Terraform module(s).")
    output_dir, details = generate(args.request, modules, OllamaClient())
    print(f"LLM summary: {details['summary']}")
    print(f"Generated files: {', '.join(details['files'])}")
    validate(output_dir)
    print("Terraform validation passed.")

    if not args.no_pr:
        if not args.target:
            raise ValueError("--target is required unless --no-pr is used.")
        create_pr(args.target, output_dir)
        print("Pull request workflow completed. Review the PR; nothing was applied.")
    else:
        print(f"Generated configuration is available at: {output_dir.resolve()}")


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
