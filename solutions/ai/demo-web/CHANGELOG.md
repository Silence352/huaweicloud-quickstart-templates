# Changelog

## 1.0.1 - 2026-12-30

- 首次适配持续集成，将 deploy/minimal 下的多文件模板迁移至 intl/demo-web_intl.tf，按国际站目录组织 UserData，并同步清单入口。
- 修正华为云 Provider 地址和安全组资源类型，新增 EIP 与页面地址输出，使用已有密钥对和版本化 HTTPS 脚本。
- 在首页欢迎语下方新增唯一的 `Quickstart-L3-Ready` 标识，更新 README 并将方案显示名统一为 demo-web。
- 修正参数表，复用已启动的页面服务，并在报告完成前检查本机 HTTP 响应。

## 1.0.0 - 2026-12-25

- Initial repository skeleton example.
