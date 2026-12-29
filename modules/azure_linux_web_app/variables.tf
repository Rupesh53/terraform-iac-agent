variable "name" {
  description = "Name of the Azure Linux Web App."
  type        = string
}

variable "location" {
  description = "Azure region."
  type        = string
}

variable "resource_group_name" {
  description = "Existing resource group name."
  type        = string
}

variable "app_service_plan_id" {
  description = "ID of an existing Linux App Service Plan."
  type        = string
}

variable "https_only" {
  description = "Enforce HTTPS-only access."
  type        = bool
  default     = true
}
