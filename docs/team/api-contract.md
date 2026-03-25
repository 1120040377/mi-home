# Mi-Home 前后端接口契约

> 本文档是前后端协作的唯一真相来源。任何接口变更必须先更新此文档，再通知对方。

## 基础信息

- 后端地址：`http://localhost:8000`
- 前端开发代理：Vite `server.proxy` 将 `/api` 和 `/ws` 转发到后端
- 数据格式：JSON
- 编码：UTF-8

---

## 通用响应格式

### 命令结果（控制类接口统一返回）

```typescript
interface CommandResult {
  success: boolean
  data?: any          // 成功时返回的数据
  error?: string      // 失败时的错误信息
}
```

### 错误响应（CRUD 类接口）

```json
{ "detail": "Device not found" }
```

HTTP 状态码：`404` / `422` / `500`

---

## 1. 设备管理

### 1.1 获取设备列表

```
GET /api/devices
```

**响应** `200 OK`

```typescript
interface Device {
  id: string              // 设备 ID（8位短 UUID）
  name: string            // 设备名称
  ip: string              // IP 地址
  token: string           // 设备 token（32位 hex）
  model: string           // 设备型号，如 "yeelink.light.strip2"
  device_type: string     // 设备类型："light" | "switch" | "sensor" | "unknown"
  is_online: boolean      // 是否在线
  last_seen: string | null // 最后在线时间 ISO8601
  last_state_json: string // 最后已知状态 JSON 字符串
  created_at: string      // 创建时间 ISO8601
  updated_at: string      // 更新时间 ISO8601
}

type Response = Device[]
```

### 1.2 获取单个设备

```
GET /api/devices/{device_id}
```

**响应** `200 OK` → `Device`
**错误** `404` → 设备不存在

### 1.3 添加设备

```
POST /api/devices
```

**请求体**

```typescript
interface DeviceCreate {
  ip: string        // 必填
  token: string     // 必填，32位 hex
  model?: string    // 选填，不填则后端自动探测
  name?: string     // 选填，不填则用 model 或默认名
}
```

**响应** `200 OK` → `Device`

### 1.4 更新设备

```
PATCH /api/devices/{device_id}
```

**请求体**

```typescript
interface DeviceUpdate {
  name?: string
  ip?: string
  token?: string
}
```

**响应** `200 OK` → `Device`

### 1.5 删除设备

```
DELETE /api/devices/{device_id}
```

**响应** `200 OK` → `{ "ok": true }`

---

## 2. 设备控制

### 2.1 查询设备状态

```
GET /api/devices/{device_id}/status
```

**响应** → `CommandResult`

`data` 为设备当前缓存状态的 key-value 对象，key 格式 `"{siid}-{piid}"`：

```json
{
  "success": true,
  "data": { "2-1": true, "2-2": 80 }
}
```

### 2.2 设置属性

```
POST /api/devices/{device_id}/properties
```

**请求体**

```typescript
interface PropertySet {
  siid: number        // Service ID
  piid: number        // Property ID
  value: number | string | boolean
}
```

**响应** → `CommandResult`

### 2.3 调用动作

```
POST /api/devices/{device_id}/action
```

**请求体**

```typescript
interface ActionCall {
  siid: number
  aiid: number        // Action ID
  params?: any[]      // 动作参数，可选
}
```

**响应** → `CommandResult`

---

## 3. 设备发现

### 3.1 局域网扫描

```
POST /api/discovery/lan
```

**响应** → `CommandResult`

```json
{
  "success": true,
  "data": {
    "devices": [
      { "ip": "192.168.1.100", "device_id": "12345678", "token": null },
      { "ip": "192.168.1.101", "device_id": "87654321", "token": "aabb..." }
    ],
    "count": 2
  }
}
```

`token` 为 `null` 表示需要通过云端获取。

---

## 4. 云端（Phase 2）

### 4.1 登录

```
POST /api/cloud/login
```

**请求体**

```typescript
interface CloudLogin {
  username: string    // 小米账号（手机号/邮箱）
  password: string    // 密码
  region?: string     // "cn" | "sg" | "us" | "de" | "ru"，默认 "cn"
}
```

**响应** → `CommandResult`（`data` 包含登录状态）

### 4.2 获取云端设备列表

```
GET /api/cloud/devices
```

**响应** → `CommandResult`

```json
{
  "success": true,
  "data": {
    "devices": [
      {
        "did": "12345678",
        "name": "客厅灯",
        "model": "yeelink.light.strip2",
        "ip": "192.168.1.100",
        "token": "aabbccdd...",
        "is_online": true
      }
    ]
  }
}
```

### 4.3 导入设备

```
POST /api/cloud/import
```

**请求体**

```typescript
interface CloudImport {
  device_ids: string[]   // 从云端列表中选择要导入的设备 did
}
```

**响应** → `CommandResult`

### 4.4 登出

```
POST /api/cloud/logout
```

**响应** → `CommandResult`

---

## 5. MIoT 规格

### 5.1 获取设备规格

```
GET /api/specs/{model}
```

**响应** `200 OK`

```typescript
interface DeviceSpec {
  type: string              // URN 类型
  description: string       // 设备描述
  services: MiotService[]
}

interface MiotService {
  iid: number
  type: string
  description: string
  properties: MiotProperty[]
  actions: MiotAction[]
}

interface MiotProperty {
  iid: number
  description: string
  format: string            // "bool" | "uint8" | "uint16" | "uint32" | "int32" | "float" | "string"
  access: string[]          // ["read"] | ["read", "write"] | ["read", "write", "notify"]
  value_range?: { min: number; max: number; step: number }
  value_list?: { value: number; description: string }[]
  unit?: string             // "percentage" | "celsius" | "seconds" | ""
}

interface MiotAction {
  iid: number
  description: string
  in_params: { piid: number; description: string }[]
  out_params: { piid: number; description: string }[]
}
```

---

## 6. WebSocket 实时推送

### 连接

```
WS /ws/devices
```

### 服务端 → 客户端 消息

```typescript
// 状态更新
{ "type": "state_update", "device_id": "abc123", "data": { "siid": 2, "piid": 1, "value": true } }

// 设备上线
{ "type": "online", "device_id": "abc123", "data": {} }

// 设备离线
{ "type": "offline", "device_id": "abc123", "data": {} }

// 心跳（每 30s）
{ "type": "ping" }
```

---

## 7. 健康检查

```
GET /api/health
```

**响应**

```json
{ "status": "ok", "devices_count": 3 }
```
