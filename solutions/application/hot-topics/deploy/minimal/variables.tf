variable "region" {
  type    = string
  default = "ap-southeast-3"
}

variable "name" {
  type    = string
  default = "hot-topics"
}

variable "vpc_cidr" {
  type    = string
  default = "192.168.0.0/16"
}

variable "subnet_cidr" {
  type    = string
  default = "192.168.10.0/24"
}

variable "gateway_ip" {
  type    = string
  default = "192.168.10.1"
}

variable "allowed_cidr" {
  type        = string
  description = "CIDR allowed to access the dashboard over HTTP; restrict this in production."
  default     = "0.0.0.0/0"
}

variable "image_id" {
  type        = string
  description = "Region-specific Linux image ID."
}

variable "flavor_id" {
  type        = string
  description = "Region-specific ECS flavor ID."
}

variable "admin_pass" {
  type        = string
  sensitive   = true
  description = "ECS administrator password; supply through a secure variable source."
}
