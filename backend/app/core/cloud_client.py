"""Xiaomi cloud client for login and device list retrieval.

Supports:
1. QR code scan login (recommended, avoids captcha/2FA)
2. Direct username/password login
3. Token-based login using saved session
4. RC4-encrypted API calls for device list (same as token_extractor)
"""

import asyncio
import base64
import hashlib
import hmac
import json
import logging
import os
import random
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Optional

import requests

logger = logging.getLogger(__name__)

try:
    from Crypto.Cipher import ARC4
except ModuleNotFoundError:
    try:
        from Cryptodome.Cipher import ARC4
    except ModuleNotFoundError:
        ARC4 = None
        logger.warning("pycryptodome not installed, RC4 encrypted API unavailable")

_executor = ThreadPoolExecutor(max_workers=2)

TOKEN_FILE = Path("./data/cloud_token.json")
CLOUD_DEVICES_FILE = Path("./data/cloud_devices.json")

AUTH_URL = "https://account.xiaomi.com/pass/serviceLogin"
AUTH2_URL = "https://account.xiaomi.com/pass/serviceLoginAuth2"
QR_LOGIN_URL = "https://account.xiaomi.com/longPolling/loginUrl"

SERVERS = ["cn", "de", "us", "ru", "tw", "sg", "in", "i2"]


def _generate_agent():
    agent_id = "".join(chr(random.randint(65, 69)) for _ in range(13))
    random_text = "".join(chr(random.randint(97, 122)) for _ in range(18))
    return f"{random_text}-{agent_id} APP/com.xiaomi.mihome APPV/10.5.201"


def _generate_device_id():
    return "".join(chr(random.randint(97, 122)) for _ in range(6))


def _generate_nonce(millis):
    nonce_bytes = os.urandom(8) + (int(millis / 60000)).to_bytes(4, byteorder="big")
    return base64.b64encode(nonce_bytes).decode()


def _signed_nonce(ssecurity, nonce):
    hash_object = hashlib.sha256(
        base64.b64decode(ssecurity) + base64.b64decode(nonce)
    )
    return base64.b64encode(hash_object.digest()).decode("utf-8")


def _encrypt_rc4(password, payload):
    if ARC4 is None:
        raise RuntimeError("pycryptodome is required for encrypted API calls")
    r = ARC4.new(base64.b64decode(password))
    r.encrypt(bytes(1024))
    return base64.b64encode(r.encrypt(payload.encode())).decode()


def _decrypt_rc4(password, payload):
    if ARC4 is None:
        raise RuntimeError("pycryptodome is required for encrypted API calls")
    r = ARC4.new(base64.b64decode(password))
    r.encrypt(bytes(1024))
    return r.encrypt(base64.b64decode(payload))


def _generate_enc_signature(url, method, signed_nonce, params):
    signature_params = [str(method).upper(), url.split("com")[1].replace("/app/", "/")]
    for k, v in params.items():
        signature_params.append(f"{k}={v}")
    signature_params.append(signed_nonce)
    signature_string = "&".join(signature_params)
    return base64.b64encode(
        hashlib.sha1(signature_string.encode("utf-8")).digest()
    ).decode()


def _generate_enc_params(url, method, signed_nonce, nonce, params, ssecurity):
    params["rc4_hash__"] = _generate_enc_signature(url, method, signed_nonce, params)
    for k, v in params.items():
        params[k] = _encrypt_rc4(signed_nonce, v)
    params.update({
        "signature": _generate_enc_signature(url, method, signed_nonce, params),
        "ssecurity": ssecurity,
        "_nonce": nonce,
    })
    return params


def _get_api_url(country):
    return "https://" + ("" if country == "cn" else (country + ".")) + "api.io.mi.com/app"


def _to_json(response_text):
    return json.loads(response_text.replace("&&&START&&&", ""))


