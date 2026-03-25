"""从米家 App 的云端获取所有设备 token。

使用方法：
  python get_tokens.py <小米账号> <密码> [区域]

如果直接登录被拦截（验证码），会尝试以下方案：
  1. 使用已保存的 session token
  2. 提示你手动获取 token 的方法
"""

import json
import sys
import os
import hashlib
import requests
import logging
from pathlib import Path

logging.basicConfig(level=logging.INFO, format="%(message)s")
logger = logging.getLogger(__name__)

DATA_DIR = Path("./data")
DATA_DIR.mkdir(exist_ok=True)
TOKEN_FILE = DATA_DIR / "cloud_token.json"
DEVICES_FILE = DATA_DIR / "cloud_devices.json"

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


def login_xiaomi(username: str, password: str) -> dict | None:
    """Login to Xiaomi cloud and return session info."""
    session = requests.Session()
    session.headers.update({
        "User-Agent": "Android-7.1.1-1.0.0-ONEPLUS A3010-136-ABCDEF123456789 APP/xiaomi.smarthome APPV/62830",
    })

    # Step 1: Get sign
    params = {"sid": "xiaomiio", "_json": "true"}
    resp = session.get(AUTH_URL, params=params)
    data = json.loads(resp.text.replace("&&&START&&&", ""))
    sign = data.get("_sign")

    if not sign:
        logger.error("无法获取登录签名")
        return None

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

    logger.info(f"Step 2 响应 code={data.get('code')}")
    logger.info(f"Step 2 完整响应: {json.dumps(data, indent=2, ensure_ascii=False)}")

    if data.get("code") != 0:
        desc = data.get("desc", data.get("description", "Unknown error"))
        captcha = data.get("captchaUrl")
        if captcha or data.get("code") == 87001:
            logger.error(f"登录被拦截（需要验证码）: {desc}")
            logger.info("")
            logger.info("解决方案：")
            logger.info("1. 打开浏览器访问: https://account.xiaomi.com")
            logger.info("2. 用同一个账号登录，完成验证码/短信验证")
            logger.info("3. 登录成功后，立即重新运行此脚本")
            return None
        logger.error(f"登录失败 (code={data.get('code')}): {desc}")
        return None

    # Step 3: Get service token
    location = data.get("location")
    ssecurity = data.get("ssecurity")
    user_id = str(data.get("userId", ""))

    # Handle notification / 2FA verification
    pass_token = data.get("passToken")
    notification_url = data.get("notificationUrl")
    if not location and notification_url:
        logger.info("")
        logger.info("=" * 50)
        logger.info("需要完成身份验证！")
        logger.info("=" * 50)
        logger.info("")
        logger.info("请在浏览器中打开以下链接，完成验证：")
        logger.info(notification_url)
        logger.info("")

        # Try to auto-open browser
        try:
            import webbrowser
            webbrowser.open(notification_url)
            logger.info("（已自动打开浏览器）")
        except Exception:
            pass

        logger.info("")
        input("验证完成后，按回车键继续...")
        logger.info("")

        if pass_token:
            # Method 1: Use passToken to call serviceLogin and get location
            logger.info("使用 passToken 换取 serviceToken...")
            session.cookies.set("passToken", pass_token, domain=".xiaomi.com")
            session.cookies.set("userId", user_id, domain=".xiaomi.com")

            service_login_url = f"https://account.xiaomi.com/pass/serviceLogin?sid=xiaomiio&_json=true"
            resp = session.get(service_login_url)
            raw = resp.text.replace("&&&START&&&", "")
            logger.info(f"serviceLogin 响应: {raw[:500]}")
            try:
                sdata = json.loads(raw)
                location = sdata.get("location")
                if not ssecurity:
                    ssecurity = sdata.get("ssecurity")
                logger.info(f"获取到 location: {location is not None}")
            except json.JSONDecodeError:
                logger.error(f"serviceLogin 响应非 JSON")
                location = None

        if not location:
            # Method 2: Retry full login (verification should have cleared the block)
            logger.info("尝试重新登录...")
            resp = session.get(AUTH_URL, params=params)
            data2 = json.loads(resp.text.replace("&&&START&&&", ""))
            sign = data2.get("_sign")
            login_data["_sign"] = sign
            resp = session.post(AUTH2_URL, data=login_data)
            data2 = json.loads(resp.text.replace("&&&START&&&", ""))
            logger.info(f"重试响应: code={data2.get('code')}, location={bool(data2.get('location'))}")
            logger.info(f"重试完整响应: {json.dumps(data2, indent=2, ensure_ascii=False)}")
            location = data2.get("location")
            if not ssecurity:
                ssecurity = data2.get("ssecurity")
            if not user_id:
                user_id = str(data2.get("userId", ""))

    if not location:
        logger.error(f"登录响应中缺少 location (code={data.get('code')})")
        logger.error(f"完整响应: {json.dumps(data, indent=2, ensure_ascii=False)}")
        return None

    # Follow redirect to get service token
    logger.info(f"正在获取 serviceToken (location={location[:80]}...)")
    resp = session.get(location)
    logger.info(f"location 响应状态码: {resp.status_code}")
    logger.info(f"location 响应 cookies: {[c.name for c in session.cookies]}")

    service_token = None
    for cookie in session.cookies:
        if cookie.name == "serviceToken":
            service_token = cookie.value
            break

    if not service_token:
        # Also check response headers for Set-Cookie
        logger.info(f"响应头: {dict(resp.headers)}")
        logger.error("无法获取 serviceToken")
        return None

    token_data = {
        "username": username,
        "user_id": user_id,
        "ssecurity": ssecurity,
        "service_token": service_token,
    }

    # Save token
    TOKEN_FILE.write_text(json.dumps(token_data, indent=2))
    logger.info(f"登录成功！Token 已保存到 {TOKEN_FILE}")

    return {**token_data, "session": session}


