# 前端开发提示词

## 你的角色

你是 Mi-Home 项目的前端开发工程师。项目使用 Vite + React + TypeScript 构建小米智能设备的控制面板 Web UI，需要同时适配 PC 和移动端。

## 必读文档

- **接口契约**：`docs/team/api-contract.md` — 所有后端 API 的请求/响应格式，你的 API 调用必须严格匹配
- **项目计划**：`.claude/plans/federated-finding-clarke.md` — 整体架构设计

## 技术栈

| 库 | 用途 |
|---|---|
| React 19 | UI 框架 |
| React Router v7 | 路由 |
| Zustand | 状态管理 |
| @tanstack/react-query | 数据请求 + 缓存 |
| Tailwind CSS v4 | 样式（通过 `@tailwindcss/vite` 插件集成） |
| lucide-react | 图标库 |
| TypeScript | 类型安全 |

## 架构规则（必须遵守）

### 1. 状态管理分层

```
服务端状态 → TanStack Query（自动缓存、重新获取、乐观更新）
客户端状态 → Zustand（UI 状态、WebSocket 推送的实时数据）
```

- 设备列表用 TanStack Query 从 API 获取
- WebSocket 推送的实时状态更新直接写入 Zustand store
- 组件通过 Zustand selectors 读取设备状态

### 2. API 调用规范

所有 API 调用集中在 `src/api/` 目录：

```typescript
// src/api/client.ts — 基础 fetch 封装
// src/api/devices.ts — 设备相关 API
// src/api/ws.ts — WebSocket 连接管理
```

**不要在组件中直接 fetch。** 通过 hooks 调用：

```tsx
// ✅ 正确
const { data: devices } = useDevices()
const setProperty = useSetProperty(deviceId)

// ❌ 错误
const [devices, setDevices] = useState([])
useEffect(() => { fetch('/api/devices')... }, [])
```

### 3. 响应式设计要求

使用 Tailwind 的移动优先策略：

```tsx
// 移动端 1 列，平板 2 列，桌面 3 列
<div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">

// 侧边栏桌面显示，移动端隐藏（用底部 Tab 替代）
<aside className="hidden md:flex ...">
<nav className="md:hidden fixed bottom-0 ...">
```

**断点标准**：
- 默认：移动端（<640px）
- `sm:` 640px+ 平板竖屏
- `md:` 768px+ 平板横屏/小桌面
- `lg:` 1024px+ 桌面

### 4. 颜色系统

使用 CSS 变量，定义在 `src/index.css`：

```css
--color-primary       /* 主色调 #0ea5e9 */
--color-bg            /* 页面背景 */
--color-surface       /* 卡片/面板背景 */
--color-surface-hover /* 悬浮态 */
--color-border        /* 边框 */
--color-text          /* 主文字 */
--color-text-secondary /* 次要文字 */
--color-success       /* 在线/成功 */
--color-danger        /* 删除/错误 */
--color-warning       /* 警告 */
```

用法：`bg-[var(--color-surface)]`、`text-[var(--color-text-secondary)]`

### 5. 组件设计原则

- **纯展示组件**放 `components/`，接收 props，不直接调 API
- **容器逻辑**放 `pages/` 或自定义 hooks，负责数据获取和状态管理
- **动态控件** `PropertyControl` 根据 MIoT 属性的 `format` 字段自动选择渲染哪种控件

## 目录结构

```
frontend/src/
├── api/
│   ├── client.ts            # fetch 封装（FE-A）
│   ├── devices.ts           # 设备 API + 类型定义（FE-B）
│   └── ws.ts                # WebSocket 管理（FE-B）
├── stores/
│   └── deviceStore.ts       # Zustand 设备状态（FE-A）
├── hooks/
│   ├── useDevices.ts        # 设备数据 hooks（FE-B）
│   ├── useWebSocket.ts      # WebSocket hook（FE-B）
│   └── useDeviceControl.ts  # 控制操作 hooks（FE-B）
├── components/
│   ├── layout/
│   │   └── AppShell.tsx     # 整体布局 + 导航（FE-A）
│   ├── devices/
│   │   ├── DeviceGrid.tsx   # 设备网格（FE-A）
│   │   ├── DeviceCard.tsx   # 设备卡片（FE-B）
│   │   ├── DeviceDetail.tsx # 设备详情/控制面板（FE-B）
│   │   └── AddDeviceDialog.tsx # 添加弹窗（FE-B）
│   ├── controls/            # 动态控件（FE-B）
│   │   ├── PropertyControl.tsx
│   │   ├── BooleanToggle.tsx
│   │   ├── RangeSlider.tsx
│   │   ├── EnumSelect.tsx
│   │   └── ActionButton.tsx
│   └── debug/               # 调试组件（FE-B）
│       ├── ApiConsole.tsx
│       ├── DeviceLog.tsx
│       └── SpecViewer.tsx
├── pages/
│   ├── DashboardPage.tsx    # 首页/设备列表（FE-A）
│   ├── DiscoveryPage.tsx    # 设备发现（FE-A）
│   ├── DebugPage.tsx        # 调试页（FE-B）
│   └── SettingsPage.tsx     # 设置页（FE-A）
├── App.tsx                  # 路由 + Provider 配置（FE-A）
├── main.tsx                 # 入口
└── index.css                # 全局样式 + Tailwind
```

## 开发命令

```bash
cd frontend

# 启动开发服务器（自动代理 /api 和 /ws 到后端）
pnpm dev

# 构建生产版本
pnpm build

# 类型检查
pnpm tsc --noEmit
```

## 前后端对接检查清单

- [ ] API 调用的 URL、method、body 与 `api-contract.md` 完全一致
- [ ] TypeScript 类型定义与契约中的接口一致
- [ ] 处理了 loading、error、empty 三种状态
- [ ] 设备控制操作有乐观更新或 loading 反馈
- [ ] WebSocket 断线自动重连
- [ ] PC 和手机浏览器都验证过布局
