import json
import re
from pathlib import Path

from .config import GENERATED_DIR, MODULE_SOURCE
from .llm_client import OllamaClient

SYSTEM_PROMPT = """You are a senior Azure Terraform engineer. Return only valid JSON.
Do not use markdown fences. Generate safe, reviewable Terraform only; never run or
suggest terraform apply. Use AzureRM resources unless a supplied local module is
clearly suitable. Never invent module inputs or outputs. Do not hardcode credentials.
"""

USER_PROMPT = r"""Create a complete, internally consistent Terraform configuration for this request.

USER REQUEST:
<<REQUEST>>

LOCAL MODULE CATALOG (use only if clearly applicable):
<<MODULES>>

OPTIONAL MODULE SOURCE:
<<MODULE_SOURCE>>

Return exactly this JSON shape, with all four filenames present and each value a string:
{
  "summary": "one sentence",
  "questions": [],
  "requirements": {},
  "files": {
    "versions.tf": "Terraform HCL",
    "main.tf": "Terraform HCL",
    "variables.tf": "Terraform HCL",
    "outputs.tf": "Terraform HCL"
  }
}

Rules:
- If essential details are genuinely missing, return concise questions and empty files.
- Do not ask for subscription ID; allow Azure CLI authentication.
- For a basic new Azure Linux Web App, create a resource group, Linux App Service
  Plan and Linux Web App unless the user explicitly asks to reuse existing resources.
- Use the requested Azure region. Do not create a VNet unless requested.
- Use a supported Linux runtime and HTTPS-only access.
- Put provider and required_version constraints in versions.tf.
- Put resources/modules in main.tf, every referenced input variable in variables.tf,
  and only valid resource outputs in outputs.tf.
- Prefer a simple development SKU unless the user specified a size.
- Do not include local-exec, remote-exec, provisioners, secrets or credentials.
- Keep the configuration compact. Do not include explanations inside HCL.
"""

EXPECTED_FILES = ("versions.tf", "main.tf", "variables.tf", "outputs.tf")


def _compact_module_catalog(modules: list[dict]) -> list[dict]:
    """Limit prompt size so local models spend less time processing irrelevant code."""
    compact = []
    for module in modules[:20]:
        compact.append({
            "name": module.get("name"),
            "relative_path": module.get("relative_path"),
            "variables": module.get("variables", [])[:40],
            "outputs": module.get("outputs", [])[:40],
            "resources": module.get("resources", [])[:40],
            "interface_excerpt": str(module.get("interface_excerpt", ""))[:1200],
        })
    return compact


def _build_prompt(request: str, modules: list[dict]) -> str:
    # replace() is deliberate: .format() would interpret JSON/HCL braces in the prompt.
    prompt = USER_PROMPT
    prompt = prompt.replace("<<REQUEST>>", request)
    prompt = prompt.replace("<<MODULES>>", json.dumps(_compact_module_catalog(modules), indent=2))
    prompt = prompt.replace("<<MODULE_SOURCE>>", MODULE_SOURCE or "None")
    return prompt


def _extract_files(result: dict) -> dict[str, str]:
    questions = result.get("questions") or []
    if questions:
        raise ValueError(
            "The request needs clarification:\n- " + "\n- ".join(map(str, questions))
        )
    files = result.get("files")
    if not isinstance(files, dict):
        raise ValueError("Ollama response is missing the 'files' object.")

    generated = {}
    for filename in EXPECTED_FILES:
        content = files.get(filename)
        if not isinstance(content, str) or not content.strip():
            raise ValueError(f"Ollama returned empty or missing {filename}.")
        content = content.strip()
        if content.startswith("```"):
            content = re.sub(r"^```(?:hcl|terraform)?\s*|\s*```$", "", content, flags=re.I).strip()
        if content.lower() in {"todo", "terraform hcl", "complete terraform hcl"}:
            raise ValueError(f"Ollama returned placeholder content for {filename}.")
        generated[filename] = content
    return generated


def _check_hcl_safety(files: dict[str, str]) -> None:
    combined = "\n".join(files.values()).lower()
    forbidden = ("local-exec", "remote-exec", "client_secret", "client_secret =")
    found = [token for token in forbidden if token in combined]
    if found:
        raise ValueError(f"Disallowed Terraform content detected: {', '.join(found)}")
    if not re.search(r'\b(resource|module)\s+"', files.get("main.tf", "")):
        raise ValueError("main.tf contains no Terraform resource or module block.")


def generate(request: str, modules: list[dict], client: OllamaClient | None = None) -> tuple[Path, dict]:
    client = client or OllamaClient()
    print("\nGenerating all Terraform files in one Ollama call...")
    print("This may take a few minutes on a CPU-only laptop; please wait for the response.")

    result = client.chat_json(SYSTEM_PROMPT, _build_prompt(request, modules))
    generated = _extract_files(result)
    _check_hcl_safety(generated)

    GENERATED_DIR.mkdir(parents=True, exist_ok=True)
    # Remove only prior .tf files from the generated output directory.
    for old_file in GENERATED_DIR.glob("*.tf"):
        old_file.unlink()
    for filename, content in generated.items():
        (GENERATED_DIR / filename).write_text(content.rstrip() + "\n", encoding="utf-8")

    return GENERATED_DIR, {
        "summary": result.get("summary", "Terraform configuration generated."),
        "files": list(generated.keys()),
        "requirements": result.get("requirements", {}),
    }
