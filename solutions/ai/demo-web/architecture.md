# 演示网页（demo-web）架构草案

## 1. 方案概述

已确认：一级场景 `ai`，国际站（intl）新加坡。仅调整首页欢迎内容，保留原标题，增加一处可见的 `Quickstart-L3-Ready`。沿用 manifest.yaml 指定的单文件 RFS 入口和 UserData 路径，无需新增探针或服务。

## 2. 部署资源与费用依据

根据 [现有模板](intl/demo-web_intl.tf) 静态核对，以下是部署配置，尚未实测。

| 资源 | 数量 | 配置与用途 |
| --- | ---: | --- |
| VPC、子网、安全组 | 各 1 | 单机网络，显式配置 1 条 HTTP 入站规则 |
| ECS | 1 | Linux，按需计费，系统盘承载静态页面 |
| EIP | 1 | 5_bgp，独享带宽 5 Mbit/s，按流量计费 |

本地修改不创建资源，无新增云费用。实际部署预算需按 ECS 规格和运行时长、系统盘类型与容量及使用时长、EIP 适用费用和公网出流量分别核算。未查询国际站新加坡价格计算器，USD 单价与总额待确认，最终以账单为准。

## 3. 区域资源核验

| 查询日期 | 站点及区域 | 来源 | 镜像 ID、系统版本与架构 | 可用区 | 规格 ID、vCPU、内存及可售性 | 配额 |
| --- | --- | --- | --- | --- | --- | --- |
| 未查询 | 国际站新加坡 | 仅本地模板，region 默认 ap-southeast-3 | 未核实 | 未核实 | 未核实 | 未核实 |

## 4. 网络访问

模板定义的路径为 `allowed_cidr → EIP → 安全组 TCP/80 → ECS Python HTTP 服务 → index.html`。输出 `page_url` 指向根路径。初始化需要出站访问 HTTPS 脚本地址及系统软件源。

## 5. 部署依赖

模板要求 Terraform >= 1.3.0 和华为云 Provider ~> 1.70。Linux 镜像需有 cloud-init、Bash、curl 和 dnf、yum、apt-get 之一。UserData 下载并执行同版本 [bootstrap.sh](intl/userdata/bootstrap.sh)，安装 Python 3 并启动静态服务。无数据库、负载均衡、NAT 或高可用故障转移。

## 6. 数据和持久化

脚本将首页写入 `/opt/quickstart-demo/index.html`，初始化和服务日志位于 `/var/log/quickstart-*.log`。无独立数据盘或备份配置。页面可由脚本重建，释放前如需保留日志应另行归档。

## 7. 用户参数

模板参数均为字符串。必填项为镜像 `image_id`、规格 `flavor_id`、已有密钥对名称 `key_pair`、测试来源 IPv4 网段 `allowed_cidr` 和带版本的 HTTPS 地址 `bootstrap_url`。区域 `region`、名称 `name`、网络参数 `vpc_cidr`、`subnet_cidr`、`gateway_ip` 沿用模板默认值。

## 8. 待确认事项

如后续安排受控云测，需先核实区域资源、计费条件、测试来源和版本地址。当前仅做本地开发。

## 9. 验收计划

1. 对照 manifest.yaml 核对唯一入口及脚本路径，确认模板、参数、端口和输出未变。
2. 按 [README](README.md) 检查脚本语法及首页 HTML。原标题保留，健康标识大小写完全匹配且可见一次，缺失或重复均不通过。
3. 若后续获授权云测，从允许的来源访问 page_url，要求 HTTP 200 且正文满足同一判据。核查初始化日志，测试后删除测试栈并确认 ECS、系统盘、带宽和 EIP 已释放，保留已有密钥对。
