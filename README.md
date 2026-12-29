# Terraform IaC Agent MVP

Agent and target repository: `Rupesh53/terraform-iac-agent`.

This MVP generates a sample Azure Linux Web App root module, validates it with Terraform, creates a feature branch in the same repository, pushes it and opens a PR to `main`. It never runs `terraform apply`.

## Setup

1. Create an empty GitHub repository `Rupesh53/terraform-iac-agent` if it does not exist.
2. Put these files in that repository and push them to `main`.
3. Create and push the module tag: `git tag v0.1.0 && git push origin v0.1.0`.
4. Install Python 3.10+, Git, Terraform CLI and GitHub CLI.
5. Authenticate: `gh auth login`.
6. Install dependencies: `pip install -r requirements.txt`.
7. Run: `python -m agent.main --target Rupesh53/terraform-iac-agent --request "Create an Azure Linux web app named demoapp in Central India"`.

The generated configuration references the module in this same repo using a Git source URL. GitHub CLI credentials are used; do not put tokens in source code. Review the PR and run an approved plan before applying. The sample creates billable Azure resources if applied.
