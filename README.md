# Huawei Cloud Quickstart Templates

华为云 Quickstart Templates Monorepo 工程骨架：GitHub 管理方案源码，RFS 作为部署引擎，OBS 作为版本化资产分发层，n8n 编排研发验证和发布。

> 默认华为云国际站。仓库只提供源码、校验、打包和发布工具，不自动创建付费云资源，也不假设未经验证的 RFS 控制台跳转协议已经可用。

## 目录

- `solutions/`：独立方案，每个方案包含 `manifest.yaml`、RFS HCL、UserData 和文档。
- `modules/`：公共模块；`schemas/`：Manifest JSON Schema；`tools/`：工具链。
- `website/`：静态官网原型；`.github/workflows/`：静态检查和测试流水线。
- `SPEC.md`：架构、发布和数据边界设计。

## 快速开始

```bash
python -m pip install -r requirements.txt
python tools/validate.py
python tools/validate.py --solution solutions/ai/demo-web --fmt
python -m unittest discover -s tests -v
```

打开 `website/index.html`，或执行 `python -m http.server 8080 -d website`。

## RFS 链接边界

RFS URL 工具遵循外部工具箱原则：站点只决定地址前缀、默认区域和语言；模板地址、堆栈名称和描述不自动填充；所有参数标准编码；参数不完整时仍预览并报告缺失字段；构建和复制不保存页面字段、不调用部署接口。

```bash
python tools/rfs_url.py build --site international --region ap-southeast-3 --locale zh-cn --template-url https://example.invalid/a.zip --stack-name demo-web --stack-description 'Demo deployment'
```

生成的 URL 是 `candidate`，真实使用前必须在当前账号、区域和 RFS 版本中验证。

## 发布安全边界

GitHub Actions 运行静态检查、差异分析和单元测试。云测和发布在受控的 n8n 环境中完成。生产交付使用 manifest 声明的原始站点文件，保留相对路径。历史 ZIP、官网和 Grape 工具不参与本流程。

> License note: no reuse license has been selected yet; do not assume the public repository grants reuse rights.
