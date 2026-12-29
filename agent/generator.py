import re
from pathlib import Path
from .config import MODULE_SOURCE, GENERATED_DIR


def infer_request(request: str) -> dict:
    match = re.search(r"\b(?:named|name)\s+([a-zA-Z0-9-]+)", request, re.I)
    name = match.group(1).lower() if match else "demo-linux-webapp"
    name = re.sub(r"[^a-z0-9-]", "-", name).strip("-")
    location = (
        "centralindia"
        if "central india" in request.lower() or "centralindia" in request.lower()
        else "eastus"
    )
    return {"name": name, "location": location}


def write_configuration(repo: Path, request: str) -> Path:
    spec = infer_request(request)
    out = repo / GENERATED_DIR
    out.mkdir(parents=True, exist_ok=True)

    (out / "main.tf").write_text(
        f"""module "linux_web_app" {{
  source              = "{MODULE_SOURCE}"
  name                = "{spec["name"]}"
  location            = "{spec["location"]}"
  resource_group_name = var.resource_group_name
  app_service_plan_id = var.app_service_plan_id
  https_only          = true
}}
""",
        encoding="utf-8",
    )
    (out / "variables.tf").write_text(
        """variable "resource_group_name" {
  description = "Existing Azure resource group name."
  type        = string
}

variable "app_service_plan_id" {
  description = "ID of an existing Linux App Service Plan."
  type        = string
}
""",
        encoding="utf-8",
    )
    (out / "outputs.tf").write_text(
        """output "web_app_id" {
  value = module.linux_web_app.web_app_id
}

output "default_hostname" {
  value = module.linux_web_app.default_hostname
}
""",
        encoding="utf-8",
    )
    (out / "README.md").write_text(
        f"""# Generated Terraform

Original request: {request}

Review resource group, App Service Plan, networking, security, tags, diagnostics and cost before applying.
""",
        encoding="utf-8",
    )
    return out
