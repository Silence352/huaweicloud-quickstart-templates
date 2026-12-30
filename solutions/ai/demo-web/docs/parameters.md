# Parameters

All inputs in [the international RFS template](../intl/demo-web_intl.tf) are strings.

| Parameter | Default | Notes |
| --- | --- | --- |
| `region` | `ap-southeast-3` | Singapore. Verify availability in the target account. |
| `name` | `demo-web` | Resource name prefix. |
| `vpc_cidr` | `192.168.0.0/16` | VPC address range. |
| `subnet_cidr` | `192.168.10.0/24` | Subnet within the VPC. |
| `gateway_ip` | `192.168.10.1` | Gateway address within the subnet. |
| `allowed_cidr` | none | Required. IPv4 CIDR permitted to access the HTTP page. |
| `image_id` | none | Required. Regional Linux image with cloud-init, curl, Bash, flock, cmp and a supported package manager. |
| `flavor_id` | none | Required. Regional ECS flavor ID. |
| `key_pair` | none | Required. Existing key pair name in the selected region. |
| `bootstrap_url` | none | Required. Immutable HTTPS URL with a path prefix followed by `/v1.0.1/intl/userdata/bootstrap.sh` for this release. |
