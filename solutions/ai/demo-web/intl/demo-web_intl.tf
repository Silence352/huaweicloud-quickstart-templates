terraform {
  required_version = ">= 1.3.0"
  required_providers {
    huaweicloud = { source = "huawei.com/provider/huaweicloud", version = "~> 1.70" }
  }
}

variable "region" {
  type    = string
  default = "ap-southeast-3"
}
variable "name" {
  type    = string
  default = "demo-web"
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
  description = "IPv4 CIDR permitted to check the demo page"
}
variable "image_id" {
  type        = string
  description = "Region-specific Linux image with cloud-init and curl"
}
variable "flavor_id" {
  type        = string
  description = "Region-specific ECS flavor ID"
}
variable "key_pair" {
  type        = string
  description = "Existing key pair name in the selected region"
}
variable "bootstrap_url" {
  type        = string
  description = "Version-specific HTTPS URL for intl/userdata/bootstrap.sh"
  validation {
    condition     = can(regex("^https://[a-zA-Z0-9.-]+/[a-zA-Z0-9_./-]+/v[0-9]+[.][0-9]+[.][0-9]+/intl/userdata/bootstrap[.]sh$", var.bootstrap_url))
    error_message = "Provide an immutable version URL for bootstrap.sh."
  }
}

provider "huaweicloud" {
  region = var.region
}
resource "huaweicloud_vpc" "this" {
  name = var.name
  cidr = var.vpc_cidr
}
resource "huaweicloud_vpc_subnet" "this" {
  name       = "${var.name}-subnet"
  cidr       = var.subnet_cidr
  gateway_ip = var.gateway_ip
  vpc_id     = huaweicloud_vpc.this.id
}
resource "huaweicloud_networking_secgroup" "this" {
  name = "${var.name}-sg"
}
resource "huaweicloud_networking_secgroup_rule" "http" {
  direction         = "ingress"
  ethertype         = "IPv4"
  security_group_id = huaweicloud_networking_secgroup.this.id
  protocol          = "tcp"
  port_range_min    = 80
  port_range_max    = 80
  remote_ip_prefix  = var.allowed_cidr
}
resource "huaweicloud_vpc_eip" "this" {
  publicip {
    type = "5_bgp"
  }
  bandwidth {
    name        = "${var.name}-bandwidth"
    size        = 5
    share_type  = "PER"
    charge_mode = "traffic"
  }
}
resource "huaweicloud_compute_instance" "this" {
  name               = var.name
  image_id           = var.image_id
  flavor_id          = var.flavor_id
  key_pair           = var.key_pair
  charging_mode      = "postPaid"
  security_group_ids = [huaweicloud_networking_secgroup.this.id]
  eip_id             = huaweicloud_vpc_eip.this.id
  network {
    uuid = huaweicloud_vpc_subnet.this.id
  }
  user_data = <<-SCRIPT
    #!/usr/bin/env bash
    set -euo pipefail
    curl -fSs --retry 5 '${var.bootstrap_url}' -o /root/quickstart-bootstrap.sh
    bash /root/quickstart-bootstrap.sh
  SCRIPT
}
output "vpc_id" {
  value = huaweicloud_vpc.this.id
}
output "subnet_id" {
  value = huaweicloud_vpc_subnet.this.id
}
output "instance_id" {
  value = huaweicloud_compute_instance.this.id
}
output "page_url" {
  value = "http://${huaweicloud_vpc_eip.this.address}/"
}
