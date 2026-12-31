# International RFS parameters (1.0.1)

## 1. Inputs

All inputs in [the international RFS template](../intl/demo-web_intl.tf) are strings.

| Parameter | Default | Notes |
| --- | --- | --- |
| `region` | `ap-southeast-3` | Singapore. Verify availability in the target account. |
| `name` | `demo-web` | Resource name prefix. |
| `vpc_cidr` | `192.168.0.0/16` | VPC address range. |
| `subnet_cidr` | `192.168.10.0/24` | Subnet within the VPC. |
| `gateway_ip` | `192.168.10.1` | Gateway address within the subnet. |
| `allowed_cidr` | none | Required. Only the test client's public IPv4 egress address with a /32 prefix. |
| `image_id` | none | Required. Ubuntu 22.04 server 64bit image with cloud-init, curl, Bash, flock, cmp and a supported package manager. |
| `flavor_id` | none | Required. Use `s7n.medium.2` (1 vCPU, 2 GB) in Singapore. |
| `key_pair` | none | Required. Existing key pair name in the selected region. |
| `bootstrap_url` | none | Required. Use the exact approved HTTPS release URL ending in `/solutions/demo-web/v1.0.1/intl/userdata/bootstrap.sh`. |

## 2. Fixed settings

| Resource | Setting |
| --- | --- |
| ECS | One on-demand instance (`postPaid`). The template omits system disk size and type. |
| EIP | `5_bgp`, dedicated bandwidth (`PER`), 5 Mbit/s, traffic billing. |
| UserData | Bash downloads the script with curl and up to five retries. The script installs Python 3, serves `/opt/quickstart-demo` and compares the local HTTP response with the generated page. |

## 3. Inbound access

The only explicit ingress rule permits IPv4 TCP/80 from `allowed_cidr`. The template passes this string through unchanged. Before deployment, reject any value other than the verified test egress IPv4 address followed by `/32`. No SSH rule is needed.

## 4. Site and release checks

Use the international template in Singapore. Keep the network defaults unless the subnet and gateway have been checked together. The URL validation checks syntax only. The controlled workflow must match the full URL against the approved release, verify the script contents and confirm reachability from the instance before relying on initialization.

## 5. Stack outputs

Open `page_url` from the allowed source to check the HTTP root. Use `instance_id`, `subnet_id` and `vpc_id` to identify the created resources during cleanup. See the [test procedure](testing.md) for the full inventory.

## 6. Changes since 1.0.0

| Area | 1.0.0 | 1.0.1 |
| --- | --- | --- |
| Entry point | Multiple files under `deploy/minimal` | Single `intl/demo-web_intl.tf` |
| Initialization | Local script embedded via filebase64 | Versioned HTTPS download via `bootstrap_url` |
| Access | `admin_pass` | Existing `key_pair` |
| Network | VPC security group resource types, no EIP resource | Networking security group resource types and a dedicated EIP |

The test creates a fresh stack. In-place migration of an existing stack has not been verified.
