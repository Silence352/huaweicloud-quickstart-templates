# 演示网站（demo-web）架构草案

## 1. 方案概述

已确认：一级场景 `ai`，国际站（intl）新加坡。首次接入持续集成，采用 [清单](manifest.yaml) 指定的单文件 RFS 模板与 UserData，在单台 ECS 上演示静态首页。当前候选版本为 1.0.1。

## 2. 部署资源与费用依据

根据 [现有模板](intl/demo-web_intl.tf) 静态核对，以下是部署配置，尚未实测。

| 资源 | 数量 | 配置与用途 |
| --- | ---: | --- |
| VPC、子网、安全组 | 各 1 | 单机网络，显式配置 1 条 HTTP 入站规则 |
| ECS | 1 | s7n.medium.2，按需计费 |
| 系统盘 | 1 | 承载系统和页面，模板未指定类型及容量 |
| EIP | 1 | 5_bgp，独享带宽 5 Mbit/s，按流量计费 |

本地修改不创建资源，无新增云费用。实际部署预算需按 ECS 规格和运行时长、系统盘类型与容量及使用时长、EIP 适用费用和公网出流量分别核算。未查询国际站新加坡价格计算器，USD 单价与总额待确认，最终以账单为准。

## 3. 区域资源核验

| 查询日期 | 站点及区域 | 来源 | 镜像 ID、系统版本与架构 | 可用区 | 规格 ID、vCPU、内存及可售性 | 配额 |
| --- | --- | --- | --- | --- | --- | --- |
| 未提供 | 国际站新加坡 ap-southeast-3 | 据运维反馈，已核对新加坡控制面 | Ubuntu 22.04 server 64bit，ID 由受控流程提供，CPU 架构待确认 | 待确认 | s7n.medium.2，1 vCPU、2 GB，核对时可售 | 待确认 |

## 4. 网络访问

模板定义的路径为 `allowed_cidr → EIP → 安全组 TCP/80 → ECS Python HTTP 服务 → index.html`。输出 `page_url` 指向根路径。初始化需要出站访问 HTTPS 脚本地址及系统软件源。

## 5. 部署依赖

模板要求 Terraform >= 1.3.0 和华为云 Provider ~> 1.70。Linux 镜像需有 cloud-init、Bash、curl、flock、cmp 和 dnf、yum、apt-get 之一。UserData 下载并执行同版本 [bootstrap.sh](intl/userdata/bootstrap.sh)，安装 Python 3 并启动静态服务。无数据库、负载均衡、NAT 或高可用故障转移。

## 6. 数据和持久化

脚本将首页写入 `/opt/quickstart-demo/index.html`，初始化和服务日志位于 `/var/log/quickstart-*.log`。无独立数据盘或备份配置。页面可由脚本重建，系统盘释放后不保留本机数据。

## 7. 用户参数

模板参数均为字符串。必填项为镜像 `image_id`、规格 `flavor_id`、已有密钥对名称 `key_pair`、测试端公网 IPv4 出口 /32 `allowed_cidr` 和带版本的 HTTPS 地址 `bootstrap_url`。区域 `region`、名称 `name`、网络参数 `vpc_cidr`、`subnet_cidr`、`gateway_ip` 沿用模板默认值。

## 8. 待确认事项

运维已确认有可复用的密钥对。部署前由受控流程核对可用区容量、配额和镜像依赖，确认指定 HTTPS 地址可下载与候选一致的脚本。模板只校验地址格式，版本路径和 HTTP 来源范围需另行核对。

## 9. 验收计划

1. 按 [README](README.md) 检查脚本语法、首页标题与标识次数。核对脚本路径为 `/solutions/demo-web/v1.0.1/intl/userdata/bootstrap.sh`，确认 TCP/80 仅向测试端出口 /32 开放。
2. 受控部署后，从允许的出口请求 `page_url` 根路径。记录 HTTP 状态码、可见标题和标识次数。仅 HTTP 200、标题为 **Huawei Cloud Quickstart Demo** 且正文可见的 `Quickstart-L3-Ready` 恰好一次时，页面验收通过。无需登录 ECS 或读取日志。
3. 预留清理时间，无论结果如何均立即删栈，在测试开始后 60 分钟内核对本次 ECS、系统盘、EIP、独享带宽、安全组及规则、子网和 VPC 已释放。保留已有密钥对和版本文件。
4. 清理未确认时暂停重测。取得页面与回收证据后，将测试日期、版本、页面结果和清理结果脱敏汇总至 README。当前两项均待验证。
