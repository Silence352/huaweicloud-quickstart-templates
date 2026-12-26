output "dashboard_url" {
  description = "HTTP URL for the hot topics dashboard."
  value       = "http://${huaweicloud_compute_instance.this.public_ip}"
}

output "public_ip" {
  description = "ECS public IPv4 address."
  value       = huaweicloud_compute_instance.this.public_ip
}
