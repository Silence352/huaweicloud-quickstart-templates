# 变更日志

## 2026-12-28

- 固定 PyYAML 依赖并在现有 GitHub Actions 中显式安装，避免 Manifest 列表因缺少解析依赖而读取失败。
- 统一 Manifest 校验和 Schema 的站点范围，接受国际站与中国站，省略站点时保留国际站默认值。
- 增加站点和 YAML 格式回归测试。OBS 发布、Catalog 路径和云资源操作保持不变。
