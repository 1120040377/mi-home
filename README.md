# Mi-Home

A private LAN control platform for Xiaomi smart devices. Manage, control, and monitor your devices locally — minimizing cloud dependency.

[中文文档](README_CN.md)

## Tech Stack

| Layer | Technology |
|-------|------------|
| Frontend | React 19 + TypeScript + Tailwind CSS 4 + Vite 8 |
| State | Zustand + TanStack React Query |
| Backend | Python 3.13 + FastAPI |
| Database | SQLite (aiosqlite) |
| Realtime | WebSocket |

## Features

- **Device Management** — Add, edit, and delete Xiaomi IoT devices via IP + Token
- **LAN Discovery** — Auto-scan the local network for Xiaomi devices
- **Cloud Import** — Login to Xiaomi account to retrieve device tokens and metadata (QR code / password)
- **Realtime Control** — Set properties, call actions, receive status updates via WebSocket
- **MIoT Spec** — Parse device specs from miot-spec.org, dynamically generate control panels

## Quick Start

### Backend

```bash
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Runs on `http://localhost:8000` by default.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The dev server proxies `/api` and `/ws` requests to the backend automatically.

## Project Structure

```
├── backend/
│   └── app/
│       ├── api/          # REST & WebSocket endpoints
│       ├── core/         # Device management, communication, event bus
│       ├── db/           # Database models & initialization
│       └── config.py     # Environment variable config
├── frontend/
│   └── src/
│       ├── pages/        # Dashboard, Discovery, Debug, Settings
│       ├── components/   # Device cards, controls, dialogs
│       ├── hooks/        # useDevices, useWebSocket, etc.
│       └── stores/       # Zustand state management
├── docs/team/            # Team collaboration docs & API contracts
└── data/                 # Runtime data (SQLite, device cache)
```

## Configuration

Configured via environment variables (prefix `MIHOME_`):

| Variable | Default | Description |
|----------|---------|-------------|
| `MIHOME_POLL_INTERVAL` | 30 | Device polling interval (seconds) |
| `MIHOME_SPEC_CACHE_TTL` | 86400 | MIoT spec cache TTL (seconds) |

## License

MIT
