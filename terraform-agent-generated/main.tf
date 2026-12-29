module "linux_web_app" {
  source              = "git::https://github.com/Rupesh53/terraform-iac-agent.git//modules/azure_linux_web_app?ref=v0.1.0"
  name                = "demoapp"
  location            = "centralindia"
  resource_group_name = var.resource_group_name
  app_service_plan_id = var.app_service_plan_id
  https_only          = true
}
