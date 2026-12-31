# 演示网站（demo-web）

一级场景 `ai`，国际站新加坡（`ap-southeast-3`）。这是单台 ECS 静态网页示例。首页保留 **Huawei Cloud Quickstart Demo** 标题，并在欢迎文字中显示一次 `Quickstart-L3-Ready`。该标识是静态文本，仅用于核对页面内容。尚未云测。

## 本地验收

在本目录运行以下命令。它们只检查脚本语法和内嵌首页，不执行安装或部署。两项检查均应返回 0。

```bash
bash -n intl/userdata/bootstrap.sh
sed -n "/<<'HTML'$/,/^HTML$/p" intl/userdata/bootstrap.sh |
  awk '/<h1>Huawei Cloud Quickstart Demo<\/h1>/ { title=1 }
       { count += gsub(/Quickstart-L3-Ready/, "&") }
       END { exit !(title && count == 1) }'
```

## 受控部署与验收

本次首次接入持续集成，交付版本从 1.0.0 升至 **1.0.1**，将部署入口迁移到单文件 [RFS 模板](intl/demo-web_intl.tf)，并更新 [UserData 脚本](intl/userdata/bootstrap.sh) 和首页验收标识。详见[清单](manifest.yaml)和[参数表](docs/parameters.md)。

1. 由受控流程提供 Ubuntu 22.04 server 64bit 镜像 ID、规格 `s7n.medium.2` 和已有密钥对名称。`allowed_cidr` 仅填测试端公网 IPv4 出口的 `/32`。将 `bootstrap_url` 固定为本次发布的 HTTPS 地址，路径为 `/solutions/demo-web/v1.0.1/intl/userdata/bootstrap.sh`。
2. 部署后从该出口打开栈输出 `page_url`。根路径须返回 HTTP 200，页面可见标题 **Huawei Cloud Quickstart Demo**，正文中 `Quickstart-L3-Ready` 恰好出现一次。无需登录 ECS 或通过 SSH 读取日志。
3. 无论成功或失败，立即删除本次测试栈，在单次测试开始后 60 分钟内完成[资源回收核查](architecture.md#9-验收计划)。保留已有密钥对和版本交付文件。

## 费用与验证状态

本地检查不产生云费用。云测涉及按需 ECS、系统盘及按流量计费的 EIP。单价未核实，费用以实际账单为准。页面与清理结果均待受控云测，取得脱敏证据后再更新本节。
