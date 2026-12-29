output "instance_id" {
  value       = huaweicloud_compute_instance.halo.id
  description = "Halo ECS 的 ID，用于核对实例及清理结果。"
}

output "ssh_address" {
  value       = huaweicloud_vpc_eip.halo.address
  description = "通过 SSH 隧道访问 Halo 时使用的弹性公网 IP。"
}
