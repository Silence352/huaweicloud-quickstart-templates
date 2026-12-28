# Huawei Cloud Quickstart Templates SPEC

## 1. 目标与非目标

目标：Monorepo 管理多个方案；Manifest 统一元数据；Schema、静态检查、单元测试、可重复打包；生成官网 `catalog.json`；预留 OBS、RFS URL 候选构建和 Grape 接口。

非目标：不创建/修改/销毁真实云资源；不把未经验证的 RFS 控制台 URL 拼接方式当作官方稳定 API；不在默认 Actions 中部署付费资源；不把静态官网当生产 CMS。

## 2. 方案结构

```text
solutions/<category>/<id>/
├── manifest.yaml
├── README.md / CHANGELOG.md
├── deploy/<variant>/*.tf
├── userdata/*.sh
└── docs/{architecture,parameters,testing}.md
```

Manifest 的 `spec.defaultSite` 接受 `international` 和 `china`。省略时，Catalog 使用 `international`。验证站点字段只确认 Manifest 格式。

## 3. RFS URL 候选规则

中国站：`https://console.huaweicloud.com/rf/`；国际站：`https://console-intl.huaweicloud.com/rf/`。国际站默认 `ap-southeast-3` / `zh-cn`。站点切换不能自动填充模板和堆栈字段；参数和 hash 内参数均标准 URL 编码；参数不完整也保留空参数名并返回缺失字段；未知主机或无效格式不视为可解析。构建不保存页面字段、不调用部署接口。

## 4. OBS 发布

建议路径：`<prefix>/solutions/<id>/<version>/deploy/<variant>.zip`、`manifest.yaml`、`catalog/<version>/catalog.json`。先上传和验证全部版本资产，最后更新 catalog。工具默认 dry-run，真实上传必须受控显式启用。

## 5. 流水线

`validate.yml` 做 schema/manifest、脚本、目录和单元测试；`integration-test.yml` 只做本地契约测试；`release.yml` 通过手动确认后打包和调用 OBS 命令模板。真实云验证需要另行审批、预算、超时、健康检查和清理策略。

## 6. Grape

`grape/contracts` 描述候选生成请求和验证报告。Grape 可以生成分支、PR 和证据，但不能持有隐式发布权限或绕过 GitHub 评审。
