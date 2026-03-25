# Mi-Home

小米智能设备局域网控制平台，支持本地设备管理、实时控制和状态同步，减少对云端的依赖。

[English](README.md)

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | React 19 + TypeScript + Tailwind CSS 4 + Vite 8 |
| 状态管理 | Zustand + TanStack React Query |
| 后端 | Python 3.13 + FastAPI |
| 数据库 | SQLite (aiosqlite) |
| 实时通信 | WebSocket |

## 功能

- **设备管理** — 通过 IP + Token 添加、编辑、删除小米 IoT 设备
- **局域网发现** — 自动扫描局域网内的小米设备
- **云端导入** — 登录小米账号获取设备 Token 和元数据（扫码登录 / 密码登录）
- **实时控制** — 设置属性、调用动作，WebSocket 推送状态变更
- **MIoT 规格** — 从 miot-spec.org 解析设备规格，动态生成控制面板

## 快速开始

### 后端

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

服务默认运行在 `http://localhost:8000`。

### 前端

```bash
cd frontend
npm install
npm run dev
```

开发服务器会自动将 `/api` 和 `/ws` 请求代理到后端。

## 项目结构

```
├── backend/
│   └── app/
│       ├── api/          # REST & WebSocket 端点
│       ├── core/         # 设备管理、通信、事件总线
│       ├── db/           # 数据库模型与初始化
│       └── config.py     # 环境变量配置
├── frontend/
│   └── src/
│       ├── pages/        # 仪表盘、发现、调试、设置
│       ├── components/   # 设备卡片、控件、对话框
│       ├── hooks/        # useDevices, useWebSocket 等
│       └── stores/       # Zustand 状态管理
├── docs/team/            # 团队协作文档 & API 契约
└── data/                 # 运行时数据 (SQLite、设备缓存)
```

## 配置

通过环境变量配置（前缀 `MIHOME_`）：

| 变量 | 默认值 | 说明 |
|------|--------|------|
| `MIHOME_POLL_INTERVAL` | 30 | 设备轮询间隔（秒） |
| `MIHOME_SPEC_CACHE_TTL` | 86400 | MIoT 规格缓存时长（秒） |

## 许可证

MIT
