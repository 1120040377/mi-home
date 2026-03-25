import asyncio
import logging
import socket
import struct
import time
import traceback

from fastapi import APIRouter

from app.models.schemas import CommandResult

router = APIRouter(prefix="/api/discovery", tags=["discovery"])

logger = logging.getLogger(__name__)

MIIO_PORT = 54321
HANDSHAKE_PACKET = bytes.fromhex(
    "21310020ffffffffffffffffffffffffffffffffffffffffffffffffffffffff"
)


def _get_broadcast_addresses() -> list[str]:
    """Get broadcast addresses from all valid network interfaces."""
    addrs = []
    try:
        import netifaces

        for iface in netifaces.interfaces():
            iface_addrs = netifaces.ifaddresses(iface)
            if netifaces.AF_INET in iface_addrs:
                for a in iface_addrs[netifaces.AF_INET]:
                    ip = a.get("addr", "")
                    bcast = a.get("broadcast")
                    if ip.startswith("127.") or ip.startswith("169.254."):
                        continue
                    if bcast:
                        addrs.append(bcast)
    except Exception as e:
        logger.warning("netifaces unavailable, using fallback: %s", e)

    if not addrs:
        addrs = ["192.168.31.255", "192.168.1.255", "255.255.255.255"]
    elif "255.255.255.255" not in addrs:
        addrs.append("255.255.255.255")
    return addrs


def _parse_response(data: bytes, addr: tuple, found: dict):
    if len(data) >= 32 and data[:2] == b"\x21\x31":
        device_id = struct.unpack(">I", data[8:12])[0]
        token = data[16:32].hex()
        is_token_available = token != "0" * 32 and token != "f" * 32
        did_str = str(device_id)
        if did_str not in found:
            found[did_str] = {
                "ip": addr[0],
                "device_id": did_str,
                "token": token if is_token_available else None,
            }


def _scan(timeout: float) -> list[dict]:
    """Synchronous LAN scan — runs in a thread."""
    found = {}
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)

    try:
        broadcast_addrs = _get_broadcast_addresses()
        print(f"[discovery] Broadcasting to: {broadcast_addrs}", flush=True)

        deadline = time.monotonic() + timeout

        # Send handshake 3 times with short gaps, collecting responses in between
        for attempt in range(3):
            for addr in broadcast_addrs:
                try:
                    sock.sendto(HANDSHAKE_PACKET, (addr, MIIO_PORT))
                except OSError as e:
                    print(f"[discovery] Send to {addr} failed: {e}", flush=True)

            # Drain responses for 0.5s
            drain_until = time.monotonic() + 0.5
            while time.monotonic() < drain_until:
                sock.settimeout(max(0.05, drain_until - time.monotonic()))
                try:
                    data, remote = sock.recvfrom(1024)
                    _parse_response(data, remote, found)
                except socket.timeout:
                    break
                except OSError:
                    break

        # Continue collecting until deadline
        while time.monotonic() < deadline:
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                break
            sock.settimeout(min(remaining, 1.0))
            try:
                data, remote = sock.recvfrom(1024)
                _parse_response(data, remote, found)
            except socket.timeout:
                continue
            except OSError:
                break

        print(f"[discovery] Complete: {len(found)} devices found", flush=True)
    except Exception:
        traceback.print_exc()
    finally:
        sock.close()

    return list(found.values())


async def lan_scan(timeout: float = 5.0) -> list[dict]:
    """Scan LAN for miio devices via UDP broadcast on all interfaces."""
    return await asyncio.get_event_loop().run_in_executor(None, _scan, timeout)


@router.post("/lan", response_model=CommandResult)
async def discover_lan():
    try:
        devices = await lan_scan()
        return CommandResult(
            success=True, data={"devices": devices, "count": len(devices)}
        )
    except Exception as e:
        logger.error("LAN scan failed: %s", e)
        return CommandResult(success=False, error=str(e))
