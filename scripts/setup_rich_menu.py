"""
สร้าง Rich Menu ของ DOGGYWELL ผ่าน LINE API
==========================================

ก่อนรัน:
  1. ลงรูป Rich Menu ขนาด 2500x1686 px ที่ docs/export/rich_menu.png
  2. ตั้ง env var: export LINE_CHANNEL_ACCESS_TOKEN="ghp..."
     (หรือใช้ --token flag)
  3. python scripts/setup_rich_menu.py

ขั้นตอนที่ script ทำ:
  1. สร้าง Rich Menu (ตั้งค่า tappable area 5 ช่อง)
  2. Upload รูปภาพ
  3. Set เป็น default richmenu ของทุก user
"""
from __future__ import annotations
import argparse
import os
import sys
from pathlib import Path

try:
    import requests
except ImportError:
    print("❌ Missing 'requests'. Run: pip install requests")
    sys.exit(1)

ROOT = Path(__file__).resolve().parents[1]
IMAGE_PATH = ROOT / "docs" / "export" / "rich_menu.png"
API_BASE = "https://api.line.me/v2/bot"


# 5 LIFF IDs (จะใช้ env var ถ้ามี, ไม่งั้นใช้ hardcode ด้านล่าง)
LIFF_IDS = {
    "profile":    os.getenv("LIFF_ID_PROFILE",    "2012513907-7k8hyEGl"),
    "assessment": os.getenv("LIFF_ID_ASSESSMENT", "2012513907-OQYtGI1e"),
    "history":    os.getenv("LIFF_ID_HISTORY",    "2012513907-WxR2w4nP"),
    "kb":         os.getenv("LIFF_ID_KB",         "2012513907-OVpLNyUC"),
    "findvet":    os.getenv("LIFF_ID_FINDVET",    "2012513907-A9tvPi5V"),
}


def liff_url(key: str) -> str:
    return f"https://liff.line.me/{LIFF_IDS[key]}"


# Rich Menu layout (2500 × 1686)
#   Row 1 (y=0 → 843):
#      Assessment (large left)   Profile (right)
#   Row 2 (y=843 → 1686):
#      KB  |  FindVet  |  History
BASE_URL = os.getenv("BASE_URL", "https://doggywell-web-production.up.railway.app")


import json as _json


def _postback_action(page: str, label: str, display_text: str) -> dict:
    """Postback → webhook._handle_rich_menu() replies in chat only."""
    return {
        "type": "postback",
        "label": label,
        "data": _json.dumps({"action": "open_liff", "page": page}, ensure_ascii=False),
        "displayText": display_text,
    }


RENDER_BASE = os.getenv("RENDER_BASE", "https://doggywell-web-2.onrender.com")


def _uri_action(page: str, label: str) -> dict:
    """Opens the LIFF endpoint URL DIRECTLY in LINE in-app browser,
    bypassing liff.line.me → avoids the iOS cross-channel LIFF system
    error. LIFF SDK on the page handles auth via LINE Login redirect."""
    return {
        "type": "uri",
        "label": label,
        "uri": f"{RENDER_BASE}/liff/{page}/",
    }


RICH_MENU_BODY = {
    "size": {"width": 2500, "height": 1686},
    "selected": True,
    "name": "DOGGYWELL main menu",
    "chatBarText": "เมนู",
    "areas": [
        # 🩺 Assessment → postback (ตอบในแชท — ทำงาน 100%)
        {"bounds": {"x": 0, "y": 0, "width": 1675, "height": 843},
         "action": _postback_action("assessment", "ประเมินอาการ", "🩺 ประเมินอาการ")},
        # 🐕 📚 🏥 📋 → เปิด LIFF web
        {"bounds": {"x": 1675, "y": 0, "width": 825, "height": 843},
         "action": _uri_action("profile", "ข้อมูลสุนัขของฉัน")},
        {"bounds": {"x": 0, "y": 843, "width": 833, "height": 843},
         "action": _uri_action("kb", "คลังความรู้")},
        {"bounds": {"x": 833, "y": 843, "width": 833, "height": 843},
         "action": _uri_action("findvet", "ค้นหาโรงพยาบาล")},
        {"bounds": {"x": 1666, "y": 843, "width": 834, "height": 843},
         "action": _uri_action("history", "ประวัติการประเมิน")},
    ],
}


