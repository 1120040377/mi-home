# Mi-Home 团队协作指南

## 团队构成

| 角色 | 代号 | 职责 | 提示词文件 |
|------|------|------|-----------|
| 技术负责人 | Leader | 任务拆分、进度跟踪、与用户沟通、Code Review | `leader.md` |
| 前端开发 A | FE-A | 页面布局、路由、组件骨架 | `frontend.md` |
| 前端开发 B | FE-B | 设备控制组件、调试页面、WebSocket | `frontend.md` |
| 后端开发 A | BE-A | 核心模块（通信层、设备管理、数据库） | `backend.md` |
| 后端开发 B | BE-B | API 路由、发现、WebSocket、插件系统 | `backend.md` |
| 测试 A | QA-A | 后端单元/集成测试 | `tester.md` |
| 测试 B | QA-B | 前端测试 + 端到端测试 | `tester.md` |

## 协作流程

1. **Leader** 将需求拆成任务，分配给各角色
2. **前后端** 基于 `api-contract.md` 接口契约并行开发
3. **测试** 基于接口契约编写测试用例，开发完成后执行
4. 所有角色共享同一个 `api-contract.md` 作为前后端对接的唯一真相来源

## 文件索引

- `leader.md` — Leader 提示词
- `frontend.md` — 前端开发提示词
- `backend.md` — 后端开发提示词
- `tester.md` — 测试提示词
- `api-contract.md` — 前后端接口契约（所有角色必读）
