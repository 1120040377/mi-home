import { http, HttpResponse } from 'msw'

const mockDevices = [
  {
    id: 'test1',
    name: '测试灯',
    ip: '192.168.1.100',
    token: 'a'.repeat(32),
    model: 'yeelink.light.test',
    device_type: 'light',
    is_online: true,
    last_seen: '2026-03-24T10:00:00Z',
    last_state_json: '{}',
    created_at: '2026-03-24T00:00:00Z',
    updated_at: '2026-03-24T00:00:00Z',
  },
  {
    id: 'test2',
    name: '测试插座',
    ip: '192.168.1.101',
    token: 'b'.repeat(32),
    model: 'cuco.plug.test',
    device_type: 'switch',
    is_online: false,
    last_seen: null,
    last_state_json: '{}',
    created_at: '2026-03-24T00:00:00Z',
    updated_at: '2026-03-24T00:00:00Z',
  },
]

export const handlers = [
  http.get('/api/devices', () => HttpResponse.json(mockDevices)),

  http.post('/api/devices', async ({ request }) => {
    const body = (await request.json()) as Record<string, unknown>
    return HttpResponse.json({
      id: 'new1',
      ...body,
      device_type: 'unknown',
      is_online: false,
      last_seen: null,
      last_state_json: '{}',
      created_at: '2026-03-24T00:00:00Z',
      updated_at: '2026-03-24T00:00:00Z',
    })
  }),

  http.delete('/api/devices/:id', () => HttpResponse.json({ ok: true })),

  http.get('/api/devices/:id/status', () =>
    HttpResponse.json({ success: true, data: { '2-1': true } }),
  ),

  http.post('/api/devices/:id/properties', () =>
    HttpResponse.json({ success: true, data: { code: 0 } }),
  ),

  http.get('/api/health', () =>
    HttpResponse.json({ status: 'ok', devices_count: 2 }),
  ),

  http.post('/api/discovery/lan', () =>
    HttpResponse.json({
      success: true,
      data: {
        devices: [{ ip: '192.168.1.200', device_id: '99999', token: null }],
        count: 1,
      },
    }),
  ),

  // 云端 API
  http.post('/api/cloud/login', async ({ request }) => {
    const body = (await request.json()) as Record<string, unknown>
    if (body.username && body.password) {
      return HttpResponse.json({ success: true, data: null, error: null })
    }
    return HttpResponse.json({ success: false, error: 'Invalid credentials' })
  }),

  http.get('/api/cloud/devices', () => {
    return HttpResponse.json({
      success: true,
      data: {
        devices: [
          { did: '12345678', name: '测试灯', model: 'yeelink.light.test', ip: '192.168.1.100', token: 'a'.repeat(32), is_online: true },
          { did: '87654321', name: '测试插座', model: 'cuco.plug.test', ip: '192.168.1.101', token: 'b'.repeat(32), is_online: false },
        ],
      },
    })
  }),

  http.post('/api/cloud/import', () => {
    return HttpResponse.json({ success: true, data: { imported: 1 } })
  }),

  http.post('/api/cloud/logout', () => {
    return HttpResponse.json({ success: true })
  }),

  // Spec API
  http.get('/api/specs/:model', () => {
    return HttpResponse.json({
      type: 'urn:miot-spec-v2:device:light:test',
      description: 'Test Light',
      services: [
        {
          iid: 2,
          type: 'urn:miot-spec-v2:service:light',
          description: 'Light',
          properties: [
            { iid: 1, description: 'Switch Status', format: 'bool', access: ['read', 'write', 'notify'] },
            { iid: 2, description: 'Brightness', format: 'uint8', access: ['read', 'write'], value_range: { min: 1, max: 100, step: 1 }, unit: 'percentage' },
          ],
          actions: [],
        },
      ],
    })
  }),
]
