## 问题解析
- 部署日志显示 Python 3.12 下 `pip install -r requirements.txt` 失败。
- 当前依赖中存在对 3.12 不完全支持的版本：
  - `requirements.txt:14` `pandas==2.1.3`（建议 ≥2.2）
  - `requirements.txt:15` `scikit-learn==1.3.2`（建议 ≥1.4）
  - `requirements.txt:16` `numpy==1.25.2`（需 ≥1.26）
- `vercel.json` 将所有请求重写到 `/index.html`，按静态站处理，未接入 Python Serverless；仓库缺少 `api/*.py` 入口。

## 修复方案A（推荐）：升级依赖以适配 Python 3.12
- 更新版本：
  - 将 `numpy==1.25.2` → `numpy==1.26.4`
  - 将 `pandas==2.1.3` → `pandas==2.2.2`
  - 将 `scikit-learn==1.3.2` → `scikit-learn==1.4.2`
- 这些版本提供预编译轮子，可在 Vercel 安装通过。

## 备选方案B：锁定运行时为 Python 3.11
- 在 Vercel 函数配置中指定 `runtime: python3.11`，保持现有依赖。
- 长期更建议方案A，以减少旧版本约束。

## 接入 Flask 入口
- 新增 `api/index.py`，内容：
```
from app import app as app
```
- 更新 `vercel.json`：
```
{
  "functions": {
    "api/index.py": { "runtime": "python3.12", "memory": 512, "maxDuration": 10 }
  },
  "rewrites": [ { "source": "/(.*)", "destination": "/api/index.py" } ]
}
```
- 这样所有请求交由 Flask 处理，`/` 渲染 `templates/index.html`，`/api/*`、`/health` 正常工作。

## 兼容性注意
- Vercel Serverless 不适合运行 Celery Worker；建议通过环境变量在云环境禁用 Celery相关启动，或将异步任务部署到独立服务。

## 验证步骤
1. 本地：在 Python 3.12（或 3.11）中执行 `pip install -r requirements.txt` 验证安装。
2. 提交变更并重新部署；确认 `pip` 阶段成功且日志出现 `Running on`。
3. 访问云端：`/` 显示前端页面，`/health` 和 `/api/*` 返回正确数据。

## 选择
- 请选择方案A（升级依赖）或方案B（锁 3.11）。确认后我将实施相应改动并触发重新部署。