def _h(token: str) -> dict:
    return {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}


def delete_all_existing(token: str) -> None:
    """ลบ rich menu เก่าทั้งหมดก่อน (กันซ้ำ)."""
    r = requests.get(f"{API_BASE}/richmenu/list", headers=_h(token))
    r.raise_for_status()
    existing = r.json().get("richmenus", [])
    for m in existing:
        rid = m["richMenuId"]
        print(f"🗑️  Deleting old richmenu: {rid}")
        requests.delete(f"{API_BASE}/richmenu/{rid}", headers=_h(token))


def create_rich_menu(token: str) -> str:
    print("📝 Creating rich menu...")
    r = requests.post(f"{API_BASE}/richmenu", headers=_h(token), json=RICH_MENU_BODY)
    r.raise_for_status()
    rid = r.json()["richMenuId"]
    print(f"   → richMenuId = {rid}")
    return rid


MAX_UPLOAD_BYTES = 1_000_000  # LINE limit = 1 MB


def _compress_if_needed(image_path: Path) -> tuple[bytes, str]:
    """Return (bytes, content_type). Compress to JPEG if file > 1 MB."""
    size = image_path.stat().st_size
    if size <= MAX_UPLOAD_BYTES:
        ctype = "image/png" if image_path.suffix.lower() == ".png" else "image/jpeg"
        return image_path.read_bytes(), ctype

    print(f"   📉 Image is {size // 1024} KB > 1 MB. Compressing to JPEG...")
    try:
        from PIL import Image
    except ImportError:
        print("❌ Need Pillow to compress. Run: pip install Pillow")
        sys.exit(1)

    im = Image.open(image_path).convert("RGB")
    import io
    for q in (85, 75, 65, 55, 45, 35):
        buf = io.BytesIO()
        im.save(buf, format="JPEG", quality=q, optimize=True)
        data = buf.getvalue()
        if len(data) <= MAX_UPLOAD_BYTES:
            print(f"   ✅ Compressed to {len(data) // 1024} KB (quality={q})")
            return data, "image/jpeg"
    print(f"❌ Cannot compress below 1 MB (smallest: {len(data) // 1024} KB). Resize image smaller.")
    sys.exit(1)


def upload_image(token: str, rich_menu_id: str, image_path: Path) -> None:
    if not image_path.exists():
        print(f"❌ Image not found: {image_path}")
        print("   กรุณาบันทึก Rich Menu ขนาด 2500x1686 ที่ path นี้ก่อน")
        sys.exit(1)

    print(f"📤 Uploading image {image_path.name}...")
    data, ctype = _compress_if_needed(image_path)
    headers = {"Authorization": f"Bearer {token}", "Content-Type": ctype}
    r = requests.post(
        f"https://api-data.line.me/v2/bot/richmenu/{rich_menu_id}/content",
        headers=headers, data=data,
    )
    r.raise_for_status()
    print("   ✅ Image uploaded")


def set_default(token: str, rich_menu_id: str) -> None:
    print("⭐ Setting as default richmenu for all users...")
    r = requests.post(f"{API_BASE}/user/all/richmenu/{rich_menu_id}", headers=_h(token))
    r.raise_for_status()
    print("   ✅ Done")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--token", help="LINE channel access token")
    parser.add_argument("--image", default=str(IMAGE_PATH), help="Rich menu image path")
    parser.add_argument("--skip-delete", action="store_true", help="Don't delete existing menus")
    args = parser.parse_args()

    token = args.token or os.getenv("LINE_CHANNEL_ACCESS_TOKEN")
    if not token:
        print("❌ Missing token. Set LINE_CHANNEL_ACCESS_TOKEN or pass --token")
        sys.exit(1)

    img = Path(args.image)

    if not args.skip_delete:
        delete_all_existing(token)

    rid = create_rich_menu(token)
    upload_image(token, rid, img)
    set_default(token, rid)

    print()
    print("🎉 Rich Menu ready! Open LINE → DOGGYWELL chat → เมนู ที่ด้านล่าง")


if __name__ == "__main__":
    main()
