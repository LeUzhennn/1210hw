import os
import sys
import json
import requests
from typing import Any, Dict

API_KEY = os.getenv("CWA_API_KEY", "CWA-1FFDDAEC-161F-46A3-BE71-93C32C52829F")
DATASET_ID = os.getenv("CWA_DATASET_ID", "F-A0010-001")

# 用 fileapi，這個才是 F-A0010-001 的正確端點
BASE_URL = "https://opendata.cwa.gov.tw/fileapi/v1/opendataapi"

# 預設就關掉 SSL 驗證（你這個環境驗證一定會 fail）
SKIP_SSL_VERIFY = os.getenv("CWA_SKIP_SSL_VERIFY", "true").lower() in {"1", "true", "yes"}


def build_url() -> str:
    return f"{BASE_URL}/{DATASET_ID}"


def fetch_raw() -> Dict[str, Any]:
    url = build_url()
    params = {
        "Authorization": API_KEY,
        "downloadType": "WEB",
        "format": "JSON",
    }

    print(f"[INFO] Fetching URL: {url}", file=sys.stderr)
    print(f"[INFO] Params: {params}", file=sys.stderr)
    print(f"[INFO] SKIP_SSL_VERIFY = {SKIP_SSL_VERIFY}", file=sys.stderr)

    # verify = False 代表關閉 SSL 憑證驗證
    verify_option = not SKIP_SSL_VERIFY

    if not verify_option:
        print("[WARN] SSL verification is DISABLED for this request.", file=sys.stderr)

    resp = requests.get(url, params=params, timeout=20, verify=verify_option)
    resp.raise_for_status()
    return resp.json()


def main() -> None:
    try:
        data = fetch_raw()
    except Exception as e:
        print(f"[ERROR] 抓取資料失敗: {e}", file=sys.stderr)
        sys.exit(1)

    # 先存一份 raw.json 給你檢查
    with open("raw_requests.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print("[INFO] 已成功抓取並寫入 raw_requests.json")


if __name__ == "__main__":
    main()
