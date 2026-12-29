# Terraform IaC Agent Starter

A small Python-based MVP that turns a plain-English infrastructure request into Terraform configuration, validates the generated files, and opens a GitHub pull request for review.

> **Current scope:** This is a deterministic starter agent, not yet an LLM-powered agent. It uses simple request parsing and a sample Terraform module. It does not run `terraform apply` or deploy Azure resources.

## 1. What the agent does

Example request:

```powershell
python -m agent.main --target Rupesh53/terraform-iac-agent --request "Create an Azure Linux web app named demoapp in Central India"
```

The intended workflow is:

1. Read the infrastructure request.
2. Interpret the supported inputs (for this starter, the app name and a small set of location values).
3. Generate Terraform root configuration that calls the sample Azure Linux Web App module.
4. Run Terraform formatting, initialization, and validation.
5. Clone the target GitHub repository and create a feature branch.
6. Copy the generated Terraform files into the target repository.
7. Commit and push the feature branch.
8. Open a pull request against the configured base branch (currently `master` in this setup).

A human must review the pull request and run an approved plan. The agent does not apply infrastructure.

## 2. Project structure

```text
terraform-iac-agent-starter/
├── agent/
│   ├── __init__.py
│   ├── config.py
│   ├── generator.py
│   ├── github_pr.py
│   ├── main.py
│   └── validator.py
├── modules/
│   └── azure_linux_web_app/
│       ├── versions.tf
│       ├── variables.tf
│       ├── main.tf
│       ├── outputs.tf
│       └── README.md
├── terraform-agent-generated/   # created when the agent generates files
├── requirements.txt
└── README.md
```

## 3. What each Python file does

### `agent/main.py` — workflow entry point / orchestrator

This is the file Python executes when you run `python -m agent.main`.

Its responsibilities are to:

- Read the command-line arguments, including the GitHub target repository and the natural-language request.
- Pass the request to the generator.
- Ask the validator to check the generated Terraform.
- Pass the validated output and repository details to the GitHub PR workflow.
- Coordinate the steps and report failures.

Think of `main.py` as the conductor. It coordinates the other modules; it should not contain all the Terraform-generation or GitHub implementation details itself.

### `agent/config.py` — configuration and shared settings

This file keeps project settings and reusable values in one place, rather than scattering them across the codebase.

Depending on the current starter version, these settings include the generated-output directory, module location/reference, and GitHub/branch-related defaults.

When changing a setting such as the module source or generated directory, check this file first. The GitHub base branch may also be specified directly in `github_pr.py` in the current starter; keep the configured value consistent with your repository's default branch (`master` here).

### `agent/generator.py` — turns the request into Terraform files

This module contains the starter's request interpretation and Terraform generation logic.

For the example request, it extracts values such as:

- Application name: `demoapp`
- Azure region: Central India

It then writes the Terraform root files into the generated-output directory. These files call the reusable module under `modules/azure_linux_web_app`.

Important limitation: the current implementation uses basic deterministic parsing. It is not yet using an LLM, does not understand arbitrary infrastructure requests, and does not dynamically discover every module in the repository. Unsupported or missing request details need to be handled explicitly before using this for broader requests.

### `agent/validator.py` — Terraform quality gate

This module checks that Terraform is available and invokes the Terraform CLI against the generated configuration.

The validation stage is intended to run:

- `terraform fmt` to format Terraform files.
- `terraform init -backend=false` to initialize providers/modules without configuring a remote backend.
- `terraform validate` to check the configuration structure and arguments.

If Terraform is not installed or cannot be found on `PATH`, this module raises an error. Validation does not prove that a deployment will succeed, and it does not replace `terraform plan`, security checks, policy checks, or human review.

### `agent/github_pr.py` — GitHub branch, commit, push, and pull request

This module handles the GitHub repository workflow using the GitHub CLI (`gh`) and Git.

Its responsibilities include:

- Clone or prepare the target repository.
- Create a uniquely named feature branch.
- Copy the generated Terraform configuration into the target repository.
- Stage and commit the changes.
- Push the branch to GitHub.
- Run `gh pr create` to open a pull request against the configured base branch.

GitHub CLI must be installed and authenticated (`gh auth login`). Your account must have permission to push branches and create pull requests in the target repository.

**Default branch note:** this project was configured for a repository whose default branch is `master`. If your repository uses `main`, change the `--base` value in `agent/github_pr.py` accordingly.

## 4. What the Terraform module contains

`modules/azure_linux_web_app/` is the reusable sample module called by the generated root configuration.

- `versions.tf`: Terraform and provider version requirements.
- `variables.tf`: inputs the module expects, such as resource group, App Service Plan, and application name.
- `main.tf`: Azure resources and settings for the Linux Web App.
- `outputs.tf`: values exposed after the module is used.
- `README.md`: module-specific usage notes.

The sample expects prerequisite Azure resources/values to be supplied as module inputs. Review the module code and generated variables before planning or deploying. Creating an Azure Web App can incur charges if applied.

## 5. Prerequisites

Install and verify:

```powershell
python --version
git --version
gh --version
terraform version
```

Authenticate GitHub CLI:

```powershell
gh auth login
gh auth status
```

The GitHub account must have access to the target repository.

## 6. Run locally on Windows

From the project root:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt

python -m agent.main --target Rupesh53/terraform-iac-agent --request "Create an Azure Linux web app named demoapp in Central India"
```

If the virtual environment is already active, do not create it again. If a command is not recognized, confirm the executable's directory is on `PATH`, then open a new terminal.

## 7. Output and pull request review

The generator writes files under `terraform-agent-generated/`. The GitHub workflow copies those files into the target repository on a feature branch and opens a pull request.

Before merging:

1. Inspect every generated Terraform file.
2. Confirm module source and version/tag are correct and accessible.
3. Confirm Azure subscription, resource group, App Service Plan, region, naming, and policy requirements.
4. Run an approved `terraform plan` in the appropriate environment.
5. Review cost, security, identity, networking, and compliance impact.
6. Merge only after required reviews and checks pass.

No `terraform apply` is performed by this agent.

## 8. Current limitations and next improvements

This is a learning/MVP implementation. Before treating it as a production agent, consider adding:

- Real module discovery from repository metadata and Terraform module interfaces.
- Schema-aware parsing of module variables and outputs.
- LLM-based intent interpretation with structured, validated output.
- Approved model access through your organization's AI platform.
- Input validation, policy-as-code, secrets handling, and audit logging.
- `terraform plan` in a controlled pipeline with approval gates.
- Unit tests and integration tests for generation, validation, and GitHub operations.
- Configurable base branch, module version, target path, and environment.
- Idempotency and safe handling of existing branches or pull requests.

The central platform team should normally own shared enterprise capabilities such as model hosting, identity, secrets, guardrails, and approved execution infrastructure. The infrastructure/domain team can own the Terraform-specific module catalogue, request-to-module mapping, validation rules, and integration with its repository workflow.
