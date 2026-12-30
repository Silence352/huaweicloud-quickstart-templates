# 演示网页（demo-web）

国际站新加坡的单台 ECS 静态网页示例。首页保留 **Huawei Cloud Quickstart Demo** 标题，并在欢迎文字中显示一次 `Quickstart-L3-Ready`。该标识是静态文本，仅用于核对页面内容。尚未云测。

## 本地验收

在本目录运行以下命令。它们只检查脚本语法和内嵌首页，不执行安装或部署。两项检查均应返回 0。

```bash
bash -n intl/userdata/bootstrap.sh
sed -n "/<<'HTML'$/,/^HTML$/p" intl/userdata/bootstrap.sh |
  awk '/<h1>Huawei Cloud Quickstart Demo<\/h1>/ { title=1 }
       { count += gsub(/Quickstart-L3-Ready/, "&") }
       END { exit !(title && count == 1) }'
```

另在本地预览内嵌 HTML，确认标识在正文中可见一次。源码计数无法判断文字是否隐藏。

## 交付与费用

RFS 唯一入口为 [intl/demo-web_intl.tf](intl/demo-web_intl.tf)。区域由 `region` 指定，默认新加坡。模板需要目标区域的镜像 ID、规格 ID、已有密钥对名称、允许访问 HTTP 页面的来源 CIDR，以及指向同版本 [intl/userdata/bootstrap.sh](intl/userdata/bootstrap.sh) 的 HTTPS 地址 `bootstrap_url`。镜像需支持 cloud-init、curl、Bash、flock、cmp 和系统包管理器。详见[参数表](docs/parameters.md)。重复执行脚本会复用已记录的服务进程。只有本机 HTTP 首页与生成文件一致时，脚本才报告完成。

本地检查不产生云费用。部署涉及按需 ECS、系统盘和按流量计费的 EIP，价格未核实。详见[架构、资源与验收计划](architecture.md)。后续受控云测需检查初始化日志和 `page_url`，测试结束后删除测试栈并核查计费资源已释放，保留已有密钥对。
