# Demo Web（最小示例）

创建 VPC、子网、安全组和单台 ECS，并通过 UserData 启动静态 HTTP 响应。该方案为 `draft`，只用于验证仓库契约，不代表已在所有区域、镜像、规格和 RFS 版本中验证通过。

```bash
python tools/package.py --solution solutions/ai/demo-web --output dist
```
