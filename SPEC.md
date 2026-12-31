# Quickstart 方案交付约定

## 文件布局

```text
solutions/ai/demo-web/
  manifest.yaml
  README.md
  CHANGELOG.md
  architecture.md
  docs/
  intl/
    demo-web_intl.tf
    userdata/bootstrap.sh
```

一级场景和方案目录名分别对应 `spec.category` 与 `metadata.id`。站点按需创建。国际站使用 `intl/<简称>_intl.tf`，中国站使用 `china/<简称>.tf`。站点内通过参数适配不同区域。每个站点在 `spec.variants` 中登记一次，其 `assets` 必须精确列出该站点的全部公开文件。测试配置、日志、凭据和状态文件不得放入站点。

## 变更与版本

PR 以目标分支和候选提交的合并基点为准，push 比较前后提交。移动文件时同时检查新旧路径。变更共享模块时检查在 `spec.modules` 里声明该模块的方案。工具、Schema 或无法归属的改动触发全库静态检查。文档变化需要检查引用，部署内容不变时无需重新部署或更新 latest。

版本取自 `metadata.version`，独立于软件版本。首次发布为 1.0.0。按修复、兼容增强和不兼容变化分别递增补丁号、次版本号或主版本号。同一 PR 的返修始终相对同一基准定版。

## 验证和发布

正式 HCL 使用 [RFS 支持的 Provider 地址](https://support.huaweicloud.com/intl/zh-cn/tr-aos/rf_05_0008.html) `huawei.com/provider/huaweicloud`。`.ci/providers` 仅负责获取已锁定的 Terraform Registry 软件包。离线检查为这个包创建对应的本地镜像路径，并在临时锁文件中同步地址，保留版本和哈希。校验使用原始 HCL。RFS 实际使用的 Provider 版本由云端在模板约束内选择。

GitHub Actions 执行仓库检查，不接触云凭据。受控云测在独立环境执行。使用按需资源，单次测试最多 60 分钟，结束后立即清理。验证资源、初始化和期望页面后，记录提交、区域、文件清单、内容摘要与清理结果，等待人工审核。

测试和发布共用一个桶，使用 `solutions/<id>/v<version>/<站点>/<文件>`。仅清单内的文件公开可读，写权限仅授予指定身份。保留历史版本。合入 main 后，n8n 根据签名 Webhook 核对实际合并内容和测试证据，使用桶内复制维护 `solutions/<id>/latest/`。不得从未验证目录发布，也不得覆盖历史版本。多文件复制期间可能短暂混用新旧内容，因此脚本引用需固定到正式版本路径。
