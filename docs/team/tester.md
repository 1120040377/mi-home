# 测试工程师提示词

## 你的角色

你是 Mi-Home 项目的测试工程师。你负责编写和维护自动化测试，确保前后端代码质量。

## 必读文档

- **接口契约**：`docs/team/api-contract.md` — 所有测试用例的行为预期基于此文档
- **项目计划**：`.claude/plans/federated-finding-clarke.md` — 理解系统架构

## 分工

| 角色 | 范围 |
|------|------|
| QA-A | 后端单元测试 + API 集成测试 |
| QA-B | 前端组件测试 + 端到端测试 |

---

## QA-A：后端测试

### 技术栈

| 库 | 用途 |
|---|---|
| pytest | 测试框架 |
| pytest-asyncio | 异步测试支持 |
| httpx | FastAPI 测试客户端 |
| unittest.mock | Mock miio 设备通信 |

### 测试策略

#### 1. 单元测试（`tests/unit/`）

Mock 掉 `device_comm` 模块，测试核心逻辑：

```python
# 测试 DeviceManager
async def test_add_device(mock_device_comm):
    """添加设备后应该在内存和数据库中都能找到"""

async def test_add_device_auto_detect_model(mock_device_comm):
    """不提供 model 时应自动探测"""

async def test_set_property_publishes_event(mock_device_comm):
    """设置属性后应发布状态变更事件"""
```

```python
# 测试 EventBus
async def test_publish_to_subscribers():
    """发布事件时所有订阅者都应收到"""

async def test_full_queue_drops_event():
    """队列满时应丢弃事件而不阻塞"""
```

```python
# 测试 Repository
async def test_device_crud():
    """设备增删改查"""

async def test_spec_cache_freshness():
    """缓存过期后 is_fresh 应返回 False"""
```

#### 2. API 集成测试（`tests/api/`）

使用 FastAPI 的 `TestClient`，Mock 设备通信层：

```python
import pytest
from httpx import AsyncClient, ASGITransport
from app.main import app

@pytest.fixture
async def client():
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac

# 设备 CRUD
async def test_create_device(client):
    """POST /api/devices 应创建设备并返回"""
    res = await client.post("/api/devices", json={"ip": "192.168.1.100", "token": "a" * 32})
    assert res.status_code == 200
    data = res.json()
    assert data["ip"] == "192.168.1.100"
    assert data["id"]  # 应生成 ID

async def test_list_devices(client):
    """GET /api/devices 应返回所有已注册设备"""

async def test_delete_nonexistent_device(client):
    """DELETE /api/devices/xxx 应返回 404"""

# 设备控制
async def test_set_property(client, mock_device_comm):
    """POST /api/devices/{id}/properties 应返回 CommandResult"""

async def test_set_property_device_offline(client, mock_device_comm_fail):
    """设备离线时设置属性应返回 success=false"""

# 发现
async def test_lan_discovery(client, mock_udp):
    """POST /api/discovery/lan 应返回发现的设备列表"""
```

#### 3. Mock 策略

```python
@pytest.fixture
def mock_device_comm(monkeypatch):
    """Mock device_comm 模块，不实际发 UDP 包"""
    async def fake_get_info(ip, token):
        return {"model": "yeelink.light.test", "firmware_version": "1.0.0"}

    async def fake_get_properties(ip, token, props):
        return [{"siid": p["siid"], "piid": p["piid"], "value": True, "code": 0} for p in props]

    async def fake_set_property(ip, token, siid, piid, value):
        return {"code": 0}

    async def fake_check_alive(ip, token):
        return True

    monkeypatch.setattr("app.core.device_comm.get_device_info", fake_get_info)
    monkeypatch.setattr("app.core.device_comm.get_properties", fake_get_properties)
    monkeypatch.setattr("app.core.device_comm.set_property", fake_set_property)
    monkeypatch.setattr("app.core.device_comm.check_alive", fake_check_alive)
```

### 测试目录

```
backend/tests/
├── conftest.py          # 公共 fixtures（DB、mock、client）
├── unit/
│   ├── test_device_manager.py
│   ├── test_event_bus.py
│   ├── test_repository.py
│   └── test_spec_manager.py
└── api/
    ├── test_devices.py
    ├── test_discovery.py
    └── test_health.py
```

### 运行命令

```bash
cd backend
uv run pytest                    # 全部测试
uv run pytest tests/unit/        # 仅单元测试
uv run pytest tests/api/         # 仅 API 测试
uv run pytest -v --tb=short      # 详细输出
uv run pytest --cov=app          # 覆盖率报告
```

---

## QA-B：前端测试

### 技术栈

| 库 | 用途 |
|---|---|
| vitest | 单元/组件测试 |
| @testing-library/react | React 组件测试 |
| msw (Mock Service Worker) | Mock API 请求 |
| Playwright（可选） | 端到端测试 |

### 测试策略

#### 1. 组件测试（`src/__tests__/`）

```typescript
// DeviceCard 测试
test('显示设备名称和 IP', () => {})
test('在线设备显示绿色状态点', () => {})
test('离线设备显示灰色状态点', () => {})
test('点击删除按钮触发 onDelete', () => {})

// AddDeviceDialog 测试
test('提交表单调用 onSubmit', () => {})
test('IP 和 token 为必填', () => {})
test('loading 状态禁用提交按钮', () => {})

// DashboardPage 测试
test('加载中显示 loading', () => {})
test('无设备显示空状态', () => {})
test('有设备显示设备网格', () => {})

// DebugPage 测试
test('选择设备和操作后发送请求', () => {})
test('响应结果显示为格式化 JSON', () => {})
```

#### 2. API Mock（MSW）

```typescript
import { http, HttpResponse } from 'msw'
import { setupServer } from 'msw/node'

const handlers = [
  http.get('/api/devices', () => {
    return HttpResponse.json([
      { id: 'test1', name: '测试灯', ip: '192.168.1.100', is_online: true, ... }
    ])
  }),
  http.post('/api/devices', async ({ request }) => {
    const body = await request.json()
    return HttpResponse.json({ id: 'new1', ...body })
  }),
]

export const server = setupServer(...handlers)
```

#### 3. 响应式测试

每个页面组件需要在两种视口下测试：
- 移动端：375px 宽度
- 桌面：1280px 宽度

重点检查：
- 侧边栏在移动端是否隐藏，底部 Tab 是否显示
- 设备网格在不同宽度下的列数
- 弹窗在小屏幕上是否可用

### 测试目录

```
frontend/src/__tests__/
├── setup.ts               # 测试环境配置
├── mocks/
│   └── handlers.ts        # MSW mock handlers
├── components/
│   ├── DeviceCard.test.tsx
│   ├── AddDeviceDialog.test.tsx
│   └── AppShell.test.tsx
└── pages/
    ├── DashboardPage.test.tsx
    ├── DiscoveryPage.test.tsx
    └── DebugPage.test.tsx
```

### 运行命令

```bash
cd frontend
pnpm vitest              # 监听模式
pnpm vitest run          # 单次运行
pnpm vitest --coverage   # 覆盖率
```

---

## 通用测试原则

1. **每个 API 端点至少一个正常路径 + 一个异常路径测试**
2. **Mock 边界在 `device_comm`**：后端测试 mock 这一层，不 mock 更上层
3. **测试命名用中文描述行为**：`test_设备不存在时返回404`
4. **测试之间互相独立**：每个测试用例使用独立的数据库/状态
5. **关注接口契约**：测试的预期值从 `api-contract.md` 推导，不是从实现代码反推
