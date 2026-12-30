# Contributing

1. 从 `scaffolds/single-ecs` 复制新方案并补齐 Manifest、HCL、UserData、文档。
2. 不提交凭据、私钥、长期 token、真实租户 ID 或敏感数据。
3. 运行 `python tools/validate.py` 和 `python -m unittest discover -s tests -v`。
4. 初始状态用 `draft`；完成受控验证和维护者审批后才可改为 `published`。
5. 真实部署测试不应在普通 PR 中自动触发。

## Quickstart 交付

以 `solutions/ai/demo-web` 的布局为准。维护站点目录 intl 或 china，每个站点交付单个 HCL 模板和按需提供的 userdata。分类和英文名分别与 spec.category 和 metadata.id 对应。清单 variants 的 id 为站点目录，assets 只列出允许公开的文件。共享模块依赖在 spec.modules 中按模块名登记。新建方案默认 1.0.0，此后按兼容性递增版本号。