class CloudClient:
    """Xiaomi cloud client with async interface."""

    def __init__(self):
        self._agent = _generate_agent()
        self._device_id = _generate_device_id()
        self._ssecurity: str | None = None
        self._user_id: str | None = None
        self._service_token: str | None = None
        self._session: requests.Session | None = None
        self._devices_cache: list[dict] = []
        self._region: str = "cn"
        # QR login state
        self._qr_url: str | None = None
        self._login_url: str | None = None
        self._lp_url: str | None = None
        self._qr_timeout: int = 120
        # Restore saved session on startup
        self._restore_token()

    def _restore_token(self):
        """Restore saved session tokens from disk on startup."""
        if not TOKEN_FILE.exists():
            return
        try:
            saved = json.loads(TOKEN_FILE.read_text(encoding="utf-8"))
            uid = saved.get("user_id")
            ss = saved.get("ssecurity")
            st = saved.get("service_token")
            if uid and ss and st:
                self._user_id = str(uid)
                self._ssecurity = ss
                self._service_token = st
                self._session = requests.Session()
                logger.info("Restored cloud session for user %s", self._user_id)
        except Exception as e:
            logger.warning("Failed to restore saved token: %s", e)

    @property
    def is_logged_in(self) -> bool:
        return self._service_token is not None and self._ssecurity is not None

    # ── QR Code Login ──────────────────────────────────────

    async def qr_start(self) -> dict:
        """Step 1: Get QR code URL and long-polling URL."""
        loop = asyncio.get_running_loop()

        def _start():
            session = requests.Session()
            session.cookies.set("sdkVersion", "accountsdk-18.8.15", domain="mi.com")
            session.cookies.set("sdkVersion", "accountsdk-18.8.15", domain="xiaomi.com")
            session.cookies.set("deviceId", self._device_id, domain="mi.com")
            session.cookies.set("deviceId", self._device_id, domain="xiaomi.com")

            params = {
                "_qrsize": "480",
                "qs": "%3Fsid%3Dxiaomiio%26_json%3Dtrue",
                "callback": "https://sts.api.io.mi.com/sts",
                "_hasLogo": "false",
                "sid": "xiaomiio",
                "serviceParam": "",
                "_locale": "en_GB",
                "_dc": str(int(time.time() * 1000)),
            }
            resp = session.get(QR_LOGIN_URL, params=params, headers={
                "User-Agent": self._agent,
            })
            if resp.status_code != 200:
                raise RuntimeError(f"获取 QR 码失败: HTTP {resp.status_code}")

            data = _to_json(resp.text)
            if "qr" not in data:
                raise RuntimeError(f"获取 QR 码失败: {data}")

            self._session = session
            self._qr_url = data["qr"]
            self._login_url = data["loginUrl"]
            self._lp_url = data["lp"]
            self._qr_timeout = data.get("timeout", 120)

            return {
                "qr_url": self._qr_url,
                "login_url": self._login_url,
                "timeout": self._qr_timeout,
            }

        return await loop.run_in_executor(_executor, _start)

    async def qr_poll(self) -> dict:
        """Step 2: Long-poll waiting for QR scan. Returns status."""
        loop = asyncio.get_running_loop()

        def _poll():
            if not self._lp_url or not self._session:
                raise RuntimeError("请先调用 qr_start")

            try:
                resp = self._session.get(self._lp_url, timeout=15, headers={
                    "User-Agent": self._agent,
                })
            except requests.exceptions.Timeout:
                return {"status": "waiting"}
            except requests.exceptions.RequestException as e:
                return {"status": "error", "error": str(e)}

            if resp.status_code != 200:
                return {"status": "waiting"}

            # Scan successful
            data = _to_json(resp.text)
            self._user_id = str(data["userId"])
            self._ssecurity = data["ssecurity"]
            location = data.get("location")

            if not location:
                return {"status": "error", "error": "未获取到 location"}

            # Follow location to get serviceToken
            resp2 = self._session.get(location, headers={
                "User-Agent": self._agent,
                "Content-Type": "application/x-www-form-urlencoded",
            })
            if resp2.status_code != 200:
                return {"status": "error", "error": f"获取 serviceToken 失败: HTTP {resp2.status_code}"}

            self._service_token = resp2.cookies.get("serviceToken")
            if not self._service_token:
                # Try from session cookies
                for cookie in self._session.cookies:
                    if cookie.name == "serviceToken":
                        self._service_token = cookie.value
                        break

            if not self._service_token:
                return {"status": "error", "error": "无法获取 serviceToken"}

            # Install cookies for API calls
            self._install_cookies()

            # Save token
            _save_token({
                "user_id": self._user_id,
                "ssecurity": self._ssecurity,
                "service_token": self._service_token,
            })

            return {"status": "success", "user_id": self._user_id}

        return await loop.run_in_executor(_executor, _poll)

    # ── Password Login ─────────────────────────────────────

    async def login(self, username: str, password: str, region: str = "cn") -> bool:
        """Login via username/password."""
        self._region = region
        loop = asyncio.get_running_loop()

        def _do_login():
            # Try loading saved token first
            if TOKEN_FILE.exists():
                try:
                    saved = json.loads(TOKEN_FILE.read_text())
                    if saved.get("service_token") and saved.get("ssecurity"):
                        self._user_id = saved["user_id"]
                        self._ssecurity = saved["ssecurity"]
                        self._service_token = saved["service_token"]
                        self._session = requests.Session()
                        self._install_cookies()
                        logger.info("Loaded saved cloud session")
                        return True
                except Exception as e:
                    logger.warning("Failed to load saved token: %s", e)

            # Direct login
            session = requests.Session()
            session.cookies.set("sdkVersion", "accountsdk-18.8.15", domain="mi.com")
            session.cookies.set("sdkVersion", "accountsdk-18.8.15", domain="xiaomi.com")
            session.cookies.set("deviceId", self._device_id, domain="mi.com")
            session.cookies.set("deviceId", self._device_id, domain="xiaomi.com")

            headers = {
                "User-Agent": self._agent,
                "Content-Type": "application/x-www-form-urlencoded",
            }

            # Step 1
            resp = session.get(AUTH_URL, params={"sid": "xiaomiio", "_json": "true"}, headers=headers)
            data = _to_json(resp.text)
            sign = data.get("_sign")
            if not sign:
                if "ssecurity" in data:
                    # Already logged in via cookies
                    self._ssecurity = data["ssecurity"]
                    self._user_id = str(data["userId"])
                    location = data.get("location")
                    if location:
                        resp = session.get(location, headers=headers)
                        self._service_token = resp.cookies.get("serviceToken")
                        self._session = session
                        self._install_cookies()
                        _save_token({"user_id": self._user_id, "ssecurity": self._ssecurity, "service_token": self._service_token})
                        return True
                raise RuntimeError("无法获取登录签名")

            # Step 2
            pwd_hash = hashlib.md5(password.encode()).hexdigest().upper()
            fields = {
                "sid": "xiaomiio",
                "hash": pwd_hash,
                "callback": "https://sts.api.io.mi.com/sts",
                "qs": "%3Fsid%3Dxiaomiio%26_json%3Dtrue",
                "user": username,
                "_sign": sign,
                "_json": "true",
            }
            resp = session.post(AUTH2_URL, headers=headers, params=fields, allow_redirects=False)
            data = _to_json(resp.text)

            if data.get("captchaUrl"):
                raise RuntimeError("需要验证码。请使用扫码登录或运行 token_extractor。")
            if data.get("notificationUrl"):
                raise RuntimeError("需要二步验证。请使用扫码登录或运行 token_extractor。")

            ssecurity = data.get("ssecurity")
            if not ssecurity or len(str(ssecurity)) <= 4:
                raise RuntimeError(f"登录失败: {data.get('desc', 'Unknown error')}")

            self._ssecurity = ssecurity
            self._user_id = str(data.get("userId", ""))
            location = data.get("location")

            if not location:
                raise RuntimeError("需要安全验证。请使用扫码登录。")

            # Step 3
            resp = session.get(location, headers=headers)
            self._service_token = resp.cookies.get("serviceToken")
            if not self._service_token:
                raise RuntimeError("无法获取 serviceToken")

            self._session = session
            self._install_cookies()
            _save_token({"user_id": self._user_id, "ssecurity": self._ssecurity, "service_token": self._service_token})
            return True

        try:
            await loop.run_in_executor(_executor, _do_login)
            logger.info("Cloud login successful (region=%s)", region)
            return True
        except Exception as e:
            logger.error("Cloud login failed: %s", e)
            self._service_token = None
            self._ssecurity = None
            raise

    # ── Device List (RC4 encrypted API) ────────────────────

    async def fetch_devices(self, region: str = "cn") -> list[dict]:
        """Fetch devices using RC4-encrypted API (same as token_extractor)."""
        if not self.is_logged_in:
            raise RuntimeError("Not logged in")

        loop = asyncio.get_running_loop()

        def _fetch():
            # Get homes first
            homes_url = _get_api_url(region) + "/v2/homeroom/gethome"
            homes_params = {
                "data": '{"fg": true, "fetch_share": true, "fetch_share_dev": true, "limit": 300, "app_ver": 7}'
            }
            homes_result = self._execute_api_call(homes_url, homes_params)

            all_devices = []
            if homes_result and "result" in homes_result:
                for home in homes_result["result"].get("homelist", []):
                    home_id = home["id"]
                    # Get devices for each home
                    dev_url = _get_api_url(region) + "/v2/home/home_device_list"
                    dev_params = {
                        "data": json.dumps({
                            "home_owner": int(self._user_id or 0),
                            "home_id": int(home_id),
                            "limit": 200,
                            "get_split_device": True,
                            "support_smart_home": True,
                        })
                    }
                    dev_result = self._execute_api_call(dev_url, dev_params)
                    if dev_result and "result" in dev_result:
                        device_info = dev_result["result"].get("device_info") or []
                        for dev in device_info:
                            all_devices.append(dev)

            # Also check shared devices
            cnt_url = _get_api_url(region) + "/v2/user/get_device_cnt"
            cnt_params = {"data": '{ "fetch_own": true, "fetch_share": true}'}
            cnt_result = self._execute_api_call(cnt_url, cnt_params)
            if cnt_result and "result" in cnt_result:
                for share in cnt_result["result"].get("share", {}).get("share_family", []):
                    share_home_id = share["home_id"]
                    share_owner = share["home_owner"]
                    dev_url = _get_api_url(region) + "/v2/home/home_device_list"
                    dev_params = {
                        "data": json.dumps({
                            "home_owner": int(share_owner),
                            "home_id": int(share_home_id),
                            "limit": 200,
                            "get_split_device": True,
                            "support_smart_home": True,
                        })
                    }
                    dev_result = self._execute_api_call(dev_url, dev_params)
                    if dev_result and "result" in dev_result:
                        device_info = dev_result["result"].get("device_info") or []
                        for dev in device_info:
                            all_devices.append(dev)

            return all_devices

        try:
            raw_devices = await loop.run_in_executor(_executor, _fetch)
            # Deduplicate by did
            seen = set()
            self._devices_cache = []
            for dev in raw_devices:
                did = str(dev.get("did", ""))
                if did in seen:
                    continue
                seen.add(did)
                self._devices_cache.append({
                    "did": did,
                    "name": dev.get("name", ""),
                    "model": dev.get("model", ""),
                    "ip": dev.get("localip", ""),
                    "token": dev.get("token", ""),
                    "is_online": dev.get("isOnline", False),
                    "mac": dev.get("mac", ""),
                })

            # Save to file as cache
            CLOUD_DEVICES_FILE.parent.mkdir(parents=True, exist_ok=True)
            CLOUD_DEVICES_FILE.write_text(
                json.dumps(self._devices_cache, indent=2, ensure_ascii=False),
                encoding="utf-8",
            )
            logger.info("Fetched %d devices from cloud (region=%s), saved to %s",
                        len(self._devices_cache), region, CLOUD_DEVICES_FILE)
            return self._devices_cache
        except Exception as e:
            logger.error("Failed to fetch devices: %s", e)
            raise

    async def get_devices(self, region: Optional[str] = None) -> list[dict]:
        if region is not None:
            return await self.fetch_devices(region)
        if self._devices_cache:
            return self._devices_cache
        return await self.fetch_devices(self._region)

    async def logout(self):
        self._service_token = None
        self._ssecurity = None
        self._user_id = None
        self._session = None
        self._devices_cache = []
        # Remove saved token file
        try:
            if TOKEN_FILE.exists():
                TOKEN_FILE.unlink()
        except Exception:
            pass
        logger.info("Cloud session cleared")

    # ── Internal ───────────────────────────────────────────

    def _install_cookies(self):
        if self._session and self._service_token:
            for d in [".api.io.mi.com", ".io.mi.com", ".mi.com"]:
                self._session.cookies.set("serviceToken", self._service_token, domain=d)
                self._session.cookies.set("yetAnotherServiceToken", self._service_token, domain=d)

    def _execute_api_call(self, url, params):
        """Execute RC4-encrypted API call (same method as token_extractor)."""
        if not self._session or not self._ssecurity or not self._service_token:
            return None

        headers = {
            "Accept-Encoding": "identity",
            "User-Agent": self._agent,
            "Content-Type": "application/x-www-form-urlencoded",
            "x-xiaomi-protocal-flag-cli": "PROTOCAL-HTTP2",
            "MIOT-ENCRYPT-ALGORITHM": "ENCRYPT-RC4",
        }
        cookies = {
            "userId": str(self._user_id),
            "yetAnotherServiceToken": str(self._service_token),
            "serviceToken": str(self._service_token),
            "locale": "en_GB",
            "timezone": "GMT+02:00",
            "is_daylight": "1",
            "dst_offset": "3600000",
            "channel": "MI_APP_STORE",
        }
        millis = round(time.time() * 1000)
        nonce = _generate_nonce(millis)
        snonce = _signed_nonce(self._ssecurity, nonce)
        fields = _generate_enc_params(url, "POST", snonce, nonce, dict(params), self._ssecurity)

        try:
            resp = self._session.post(url, headers=headers, cookies=cookies, params=fields)
            if resp.status_code == 200:
                decoded = _decrypt_rc4(_signed_nonce(self._ssecurity, fields["_nonce"]), resp.text)
                return json.loads(decoded)
        except Exception as e:
            logger.error("API call failed: %s %s", url, e)
        return None


def _save_token(token_data: dict):
    try:
        TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
        TOKEN_FILE.write_text(json.dumps(token_data, indent=2))
        logger.info("Saved cloud session token")
    except Exception as e:
        logger.warning("Failed to save token: %s", e)


# Singleton
cloud_client = CloudClient()
