# Ollama-powered Terraform IaC Agent

This is a local-learning MVP. Ollama interprets an infrastructure request and drafts Terraform root-module files. Python discovers local module interfaces, validates model output, runs Terraform checks, and optionally opens a GitHub PR.

## Requirements
- Python 3.10+
- Ollama installed and running
- A model pulled locally (example: `ollama pull llama3.1`)
- Terraform CLI on PATH
- Git and GitHub CLI (`gh`) for PR mode

## Setup (Windows PowerShell)
```powershell
cd path\to\terraform-iac-agent-ollama
python -m venv .venv
.\.venv\Scripts\Activate.ps1
Copy-Item .env.example .env
ollama pull llama3.1
ollama list
```
The project uses Python standard-library HTTP calls, so `requirements.txt` is empty. Environment variables are read from the process environment; set them in PowerShell if you want to override defaults:
```powershell
$env:OLLAMA_MODEL = "llama3.1"
$env:OLLAMA_BASE_URL = "http://localhost:11434"
```

## Run safely first (no GitHub PR)
```powershell
python -m agent.main --no-pr --request "Create an Azure Linux web app named demoapp in Central India"
```
Inspect `terraform-agent-generated` before proceeding.

## Optional PR mode
Authenticate first:
```powershell
gh auth login
gh auth status
python -m agent.main --target Rupesh53/terraform-iac-agent --request "Create an Azure Linux web app named demoapp in Central India"
```
The PR base branch defaults to `master`; override with `GITHUB_BASE_BRANCH` if required.

## How the flow works
1. `module_discovery.py` reads local module folders, README excerpts, variables and outputs.
2. `llm_client.py` calls Ollama's local `/api/chat` endpoint and requests JSON.
3. `generator.py` checks returned filenames and basic safety restrictions before writing files.
4. `validator.py` runs `terraform fmt`, `terraform init -backend=false`, and `terraform validate`.
5. `github_pr.py` optionally creates a feature branch and PR.

## Important limitations
- The LLM can still generate incorrect or insecure Terraform. Always inspect output.
- Module discovery is intentionally basic (regex-based); it is not a full HCL parser.
- `terraform validate` does not prove that a plan is safe or deployable.
- No `terraform plan` or `terraform apply` is run by this MVP.
- Do not connect this directly to a production subscription. Add approved policy-as-code, security scanning, tests, state/backend design, audit logging, secrets controls and human approval first.
- For your first test, use `--no-pr`. Only enable PR mode after inspecting generated files.
