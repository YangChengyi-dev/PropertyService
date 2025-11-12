## 问题概览
- 部署日志显示：pip3.12 安装 requirements 失败（`ERROR: Exception`）。
- 关键原因：当前 requirements 中的版本与 Python 3.12 不兼容，尤其是：
  - `numpy==1.25.2` 不支持 Python 3.12（需 ≥1.26）。
  - `scikit-learn==1.3.2` 对 3.12 支持不完整（建议 ≥1.4）。
  - `pandas==2.1.3` 在 3.12 上存在兼容性问题（建议 ≥2.2）。
- 另一个问题：`vercel.json` 仅将所有路由重写到 `/index.html`，这会按静态站部署，无法接入 Flask；当前仓库无 `api/*.py`，Vercel 无法识别 Python Serverless 入口。

## 方案A：升级依赖以适配 Python 3.12（推荐）
- 调整关键依赖版本：
  - 将 `numpy==1.25.2` 升级为 `numpy==1.26.4`
  - 将 `pandas==2.1.3` 升级为 `pandas==2.2.2`
  - 将 `scikit-learn==1.3.2` 升级为 `scikit-learn==1.4.2`
- 这些版本均提供 manylinux 轮子，适用于 Vercel 的打包环境。
- 保留其他纯 Python 依赖（如 `redis`、`celery`），但需注意：Serverless 环境不适合运行 Celery Worker，异步任务应独立部署。

## 方案B：将运行时锁定为 Python 3.11
- 在 `vercel.json` 中为函数指定 `runtime: python3.11`，以兼容当前锁定版本。
- 但长期维护更推荐方案A，减少对老版本的依赖。

## 路由与运行时配置
- 新增 Serverless 入口文件：`api/index.py`，内容：
  - `from app import app as app`（Vercel 会查找模块级 `app`，接入 Flask WSGI）
- 更新 `vercel.json`：
  - 路由：将 `/(.*)` 和 `/api/(.*)` 重写到 `/api/index.py`，使所有请求进入 Flask。
  - （任选）指定 runtime：`python3.12` 或 `python3.11`，与方案A/B一致。
- 移除当前将所有请求重写到 `/index.html` 的配置，以免覆盖后端路由。

## 变更清单
1. 更新 `requirements.txt` 中的 3 个版本（A方案）或在 `vercel.json` 指定 `python3.11`（B方案）。
2. 新增 `api/index.py` 作为 Vercel Serverless 入口，导入并暴露 Flask `app`。
3. 调整 `vercel.json` 路由到 `/api/index.py`，并设置合适的 `runtime`。
4. （可选）将前端静态资源放入 `public/`，使用 Vercel 静态托管；后端由 `api/index.py` 提供动态能力。

## 验证步骤
- 本地：`pip install -r requirements.txt` 验证 3.12（或 3.11）环境是否可安装。
- 部署：重新触发 Vercel 部署，观察 `pip` 阶段是否成功；确保日志出现“Running on”并可访问根路径。
- 访问：打开 `https://<your-vercel-domain>/`，应看到 `templates/index.html` 渲染页面；`/health` 与 `/api/*` 接口可正常返回。

## 选择与确认
- 如果倾向于使用 Python 3.12，确认方案A；若要尽量少动依赖，选择方案B。
- 确认后，我将按所选方案提交变更并重新部署。