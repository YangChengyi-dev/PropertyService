# 社区物业服务管理平台

基于 Python Flask + React + TypeScript 的完整前后端分离系统，支持业主管理、报修服务、费用管理、公告通知、访客管理、数据统计等七大功能模块。

## 🌐 系统访问信息

| 服务 | 地址 | 端口 | 说明 |
|------|------|------|------|
| 前端开发服务器 | http://localhost | 3000 | React开发环境 |
| 后端API服务 | http://localhost | 8088 | Flask API服务 |
| 前端构建预览 | http://localhost | 4173 | 生产环境预览 |

> ⚠️ **重要提示**: 前端通过Vite代理配置，所有API请求自动转发到后端8088端口，无需手动配置跨域。

## 🚀 功能特性

- ✅ **业主管理**：业主信息、房产、车辆管理 + 资料审核流程
- ✅ **报修服务**：在线报修、工作流处理、进度跟踪
- ✅ **费用管理**：账单生成、在线支付（模拟）、缴费记录
- ✅ **公告通知**：重要通知发布、停水停电提醒（管理员可见发布按钮）
- ✅ **访客管理**：访客登记、二维码通行证、位置权限控制
- ✅ **数据统计**：报修状态、费用类型图表分析
- ✅ **JWT 认证**：用户注册、登录、权限验证
- ✅ **审核流程**：业主提交资料 → 管理员审核 → 通过后锁定编辑

## 🛠️ 技术栈

### 后端
- Python Flask
- SQLite 数据库
- Flask-JWT-Extended 认证
- Celery + Redis 异步任务
- Flask-Migrate 数据库迁移

### 前端
- React 18 + TypeScript
- Vite 构建工具
- TailwindCSS 样式
- React Router v6 路由
- Zustand 状态管理
- Axios HTTP 客户端
- Recharts 图表库
- QRCode.react 二维码生成

## 📦 快速开始

### 1. 环境要求
- Python 3.8+
- Node.js 16+
- npm 或 pnpm

### 2. 安装后端依赖
```bash
# 在项目根目录
pip install -r requirements.txt
```

### 3. 初始化数据（含默认账号）
```bash
python seed.py
```

### 4. 启动后端服务
```bash
python app.py
```
✅ 后端API服务运行在 http://localhost:8088

### 5. 启动前端服务
```bash
cd frontend
npm install  # 首次运行需要安装依赖
npm run dev
```
✅ 前端开发服务器运行在 http://localhost:3000

### 6. 访问系统
打开浏览器访问 http://localhost:3000

> 💡 **开发提示**: 前端使用Vite开发服务器，支持热重载，代码修改后自动刷新页面。

## 👥 默认账号

| 账号类型 | 用户名 | 密码 | 状态 | 权限说明 |
|----------|--------|------|------|----------|
| 管理员 | admin | admin123 | 已激活 | 全部权限，可审核业主 |
| 物业人员 | staff | staff123 | 已激活 | 除删除外的管理权限 |
| 业主（已审核） | zhangsan | 123456 | 已审核 | 查看账单、报修、访客等 |
| 业主（待审核） | lisi | 123456 | 待审核 | 可编辑资料，需管理员审核 |

## 🔐 审核流程

1. **业主注册/编辑资料**
   - 登录后进入"我的资料"填写真实信息
   - 提交后状态变为"待审核"
   - 审核通过前可再次编辑

2. **管理员审核**
   - 管理员登录后进入"业主审核"页面
   - 查看待审核业主列表
   - 点击"通过"或"驳回"并填写备注
   - 通过后业主资料锁定，不可自行编辑

3. **审核状态**
   - 🟡 待审核：业主可编辑
   - ✅ 已通过：业主仅可查看，需联系物业修改
   - ❌ 已驳回：业主可重新编辑并提交

## 📊 系统架构

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React 前端    │    │   Flask 后端    │    │   SQLite DB     │
│  (Port 3000)    │◄──►│  (Port 8088)    │◄──►│                 │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                        │
         ▼                        ▼
┌─────────────────┐    ┌─────────────────┐
│   TailwindCSS   │    │   Celery Worker │
│   样式框架      │    │   (异步任务)    │
└─────────────────┘    └─────────────────┘
```

## 🔧 API 端点

| 模块 | 端点 | 描述 |
|------|------|------|
| 认证 | `/api/auth/register` | 用户注册 |
| 认证 | `/api/auth/login` | 用户登录 |
| 业主 | `/api/owner` | 业主信息管理 |
| 业主 | `/api/owner/pending` | 待审核业主列表（管理员） |
| 业主 | `/api/owner/:id/verify` | 审核业主资料（管理员） |
| 报修 | `/api/repair/repairs` | 报修服务管理 |
| 费用 | `/api/fee` | 费用账单管理 |
| 公告 | `/api/announcement` | 公告通知管理 |
| 访客 | `/api/visitor/visitors` | 访客登记管理 |
| 访客 | `/api/visitor/visitors/:id/approve` | 访客申请审批（管理员） |
| 统计 | `/api/analytics` | 数据统计分析 |

> ⚠️ **注意**: 报修和访客模块的API端点包含模块前缀，如 `/api/repair/repairs` 而非 `/api/repair`。

## 🚀 部署

### 本地开发部署
1. 确保已安装 Python 3.8+ 和 Node.js 16+
2. 按照快速开始步骤启动前后端服务

### 关闭平台服务
```bash
# 停止前端服务（在frontend目录）
# 按 Ctrl+C 或关闭终端

# 停止后端服务（在项目根目录）
# 按 Ctrl+C 或关闭终端

# 强制停止所有相关进程（Windows）
taskkill /IM python.exe /F
taskkill /IM node.exe /F
```

### Vercel 一键部署
项目已配置好 `vercel.json`，支持前后端一体化部署。

### 生产环境部署建议
- 使用 Gunicorn 部署 Flask：
  ```bash
  gunicorn -w 4 -b 0.0.0.0:8088 app:app
  ```
- 前端构建后部署到 CDN：
  ```bash
  cd frontend
  npm run build
  ```
- 使用 PostgreSQL 替代 SQLite
- 配置 Redis 用于 Celery
- 使用 Nginx 反向代理

### 🔧 开发注意事项
- **端口冲突**: 如果端口被占用，可以在 `app.py` 中修改后端端口，在 `frontend/vite.config.ts` 中修改前端端口
- **跨域问题**: 开发环境已配置Vite代理，生产环境需要配置Nginx反向代理
- **数据库**: 开发环境使用SQLite，生产环境建议使用PostgreSQL

## 🐛 常见问题排查

### 端口占用问题
```bash
# 检查端口占用
netstat -ano | findstr :3000  # 前端端口
netstat -ano | findstr :8088  # 后端端口

# 终止占用进程
taskkill /PID <进程ID> /F
```

### 依赖安装失败
```bash
# 升级pip
python -m pip install --upgrade pip

# 使用国内镜像源
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

### 前端构建失败
```bash
# 清理缓存
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### 数据库初始化问题
```bash
# 删除数据库文件重新初始化
rm property_management*.db
python seed.py
```

### 定位功能异常
- 确保使用 `http://localhost` 或 `https://` 协议访问
- 检查浏览器位置权限设置
- 使用 `/test/location` 页面测试定位功能

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！

## 📄 许可证

MIT License