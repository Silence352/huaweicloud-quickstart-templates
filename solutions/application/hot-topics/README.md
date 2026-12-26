# Hot Topics Dashboard

基于华为云 ECS 的轻量热点看板。实例每 5 分钟从 Hacker News 官方 Firebase API 获取 Top Stories，并提供网页、JSON 接口和健康检查。此示例不需要 API 密钥，也不依赖第三方 Python 包。

## 部署

先在目标区域选择可用的 Linux `image_id` 和 ECS `flavor_id`。Terraform 凭证按华为云 provider 的标准配置提供。请使用安全变量文件或环境变量设置密码，不要提交密码或真实凭证。

```bash
cd deploy/minimal
terraform init
terraform fmt -check
terraform validate
terraform plan -var='image_id=YOUR_IMAGE_ID' -var='flavor_id=YOUR_FLAVOR_ID' -var='admin_pass=YOUR_SECURE_PASSWORD'
terraform apply -var='image_id=YOUR_IMAGE_ID' -var='flavor_id=YOUR_FLAVOR_ID' -var='admin_pass=YOUR_SECURE_PASSWORD'
```

用 `terraform output -raw dashboard_url` 打开看板。公网 80 端口默认对所有 IPv4 开放；生产部署应通过 `allowed_cidr` 收窄来源。删除测试资源：`terraform destroy`。

## 快速验证

```bash
python3 -m py_compile userdata/app.py
bash -n userdata/bootstrap.sh
terraform fmt -check -recursive deploy/minimal
terraform init -backend=false -input=false
terraform validate
```

这组检查不创建云资源。真实 ECS 部署需要有效的区域镜像、规格、账号配额和云凭证。
