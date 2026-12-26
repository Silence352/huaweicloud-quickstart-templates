# Parameters

| Variable | Required | Default | Description |
| --- | --- | --- | --- |
| `region` | No | `ap-southeast-3` | Huawei Cloud region. |
| `name` | No | `hot-topics` | Prefix for ECS and network resource names. |
| `vpc_cidr` | No | `192.168.0.0/16` | VPC address range. |
| `subnet_cidr` | No | `192.168.10.0/24` | Subnet address range. |
| `gateway_ip` | No | `192.168.10.1` | Subnet gateway address. |
| `allowed_cidr` | No | `0.0.0.0/0` | Source CIDR permitted to access HTTP/80. Restrict for production. |
| `image_id` | Yes | — | Linux image ID available in the selected region. |
| `flavor_id` | Yes | — | ECS flavor available in the selected region. |
| `admin_pass` | Yes | — | ECS administrator password; provide securely. |
