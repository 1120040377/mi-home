import { apiFetch } from './client'

export interface Device {
  id: string
  name: string
  ip: string
  token: string
  model: string
  device_type: string
  is_online: boolean
  last_seen: string | null
  last_state_json: string
  created_at: string
  updated_at: string
}

export interface CommandResult {
  success: boolean
  data?: Record<string, unknown> | unknown[] | null
  error?: string | null
}

export interface DeviceCreate {
  ip: string
  token: string
  model?: string
  name?: string
}

export interface PropertySet {
  siid: number
  piid: number
  value: number | string | boolean
}

export interface ActionCall {
  siid: number
  aiid: number
  params?: unknown[]
}

// --- MIoT Spec Types ---

export interface MiotValueRange {
  min: number
  max: number
  step: number
}

export interface MiotEnumValue {
  value: number
  description: string
  description_en?: string
}

export interface MiotProperty {
  iid: number
  description: string
  description_en?: string
  format: string
  access: string[]
  value_range?: MiotValueRange
  value_list?: MiotEnumValue[]
  unit?: string
}

export interface MiotAction {
  iid: number
  description: string
  description_en?: string
  in_params: unknown[]
  out_params: unknown[]
}

export interface MiotService {
  iid: number
  type: string
  description: string
  description_en?: string
  properties: MiotProperty[]
  actions: MiotAction[]
}

export interface DeviceSpec {
  type: string
  description: string
  description_en?: string
  services: MiotService[]
}

// --- API ---

export const specApi = {
  get: (model: string) => apiFetch<DeviceSpec>(`/specs/${model}`),
}

export const deviceApi = {
  list: () => apiFetch<Device[]>('/devices'),

  get: (id: string) => apiFetch<Device>(`/devices/${id}`),

  create: (data: DeviceCreate) =>
    apiFetch<Device>('/devices', {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  update: (id: string, data: Partial<DeviceCreate>) =>
    apiFetch<Device>(`/devices/${id}`, {
      method: 'PATCH',
      body: JSON.stringify(data),
    }),

  delete: (id: string) =>
    apiFetch<{ ok: boolean }>(`/devices/${id}`, { method: 'DELETE' }),

  getStatus: (id: string) =>
    apiFetch<CommandResult>(`/devices/${id}/status`),

  setProperty: (id: string, data: PropertySet) =>
    apiFetch<CommandResult>(`/devices/${id}/properties`, {
      method: 'POST',
      body: JSON.stringify(data),
    }),

  callAction: (id: string, data: ActionCall) =>
    apiFetch<CommandResult>(`/devices/${id}/action`, {
      method: 'POST',
      body: JSON.stringify(data),
    }),
}

export const discoveryApi = {
  scanLan: () =>
    apiFetch<CommandResult>('/discovery/lan', { method: 'POST' }),
}

// --- Cloud API (Phase 2) ---

export interface CloudDevice {
  did: string
  name: string
  model: string
  ip: string
  token: string
  is_online: boolean
  mac?: string
}

export interface MergedCloudDevice {
  did: string
  name: string
  model: string
  ip: string
  token: string
  mac: string
  lan_found: boolean
  has_ip: boolean
  has_token: boolean
}

export const cloudApi = {
  // Login status
  getStatus: () =>
    apiFetch<CommandResult>('/cloud/status'),

  // QR code login
  qrStart: () =>
    apiFetch<CommandResult>('/cloud/qr/start', { method: 'POST' }),

  qrPoll: () =>
    apiFetch<CommandResult>('/cloud/qr/poll'),

  // Password login
  login: (data: { username: string; password: string; region?: string }) =>
    apiFetch<CommandResult>('/cloud/login', { method: 'POST', body: JSON.stringify(data) }),

  // Devices
  getDevices: () =>
    apiFetch<CommandResult>('/cloud/devices'),

  autoImport: (region: string = 'cn') =>
    apiFetch<CommandResult>(`/cloud/auto-import?region=${region}`, { method: 'POST' }),

  importDevices: (device_ids: string[]) =>
    apiFetch<CommandResult>('/cloud/import', { method: 'POST', body: JSON.stringify({ device_ids }) }),

  logout: () =>
    apiFetch<CommandResult>('/cloud/logout', { method: 'POST' }),
}
