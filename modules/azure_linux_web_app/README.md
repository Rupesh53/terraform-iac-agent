# Azure Linux Web App module

Creates an Azure Linux Web App using an existing resource group and Linux App Service Plan. Enables HTTPS-only access and a system-assigned managed identity.

Inputs: name, location, resource_group_name, app_service_plan_id, https_only.

Outputs: web_app_id, default_hostname, principal_id.
