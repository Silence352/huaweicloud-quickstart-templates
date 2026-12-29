variable "name" {
  type        = string
  description = "方案资源的名称前缀。使用 1 至 32 个小写字母、数字或连字符，以字母开头且不以连字符结尾。默认为 halo。"
  default     = "halo"
  nullable    = false

  validation {
    condition     = can(regex("^[a-z]([a-z0-9-]{0,30}[a-z0-9])?$", var.name))
    error_message = "资源名称前缀必须符合小写字母、数字和连字符规则。"
  }
}

variable "image_id" {
  type        = string
  description = "新加坡区域内启用 cloud-init 的 Ubuntu 24.04 x86_64 公共镜像 ID。"
  nullable    = false

  validation {
    condition     = can(regex("^[0-9a-fA-F]{8}(-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}$", var.image_id))
    error_message = "请输入已核实的 Ubuntu 公共镜像 UUID。"
  }
}

variable "flavor_id" {
  type        = string
  description = "新加坡可用的按需 x86_64 ECS 规格 ID。建议至少 2 vCPU 和 4 GiB 内存。"
  nullable    = false

  validation {
    condition     = can(regex("^[a-zA-Z0-9][a-zA-Z0-9._-]{0,63}$", var.flavor_id))
    error_message = "请输入已核实的 ECS 规格 ID。"
  }
}

variable "key_pair" {
  type        = string
  description = "新加坡项目中已有的 ECS SSH 密钥对名称。"
  nullable    = false

  validation {
    condition     = can(regex("^[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}$", var.key_pair))
    error_message = "请输入已有的 ECS 密钥对名称。"
  }
}

variable "bootstrap_url" {
  type        = string
  description = "与模板校验值对应的 Halo 初始化脚本 HTTPS 地址。"
  sensitive   = true
  nullable    = false
  default     = "{{userdata_url}}"

  validation {
    condition     = can(regex("^https://[^[:space:]]+$", var.bootstrap_url))
    error_message = "请传入已授权的 HTTPS 初始化脚本地址。"
  }
}
