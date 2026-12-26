# Testing

The repository validation, unit tests, Python byte-compilation, shell syntax check, Terraform formatting, and `terraform validate` run without creating cloud resources. Terraform provider initialization requires access to the provider registry. A real `terraform plan` additionally requires valid region-specific ECS image and flavor IDs plus Huawei Cloud credentials. `terraform apply` creates billable resources and is not part of the default test suite.
