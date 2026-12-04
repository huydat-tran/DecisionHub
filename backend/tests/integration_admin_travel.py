#!/usr/bin/env python
"""Kiem thu tich hop Admin Travel Frontend <-> Backend API (chay that voi DB)."""
import json
import sys

import httpx

BASE = "http://127.0.0.1:8000"
ADMIN = {"email": "admin@example.com", "password": "Password@123"}
USER = {"email": "user1@example.com", "password": "Password@123"}

results = []


def check(name, ok, detail=""):
    results.append({"name": name, "ok": bool(ok), "detail": detail})
    print(("PASS" if ok else "FAIL") + " - " + name + ("" if ok else f"  [{detail}]"))


def login(creds):
    r = httpx.post(f"{BASE}/auth/login", json=creds, timeout=10)
    return r


with httpx.Client(timeout=15) as c:
    # --- 1. Danh sach (GET /api/v1/admin/places) ---
    r = login(ADMIN)
    check("TC1 admin login tra access_token", r.status_code == 200 and "access_token" in r.json()["data"])
    token = r.json()["data"]["access_token"]
    ah = {"Authorization": f"Bearer {token}"}

    r = c.get(f"{BASE}/api/v1/admin/places", headers=ah, params={"limit": 100})
    body = r.json()
    check("TC1 GET /api/v1/admin/places -> 200", r.status_code == 200, str(r.status_code))
    check("TC1 response co data.items/total", "items" in body.get("data", {}) and "total" in body.get("data", {}))
    total = body["data"]["total"]
    check("TC1 danh sach lay tu DB (total > 0)", total > 0, f"total={total}")
    item = body["data"]["items"][0]
    required = ["id", "name", "province_city", "region", "estimated_cost", "estimated_duration",
                "activity_type", "highlights", "description", "image_url", "rating", "is_active"]
    missing = [f for f in required if f not in item]
    check("TC1 item co du cac field frontend can", not missing, f"missing={missing}")

    # --- 2/3. Tao moi (POST) ---
    name = "ZZ Test Cai Dat Giao Dien"
    r = c.post(f"{BASE}/api/v1/admin/places", headers=ah, json={
        "name": name, "province_city": "Quảng Nam", "region": "Trung",
        "activity_type": "Văn hóa lịch sử", "estimated_cost": 500000,
        "estimated_duration": 8, "highlights": ["Test A", "Test B"],
        "description": "Ban ghi kiem thu integration", "image_url": None,
        "rating": 4.5, "is_active": True,
    })
    check("TC2 POST tao moi -> 201", r.status_code == 201, str(r.status_code) + " " + r.text[:200])
    created = r.json()["data"]
    check("TC2 payload duoc luu dung", created["name"] == name and created["estimated_cost"] == 500000)

    r = c.get(f"{BASE}/api/v1/admin/places", headers=ah, params={"keyword": "ZZ Test Cai Dat"})
    check("TC3 ban ghi moi xuat hien trong danh sach", r.json()["data"]["total"] == 1, r.text[:150])
    pid = created["id"]

    # --- 4/5. Cap nhat (PATCH) ---
    r = c.patch(f"{BASE}/api/v1/admin/places/{pid}", headers=ah, json={
        "name": name, "province_city": "Quảng Nam", "region": "Nam",
        "activity_type": "Sinh thái", "estimated_cost": 750000,
        "estimated_duration": 12, "highlights": ["Test C"],
        "description": "Da cap nhat", "image_url": None, "rating": 4.2, "is_active": False,
    })
    check("TC4 PATCH cap nhat -> 200", r.status_code == 200, str(r.status_code) + " " + r.text[:200])
    upd = r.json()["data"]
    check("TC5 thay doi duoc hien thi lai",
          upd["region"] == "Nam" and upd["estimated_cost"] == 750000 and upd["is_active"] is False,
          json.dumps(upd, ensure_ascii=False)[:200])

    # --- 6/7. Xoa (DELETE) ---
    r = c.delete(f"{BASE}/api/v1/admin/places/{pid}", headers=ah)
    check("TC6 DELETE xoa -> 200", r.status_code == 200, str(r.status_code) + " " + r.text[:200])
    r = c.get(f"{BASE}/api/v1/admin/places", headers=ah, params={"keyword": "ZZ Test Cai Dat"})
    check("TC7 ban ghi da xoa khong con trong danh sach", r.json()["data"]["total"] == 0)

    # --- 8. Du lieu form khong hop le ---
    r = c.post(f"{BASE}/api/v1/admin/places", headers=ah, json={
        "name": "", "province_city": "X", "region": "Trung",
        "activity_type": "Sinh thái", "estimated_cost": -5,
        "estimated_duration": 0, "highlights": [], "rating": 9, "is_active": True,
    })
    check("TC8 du lieu khong hop le -> 422", r.status_code == 422, str(r.status_code))
    errs = r.json().get("errors") or []
    fields = {e.get("field", "").split(".")[-1] for e in errs}
    check("TC8 backend tra ve loi theo tung field", len(fields) > 0, str(errs)[:200])

    # --- 9. Trung ten (409) ---
    first = c.get(f"{BASE}/api/v1/admin/places", headers=ah, params={"limit": 1}).json()["data"]["items"][0]
    r = c.post(f"{BASE}/api/v1/admin/places", headers=ah, json={
        "name": first["name"], "province_city": "X", "region": "Trung",
        "activity_type": "Sinh thái", "estimated_cost": 1, "estimated_duration": 1,
        "highlights": [], "rating": 4.5, "is_active": True,
    })
    check("TC9 trung ten -> 409 CONFLICT", r.status_code == 409, str(r.status_code))

    # --- 10. Token thieu / het han ---
    r = c.get(f"{BASE}/api/v1/admin/places")
    check("TC10 khong co token -> 401", r.status_code == 401, str(r.status_code))
    r = c.get(f"{BASE}/api/v1/admin/places", headers={"Authorization": "Bearer invalid.token.here"})
    check("TC10 token khong hop le -> 401", r.status_code == 401, str(r.status_code))
    r = c.get(f"{BASE}/api/v1/admin/places", headers={"Authorization": "Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIzIiwidHlwZSI6ImFjY2VzcyIsImlhdCI6MTAwMDAwMDAwMCwiZXhwIjoxMDAwMDAwMDAwfQ.abc"})
    check("TC10 token het han -> 401", r.status_code == 401, str(r.status_code))

    # --- 11. Tai khoan USER khong duoc phep ---
    ur = login(USER)
    check("TC11 user login duoc", ur.status_code == 200, str(ur.status_code))
    uh = {"Authorization": f"Bearer {ur.json()['data']['access_token']}"}
    r = c.get(f"{BASE}/api/v1/admin/places", headers=uh)
    check("TC11 USER goi GET admin places -> 403", r.status_code == 403, str(r.status_code))
    r = c.post(f"{BASE}/api/v1/admin/places", headers=uh, json={
        "name": "User khong duoc phep tao", "province_city": "X", "region": "Trung",
        "activity_type": "Sinh thái", "estimated_cost": 1, "estimated_duration": 1,
        "highlights": [], "rating": 4.5, "is_active": True,
    })
    check("TC11 USER goi POST admin places -> 403", r.status_code == 403, str(r.status_code))
    r = c.delete(f"{BASE}/api/v1/admin/places/{first['id']}", headers=uh)
    check("TC11 USER goi DELETE admin places -> 403", r.status_code == 403, str(r.status_code))

    # --- 12. Thong bao loi co message cho nguoi dung ---
    r = c.get(f"{BASE}/api/v1/admin/places/999999", headers=ah)
    check("TC12 GET id khong ton tai -> 404", r.status_code == 404, str(r.status_code))
    check("TC12 error response co message", bool(r.json().get("message")), r.text[:150])

failed = [r for r in results if not r["ok"]]
print(f"\n{len(results) - len(failed)}/{len(results)} test pass")
sys.exit(1 if failed else 0)
