# React + TypeScript + Vite

This template provides a minimal setup to get React working in Vite with HMR and some ESLint rules.

Currently, two official plugins are available:

- [@vitejs/plugin-react](https://github.com/vitejs/vite-plugin-react/blob/main/packages/plugin-react/README.md) uses [Babel](https://babeljs.io/) for Fast Refresh
- [@vitejs/plugin-react-swc](https://github.com/vitejs/vite-plugin-react-swc) uses [SWC](https://swc.rs/) for Fast Refresh

## Expanding the ESLint configuration

If you are developing a production application, we recommend updating the configuration to enable type aware lint rules:

- Configure the top-level `parserOptions` property like this:

```js
export default tseslint.config({
  languageOptions: {
    // other options...
    parserOptions: {
      project: ['./tsconfig.node.json', './tsconfig.json'],
      tsconfigRootDir: import.meta.dirname,
    },
  },
})
```

- Replace `tseslint.configs.recommended` to `tseslint.configs.recommendedTypeChecked` or `tseslint.configs.strictTypeChecked`
- Optionally add `...tseslint.configs.stylisticTypeChecked`
- Install [eslint-plugin-react-hooks](https://www.npmjs.com/package/eslint-plugin-react-hooks) and update the config:

```js
// eslint.config.js
import react from 'eslint-plugin-react'
import reactHooks from 'eslint-plugin-react-hooks'

export default tseslint.config({
  // other rules...
  settings: { react: { version: '18.3' } },
  plugins: {
    // other plugins...
    react,
    'react-hooks': reactHooks,
  },
  rules: {
    // other rules...
    ...reactHooks.configs.recommended.rules,
  },
})
```

## 前端开发说明

本项目为社区物业服务管理平台的前端部分，基于 React + TypeScript + Vite + TailwindCSS 开发。

### 主要功能模块

1. **用户认证**：登录/登出，JWT 令牌管理
2. **业主管理**：业主信息列表展示
3. **报修服务**：报修记录列表，状态展示
4. **费用管理**：账单列表，在线支付（模拟）
5. **公告通知**：公告列表展示
6. **访客管理**：访客登记，二维码生成
7. **数据统计**：图表展示关键指标

### 技术栈

- React 18
- TypeScript
- Vite
- TailwindCSS
- React Router v6
- Zustand（状态管理）
- Axios（HTTP 客户端）
- Sonner（通知提示）
- Recharts（图表）
- QRCode.react（二维码生成）

### 开发环境

```bash
npm install
npm run dev
```

访问 http://localhost:3000

### 构建部署

```bash
npm run build
```

构建产物在 `dist/` 目录，可部署到任何静态托管服务。