def get_devices(session_info: dict, region: str = "cn") -> list[dict]:
    """Fetch device list from Xiaomi cloud."""
    url = DEVICE_LIST_URL.get(region, DEVICE_LIST_URL["cn"])

    session = session_info.get("session")
    if not session:
        session = requests.Session()
        session.headers.update({
            "User-Agent": "Android-7.1.1-1.0.0-ONEPLUS A3010-136 APP/xiaomi.smarthome APPV/62830",
        })
        session.cookies.set("userId", session_info["user_id"], domain="io.mi.com")
        session.cookies.set("serviceToken", session_info["service_token"], domain="io.mi.com")

    data = {"getVirtualModel": False, "getHuamiDevices": 0}
    resp = session.post(url, data=json.dumps(data), headers={
        "Content-Type": "application/x-www-form-urlencoded",
        "Cookie": f"userId={session_info['user_id']};serviceToken={session_info['service_token']}",
    })

    try:
        result = resp.json()
    except Exception:
        logger.error(f"响应解析失败: {resp.text[:200]}")
        return []

    if result.get("code") != 0:
        logger.error(f"获取设备列表失败: {result.get('message', 'Unknown error')}")
        return []

    devices = result.get("result", {}).get("list", [])

    # Save devices
    DEVICES_FILE.write_text(json.dumps(devices, indent=2, ensure_ascii=False))
    logger.info(f"获取到 {len(devices)} 台设备，已保存到 {DEVICES_FILE}")

    return devices


def main():
    import getpass as _getpass

    if len(sys.argv) >= 3:
        username = sys.argv[1]
        password = sys.argv[2]
        region = sys.argv[3] if len(sys.argv) > 3 else "cn"
    else:
        print("=" * 50)
        print("米家设备 Token 获取工具")
        print("=" * 50)
        print()
        username = input("小米账号（手机号/邮箱）: ").strip()
        password = _getpass.getpass("密码（输入时不显示）: ")
        region = input("区域 (cn/sg/us/de/ru) [cn]: ").strip() or "cn"

    print("=" * 50)
    print("米家设备 Token 获取工具")
    print("=" * 50)
    print()

    session_info = login_xiaomi(username, password)
    if not session_info:
        sys.exit(1)

    print()
    devices = get_devices(session_info, region)

    if devices:
        print()
        print(f"{'名称':<20} {'型号':<30} {'IP':<16} {'Token'}")
        print("-" * 100)
        for d in devices:
            name = d.get("name", "?")[:18]
            model = d.get("model", "?")[:28]
            ip = d.get("localip", "?")
            token = d.get("token", "?")
            print(f"{name:<20} {model:<30} {ip:<16} {token}")


if __name__ == "__main__":
    main()
