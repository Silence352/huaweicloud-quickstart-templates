# Contributing

1. 从 `scaffolds/single-ecs` 复制新方案并补齐 Manifest、HCL、UserData、文档。
2. 不提交凭据、私钥、长期 token、真实租户 ID 或敏感数据。
3. 用 `python -m pip install -r requirements.txt` 安装依赖，然后运行 `python tools/validate.py` 和 `python -m unittest discover -s tests -v`。
4. 初始状态用 `draft`；完成受控验证和维护者审批后才可改为 `published`。
5. 真实部署测试不应在普通 PR 中自动触发。
