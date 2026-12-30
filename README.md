# Huawei Cloud Quickstart Templates

每个华为云方案在 `solutions/<一级场景>/<方案英文名>/` 维护自己的 README、架构、版本和交付清单。默认使用国际站新加坡。首个示例为 [demo-web](solutions/ai/demo-web/README.md)，其真实云测仍待执行。

## 本地检查

```bash
python3 -m pip install -r requirements.txt
python3 tools/validate.py
python3 tools/validate.py --solution solutions/ai/demo-web --fmt
python3 tools/affected.py --base "$(git rev-parse main)"
python3 -m unittest discover -s tests -v
```

格式检查使用 Terraform 1.11.4。需要验证 Provider 时先创建受控镜像，再执行离线检查。下面的命令只下载已锁定的 Provider，没有部署步骤。

```bash
mirror="$(mktemp -d)"
terraform -chdir=.ci/providers providers mirror "$mirror"
python3 tools/affected.py --base "$(git rev-parse main)" --provider-mirror "$mirror"
```

## 交付

每个站点只有一个正式 HCL 模板，脚本放在同站点的 `userdata/` 内。执行 `python3 tools/package.py --solution solutions/ai/demo-web` 可查看允许公开的原始文件和校验值。

GitHub Actions 检查变更范围、清单、HCL、脚本和测试。真实云测、清理、人工审核后合并和 OBS 发布由外部 n8n 流程管理。站点和版本规则见 [SPEC.md](SPEC.md)。历史官网原型和 Grape 工具不参与这条流水线。

本仓库尚未指定复用许可证。
