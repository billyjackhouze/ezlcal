from pathlib import Path
f = Path(r"C:\Apps\ezlcal\backend\app\main.py")
src = f.read_text(encoding="utf-8")

old = "\n# ---------- events ----------"
new = """
@app.put("/api/contacts/{contact_id}")
def update_contact(contact_id: str, body: dict, u: dict = Depends(current_user)):
    allowed = {"name_first","name_last","title","email","phone_mobile","phone_direct",
               "linkedin","address","city","state","zip","work_remote"}
    updates = {k: v for k, v in body.items() if k in allowed}
    if not updates:
        raise HTTPException(400, "No valid fields")
    # Build full name
    first = updates.pop("name_first", "").strip()[:200]
    last = updates.pop("name_last", "").strip()[:200]
    if first or last:
        updates["name"] = (first + " " + last).strip()[:300]
    sets = ", ".join(f"{k}=%s" for k in updates) + ", updated_at=now()"
    vals = list(updates.values()) + [contact_id]
    with pool.connection() as c, c.transaction():
        rows = c.execute(f"UPDATE contacts SET {sets} WHERE id=%s RETURNING id", vals).fetchone()
        if not rows:
            raise HTTPException(404, "Contact not found")
    return {"ok": True}

# ---------- events ----------"""

if old in src:
    src = src.replace(old, new, 1)
    print("OK: PUT /api/contacts/{id} added")
else:
    print("MISS")

f.write_text(src, encoding="utf-8")
print("Done")
