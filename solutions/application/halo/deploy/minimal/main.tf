terraform {
  required_version = ">= 1.3.0"
  required_providers {
    huaweicloud = {
      source = "huawei.com/provider/huaweicloud"
    }
  }
}

provider "huaweicloud" {
  region = "ap-southeast-3"
}

locals {
  user_data = <<-USERDATA
    #!/bin/bash
    set -Eeuo pipefail
    umask 077
    bootstrap=$(mktemp)
    trap 'rm -f -- "$bootstrap"' EXIT
    if ! printf '%s' '${base64encode(var.bootstrap_url)}' | base64 --decode |
      timeout --kill-after=5s 75s wget --quiet --https-only --timeout=15 --tries=3 \
      --input-file=- --output-document="$bootstrap"; then
      printf '%s\n' '[halo] 下载初始化脚本失败' >&2
      exit 1
    fi
    if ! printf '%s  %s\n' '835bb4ed1e5446a7c8495e1dfb64a08d318feac436b0d2ce4b81df6b2857f265' "$bootstrap" | sha256sum --check --status; then
      printf '%s\n' '[halo] 初始化脚本校验失败' >&2
      exit 1
    fi
    bash "$bootstrap"
  USERDATA
}

resource "huaweicloud_vpc" "halo" {
  name = "${var.name}-vpc"
  cidr = "192.168.0.0/16"
}

resource "huaweicloud_vpc_subnet" "halo" {
  name       = "${var.name}-subnet"
  cidr       = "192.168.10.0/24"
  gateway_ip = "192.168.10.1"
  vpc_id     = huaweicloud_vpc.halo.id
}

resource "huaweicloud_networking_secgroup" "halo" {
  name                 = "${var.name}-sg"
  delete_default_rules = true
}

resource "huaweicloud_networking_secgroup_rule" "ssh" {
  security_group_id = huaweicloud_networking_secgroup.halo.id
  description       = "允许SSH远程连接Linux弹性云服务器。"
  direction         = "ingress"
  ethertype         = "IPv4"
  protocol          = "tcp"
  port_range_min    = 22
  port_range_max    = 22
  remote_ip_prefix  = "119.8.185.245/32"
}

resource "huaweicloud_networking_secgroup_rule" "ipv4_egress" {
  security_group_id = huaweicloud_networking_secgroup.halo.id
  description       = "允许 IPv4 出站访问软件仓库及镜像注册表。"
  direction         = "egress"
  ethertype         = "IPv4"
  remote_ip_prefix  = "0.0.0.0/0"
}

resource "huaweicloud_vpc_eip" "halo" {
  name          = "${var.name}-eip"
  charging_mode = "postPaid"
  publicip {
    type = "5_bgp"
  }
  bandwidth {
    name        = "${var.name}-bandwidth"
    size        = 20
    share_type  = "PER"
    charge_mode = "traffic"
  }
}

resource "huaweicloud_compute_instance" "halo" {
  name                        = var.name
  image_id                    = var.image_id
  flavor_id                   = var.flavor_id
  key_pair                    = var.key_pair
  charging_mode               = "postPaid"
  security_group_ids          = [huaweicloud_networking_secgroup.halo.id]
  system_disk_type            = "GPSSD"
  system_disk_size            = 40
  delete_disks_on_termination = true
  eip_id                      = huaweicloud_vpc_eip.halo.id
  user_data                   = base64encode(local.user_data)

  network {
    uuid = huaweicloud_vpc_subnet.halo.id
  }

  depends_on = [huaweicloud_networking_secgroup_rule.ipv4_egress, huaweicloud_networking_secgroup_rule.ssh]
}
