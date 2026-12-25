variable "region" { type = string, default = "ap-southeast-3" }
variable "name" { type = string, default = "demo-web" }
variable "vpc_cidr" { type = string, default = "192.168.0.0/16" }
variable "subnet_cidr" { type = string, default = "192.168.10.0/24" }
variable "gateway_ip" { type = string, default = "192.168.10.1" }
variable "allowed_cidr" { type = string, default = "0.0.0.0/0" }
variable "image_id" { type = string, description = "Region-specific image ID." }
variable "flavor_id" { type = string, description = "Region-specific ECS flavor ID." }
variable "admin_pass" { type = string, sensitive = true, description = "Use a secret manager in real deployments." }
