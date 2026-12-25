# Parameters

| Parameter | Default | Notes |
| --- | --- | --- |
| `region` | `ap-southeast-3` | Verify availability in the target account. |
| `image_id` | none | Required; region-specific. |
| `flavor_id` | none | Required; region-specific. |
| `admin_pass` | none | Sensitive; never commit a value. |
| `allowed_cidr` | `0.0.0.0/0` | Tighten before production use. |
