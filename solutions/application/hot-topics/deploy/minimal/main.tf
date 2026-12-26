terraform {
  required_version = ">= 1.3.0"
  required_providers {
    huaweicloud = {
      source  = "huaweicloud/huaweicloud"
      version = "~> 1.70"
    }
  }
}

provider "huaweicloud" {
  region = var.region
}

resource "huaweicloud_vpc" "this" {
  name = "${var.name}-vpc"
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
  security_group_id = huaweicloud_networking_secgroup.this.id
  ethertype         = "IPv4"
  protocol          = "tcp"
  ports             = "80"
  remote_ip_prefix  = var.allowed_cidr
}

resource "huaweicloud_compute_instance" "this" {
  name          = var.name
  image_id      = var.image_id
  flavor_id     = var.flavor_id
  admin_pass    = var.admin_pass
  charging_mode = "postPaid"
  eip_type      = "5_bgp"
  bandwidth {
    share_type  = "PER"
    size        = 5
    charge_mode = "traffic"
  }
  security_group_ids = [huaweicloud_networking_secgroup.this.id]
  network {
    uuid = huaweicloud_vpc_subnet.this.id
  }
  user_data = base64encode(templatefile("${path.module}/../../userdata/bootstrap.sh", {
    app_base64 = base64encode(file("${path.module}/../../userdata/app.py"))
  }))
}
