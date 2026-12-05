"""Print live JLCPCB stock and prices for LCSC part codes.

Reads the credentials from ../../jlcpcb_api.env (ignored by Git) and never
prints them. Usage: python jlc_stock.py C5378724 C545213 ...
"""
import base64
import hashlib
import hmac
import json
import secrets
import string
import sys
import time
import urllib.request
from pathlib import Path

ENV = Path(__file__).resolve().parents[2] / "jlcpcb_api.env"
HOST = "https://open.jlcpcb.com"
PATH = "/overseas/openapi/component/getComponentDetailByCode"


def credentials():
    values = {}
    for line in ENV.read_text().splitlines():
        if "=" in line:
            key, value = line.split("=", 1)
            values[key.strip().lower()] = value.strip()
    return values


def post(path, payload, creds):
    body = json.dumps(payload, separators=(",", ":"), ensure_ascii=False)
    timestamp = str(int(time.time()))
    nonce = "".join(secrets.choice(string.ascii_letters + string.digits) for _ in range(32))
    message = f"POST\n{path}\n{timestamp}\n{nonce}\n{body}\n"
    signature = base64.b64encode(hmac.new(creds["secretkey"].encode(), message.encode(),
                                          hashlib.sha256).digest()).decode()
    fields = {"accesskey": creds["accesskey"], "nonce": nonce,
              "timestamp": timestamp, "signature": signature}
    if creds.get("appid"):
        fields = {"appid": creds["appid"], **fields}
    auth = "JOP " + ",".join(f'{k}="{v}"' for k, v in fields.items())
    request = urllib.request.Request(HOST + path, data=body.encode(), method="POST",
                                     headers={"Accept": "application/json",
                                              "Content-Type": "application/json",
                                              "Authorization": auth})
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        return {"http_status": error.code, "body": error.read().decode(errors="replace")[:500]}


def main(codes):
    result = post(PATH, {"componentCodes": codes}, credentials())
    print(json.dumps(result, indent=2, ensure_ascii=False)[:6000])


if __name__ == "__main__":
    main(sys.argv[1:] or ["C5378724"])
