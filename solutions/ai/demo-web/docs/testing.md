# 验证

在仓库根目录执行 `python3 tools/validate.py --solution solutions/ai/demo-web --fmt`。检查脚本内嵌页面内容的命令见 [README](../README.md)。本地检查无法证明云资源可用。

受控测试使用国际站新加坡的专属测试账号，来源地址仅允许验证端的 IPv4 出口 `/32`。先核对部署清单和公开的同版本脚本，再通过 RFS 部署。栈创建后，从允许的出口打开 `page_url` 得到 HTTP 200、可见标题 **Huawei Cloud Quickstart Demo** 和恰好一次可见的 `Quickstart-L3-Ready`。无需登录。错误页面和端口可连接均不足以通过。

单次云测最长 60 分钟。无论结果如何，立即删除本次创建的栈，核对 ECS、系统盘、EIP、独享带宽、安全组及规则、子网和 VPC 已释放。保留外部已有的密钥对和版本交付文件。清理未确认时停止重测并核查资源。
