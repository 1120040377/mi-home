"""Xiaomi cloud client for login and device list retrieval.

Uses direct Xiaomi API calls (no micloud dependency).
Two login strategies:
1. Direct username/password login
2. Token-based login using saved session from get_tokens.py
"""

import asyncio
import hashlib
import json
import logging
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Optional

import requests

logger = logging.getLogger(__name__)

_executor = ThreadPoolExecutor(max_workers=2)

# Token file path for persisting cloud session
TOKEN_FILE = Path("./data/cloud_token.json")

# Xiaomi cloud API endpoints
AUTH_URL = "https://account.xiaomi.com/pass/serviceLogin"
AUTH2_URL = "https://account.xiaomi.com/pass/serviceLoginAuth2"
DEVICE_LIST_URL = {
    "cn": "https://api.io.mi.com/app/home/device_list",
    "sg": "https://sg.api.io.mi.com/app/home/device_list",
    "us": "https://us.api.io.mi.com/app/home/device_list",
    "de": "https://de.api.io.mi.com/app/home/device_list",
    "ru": "https://ru.api.io.mi.com/app/home/device_list",
}
USER_AGENT = "Android-7.1.1-1.0.0-ONEPLUS A3010-136-ABCDEF123456789 APP/xiaomi.smarthome APPV/62830"


class CloudClient:
    """Xiaomi cloud client with async interface."""

    def __init__(self):
        self._session_info: dict | None = None
        self._devices_cache: list[dict] = []
        self._region: str = "cn"

    @property
    def is_logged_in(self) -> bool:
        return self._session_info is not None

    async def login(self, username: str, password: str, region: str = "cn") -> bool:
        """Login to Xiaomi cloud."""
        self._region = region
        loop = asyncio.get_running_loop()

        def _do_login():
            # Try loading saved token first
            if TOKEN_FILE.exists():
                try:
                    saved = json.loads(TOKEN_FILE.read_text())
                    if saved.get("username") == username and saved.get("service_token"):
                        logger.info("Loaded saved cloud session for %s", username)
                        return saved
                except Exception as e:
                    logger.warning("Failed to load saved token: %s", e)

            # Direct login via Xiaomi API
            session = requests.Session()
            session.headers.update({"User-Agent": USER_AGENT})

            # Step 1: Get sign
            params = {"sid": "xiaomiio", "_json": "true"}
            resp = session.get(AUTH_URL, params=params)
            data = json.loads(resp.text.replace("&&&START&&&", ""))
            sign = data.get("_sign")

            if not sign:
                raise RuntimeError("无法获取登录签名")

            # Step 2: Login
            pwd_hash = hashlib.md5(password.encode()).hexdigest().upper()
            login_data = {
                "sid": "xiaomiio",
                "_json": "true",
                "qs": "%3Fsid%3Dxiaomiio",
                "callback": "https://sts.api.io.mi.com/sts",
                "_sign": sign,
                "user": username,
                "hash": pwd_hash,
            }

            resp = session.post(AUTH2_URL, data=login_data)
            data = json.loads(resp.text.replace("&&&START&&&", ""))

            if data.get("code") != 0:
                desc = data.get("desc", data.get("description", "Unknown error"))
                if data.get("captchaUrl") or data.get("code") == 87001:
                    raise RuntimeError(
                        "登录被拦截（需要验证码）。\n"
                        "请先运行: cd backend && .venv/Scripts/python get_tokens.py"
                    )
                if data.get("notificationUrl"):
                    raise RuntimeError(
                        "需要二步验证。\n"
                        "请先运行: cd backend && .venv/Scripts/python get_tokens.py"
                    )
                raise RuntimeError(f"登录失败 (code={data.get('code')}): {desc}")

            location = data.get("location")
            ssecurity = data.get("ssecurity")
            user_id = str(data.get("userId", ""))

            if not location:
                raise RuntimeError(
                    "需要安全验证。\n"
                    "请先运行: cd backend && .venv/Scripts/python get_tokens.py"
                )

            # Step 3: Follow redirect to get service token
            resp = session.get(location)
            service_token = None
            for cookie in session.cookies:
                if cookie.name == "serviceToken":
                    service_token = cookie.value
                    break

            if not service_token:
                raise RuntimeError("无法获取 serviceToken")

            token_data = {
                "username": username,
                "user_id": user_id,
                "ssecurity": ssecurity,
                "service_token": service_token,
            }

            # Save token
            _save_token(token_data)
            return token_data

        try:
            self._session_info = await loop.run_in_executor(_executor, _do_login)
            logger.info("Cloud login successful (region=%s)", region)
            await self._fetch_devices(region)
            return True
        except Exception as e:
            logger.error("Cloud login failed: %s", e)
            self._session_info = None
            raise

    async def _fetch_devices(self, region: str = "cn"):
        """Fetch devices from cloud and cache them."""
        if not self._session_info:
            return

        loop = asyncio.get_running_loop()
        info = self._session_info

        def _do_fetch():
            url = DEVICE_LIST_URL.get(region, DEVICE_LIST_URL["cn"])
            session = requests.Session()
            session.headers.update({"User-Agent": USER_AGENT})

            data = {"getVirtualModel": False, "getHuamiDevices": 0}
            resp = session.post(url, data=json.dumps(data), headers={
                "Content-Type": "application/x-www-form-urlencoded",
                "Cookie": f"userId={info['user_id']};serviceToken={info['service_token']}",
            })

            result = resp.json()
            if result.get("code") != 0:
                raise RuntimeError(f"获取设备列表失败: {result.get('message', 'Unknown error')}")

            return result.get("result", {}).get("list", [])

        try:
            raw_devices = await loop.run_in_executor(_executor, _do_fetch)
            self._devices_cache = []
            for dev in raw_devices:
                if isinstance(dev, dict):
                    self._devices_cache.append({
                        "did": str(dev.get("did", "")),
                        "name": dev.get("name", ""),
                        "model": dev.get("model", ""),
                        "ip": dev.get("localip", dev.get("ip", "")),
                        "token": dev.get("token", ""),
                        "is_online": dev.get("isOnline", False),
                        "mac": dev.get("mac", ""),
                        "description": dev.get("desc", ""),
                    })
            logger.info("Fetched %d devices from cloud (region=%s)", len(self._devices_cache), region)
        except Exception as e:
            logger.error("Failed to fetch devices from cloud: %s", e)
            self._devices_cache = []

    async def get_devices(self, region: Optional[str] = None) -> list[dict]:
        """Return cached device list. Optionally re-fetch for a specific region."""
        if not self._session_info:
            raise RuntimeError("Not logged in")

        if region is not None:
            await self._fetch_devices(region)

        return self._devices_cache

    async def logout(self):
        """Clear cloud session."""
        self._session_info = None
        self._devices_cache = []
        logger.info("Cloud session cleared")


def _save_token(token_data: dict):
    """Save cloud session token to file."""
    try:
        TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
        TOKEN_FILE.write_text(json.dumps(token_data, indent=2))
        logger.info("Saved cloud session token")
    except Exception as e:
        logger.warning("Failed to save token: %s", e)


# Singleton
cloud_client = CloudClient()
