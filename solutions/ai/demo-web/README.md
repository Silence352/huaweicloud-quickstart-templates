# 演示网站（demo-web）

一级场景 `ai`，国际站新加坡（`ap-southeast-3`）。这是单台 ECS 静态网页示例。首页保留 **Huawei Cloud Quickstart Demo** 标题，并在欢迎文字中显示一次 `Quickstart-L3-Ready`。该标识是静态文本，仅用于核对页面内容。

## 1.0.1 云测结果

**2026-12-31，国际站新加坡 L3 验收通过。** 本轮受控测试耗时约 3 分 24 秒，已在 60 分钟内完成清理。

| 检查项 | 本轮报告结果 |
| --- | --- |
| RFS 部署 | 栈创建成功，资源符合预期，初始化完成，服务就绪 |
| 首页 | HTTP 200，标题为 **Huawei Cloud Quickstart Demo**，正文中 `Quickstart-L3-Ready` 恰好出现 1 次 |
| 回收 | 已确认本次测试资源清理完成 |

报告未单独提供运行时 HTTP 来源前缀和脚本完整地址的核验记录。下文将这两项列为部署前检查。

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

### 新建测试栈

在新加坡使用上述模板创建新栈，`region` 保持默认值 `ap-southeast-3`。本轮未验证已有栈原地升级。由受控流程提供以下必填参数。

| 参数 | 取值要求 |
| --- | --- |
| `image_id` | 目标区域的 Ubuntu 22.04 server 64bit 镜像 ID，镜像依赖见参数表 |
| `flavor_id` | `s7n.medium.2`（1 vCPU、2 GB） |
| `key_pair` | 目标区域已有密钥对的名称 |
| `allowed_cidr` | 仅允许测试端公网 IPv4 出口的 `/32` 访问 TCP/80 |
| `bootstrap_url` | 指定的固定版本 HTTPS 完整地址，路径为 `/solutions/demo-web/v1.0.1/intl/userdata/bootstrap.sh` |

部署前核对出口地址和前缀，并逐字比对批准的完整下载地址，确认脚本内容与本版一致。模板直接使用 `allowed_cidr`，对下载地址只检查格式。实例需能访问脚本和系统软件源，以便 UserData 安装 Python 3 并启动静态页面服务。

### 验证与清理

1. 栈就绪后，从允许的出口打开栈输出 `page_url`。确认根路径返回 HTTP 200，页面显示 **Huawei Cloud Quickstart Demo**，正文中 `Quickstart-L3-Ready` 恰好出现一次。无需登录 ECS 或通过 SSH 读取日志。
2. 无论测试成功或失败，立即删除本次测试栈。在测试开始后 60 分钟内，按[测试清单](docs/testing.md)核实 ECS、系统盘、EIP、独享带宽、安全组及规则、子网和 VPC 均已释放。
3. 保留已有密钥对和版本交付文件。若无法确认清理完成，暂停重测并核查剩余资源。

## 费用

本地检查不产生云费用。云测费用取决于按需 ECS 的使用时长、系统盘类型和容量及使用时长，以及 EIP 相关费用和公网出流量。模板未指定系统盘类型和容量。EIP 使用 5 Mbit/s 独享带宽，按流量计费。单价和本轮金额未核实，费用以实际账单为准。
