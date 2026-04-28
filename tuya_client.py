import os
import time
import hmac
import hashlib
import requests
from dotenv import load_dotenv

load_dotenv()

CLIENT_ID = os.getenv("TUYA_CLIENT_ID")
CLIENT_SECRET = os.getenv("TUYA_CLIENT_SECRET")
BASE_URL = os.getenv("TUYA_BASE_URL")


def _sign(client_id, secret, t, access_token=""):
    string_to_sign = client_id + access_token + t
    signature = hmac.new(
        secret.encode("utf-8"),
        string_to_sign.encode("utf-8"),
        hashlib.sha256
    ).hexdigest().upper()
    return signature


def get_access_token():
    t = str(int(time.time() * 1000))
    sign = _sign(CLIENT_ID, CLIENT_SECRET, t)
    headers = {
        "client_id": CLIENT_ID,
        "sign": sign,
        "t": t,
        "sign_method": "HMAC-SHA256",
    }
    res = requests.get(f"{BASE_URL}/v1.0/token?grant_type=1", headers=headers)
    data = res.json()
    if not data.get("success"):
        raise Exception(f"Error obteniendo token: {data}")
    return data["result"]["access_token"]


def get_device_info(device_id):
    """Verifica que el device_id es válido y retorna info del dispositivo."""
    token = get_access_token()
    t = str(int(time.time() * 1000))
    sign = _sign(CLIENT_ID, CLIENT_SECRET, t, token)
    headers = {
        "client_id": CLIENT_ID,
        "access_token": token,
        "sign": sign,
        "t": t,
        "sign_method": "HMAC-SHA256",
    }
    res = requests.get(f"{BASE_URL}/v1.0/devices/{device_id}", headers=headers)
    return res.json()


def generate_temp_password(device_id, name, start_ts, end_ts):
    """
    Genera código temporal en la cerradura.
    start_ts y end_ts en milisegundos.
    """
    token = get_access_token()
    t = str(int(time.time() * 1000))
    sign = _sign(CLIENT_ID, CLIENT_SECRET, t, token)
    headers = {
        "client_id": CLIENT_ID,
        "access_token": token,
        "sign": sign,
        "t": t,
        "sign_method": "HMAC-SHA256",
        "Content-Type": "application/json",
    }
    payload = {
        "name": name,
        "password_type": "ticket",
        "effective_time": start_ts,
        "invalid_time": end_ts,
    }
    res = requests.post(
        f"{BASE_URL}/v1.0/devices/{device_id}/door-lock/temp-password",
        headers=headers,
        json=payload
    )
    data = res.json()
    if data.get("success"):
        return data["result"]["password"]
    else:
        raise Exception(f"Error Tuya al generar código: {data}")
