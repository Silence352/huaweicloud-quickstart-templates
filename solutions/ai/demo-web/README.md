# Demo Web（草稿）

使用按需 ECS、VPC、子网、安全组和按流量计费的弹性公网 IP 展示单文件 RFS 模板。该示例尚未在华为云实测，不能作为已验证方案发布。

在国际站选择区域，默认新加坡。在 RFS 中使用 `intl/demo-web_intl.tf`，传入目标区域的镜像 ID、规格 ID、现有密钥对名称、允许测试 HTTP 页面的来源 CIDR 和带版本的 `bootstrap_url`。镜像需要 cloud-init、curl 和系统包管理器。脚本从同一版本下的 `intl/userdata/bootstrap.sh` 下载。

部署后检查初始化日志和输出的 `page_url`。确认页面含 Huawei Cloud Quickstart Demo。验证完成即删除栈，核查 ECS、系统盘、带宽和 EIP 等费用资源均已释放。已有密钥对不应删除。
