variable "resource_group_name" {
  description = "Existing Azure resource group name."
  type        = string
}

variable "app_service_plan_id" {
  description = "ID of an existing Linux App Service Plan."
  type        = string
}
