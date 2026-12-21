"""OB56 login adapter using the MajorLogin/GetLoginData implementation from Ax Music."""
import asyncio
import logging

from ReQAPI import APIClient, OB56_KEY, OB56_IV

LAST_ERROR = ""

async def do_login(uid, password, region_pref="BD"):
    global LAST_ERROR
    LAST_ERROR = ""
    client = APIClient()
    client.language = "en"
    client.release_version = "OB56"
    client.session.headers.update({"ReleaseVersion": "OB56"})
    try:
        auth = await asyncio.to_thread(client.auth_guest_token, str(uid), str(password))
        if auth in ("account not found", "banned") or not client._data.access_token:
            LAST_ERROR = str(auth or "Guest token login failed")
            return None
        await asyncio.to_thread(client.MajorLogin)
        if not client._data.login_token:
            LAST_ERROR = getattr(client._data, "banned_reason", "") or "OB56 MajorLogin failed"
            return None
        await asyncio.to_thread(client.GetLoginData)
        data = client.logindata or {}
        if not client._data.online_ip or not client._data.online_port:
            LAST_ERROR = "OB56 GetLoginData did not return an online server address"
            return None
        return {
            "bot_uid": str(client._data.account_id),
            "token": client._data.login_token,
            "region": str(client._data.server or region_pref).upper(),
            "key": client._data.key or OB56_KEY,
            "iv": client._data.iv or OB56_IV,
            "timestamp": int(client._data.login_time or 0),
            "online_ip": client._data.online_ip,
            "online_port": str(client._data.online_port),
            "chat_ip": client._data.chat_ip or client._data.online_ip,
            "chat_port": str(client._data.chat_port or client._data.online_port),
            "account_name": str(data.get("4") or "Unknown"),
            "clan_id": client._data.guild_id or 0,
            "clan_data": client._data.guild_code or "",
            "server_url": client.base_url,
            "release_version": "OB56",
            "region_code": int(getattr(client._data, "esid", 25) or 25),
        }
    except Exception as exc:
        LAST_ERROR = f"OB56 login failed: {type(exc).__name__}: {exc}"
        logging.getLogger("login_engine").exception(LAST_ERROR)
        return None
