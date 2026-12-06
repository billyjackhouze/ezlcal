from pathlib import Path
f = Path(r"C:\Apps\ezlcal\backend\app\main.py")
src = f.read_text(encoding="utf-8")

# Add PATCH /api/accounts/{account_id} endpoint after the POST
old = "\n# ---------- contact creation ----------"
new = """
@app.patch("/api/accounts/{account_id}")
def update_account(account_id: str, body: dict, u: dict = Depends(current_user)):
    allowed = {"parent_id", "root_id", "name", "types", "address", "city", "state", "zip", "homepage"}
    updates = {k: v for k, v in body.items() if k in allowed}
    if not updates:
        raise HTTPException(400, "No valid fields")
    # If setting parent_id, also derive root_id
    if "parent_id" in updates:
        pid = updates["parent_id"]
        with pool.connection() as c:
            if pid:
                # Walk up to find root
                root = c.execute(
                    "SELECT COALESCE(root_id, id) FROM accounts WHERE id=%s", (pid,)
                ).fetchone()
                updates["root_id"] = root[0] if root else pid
            else:
                updates["root_id"] = None
                updates["parent_id"] = None
    sets = ", ".join(f"{k}=%s" for k in updates) + ", updated_at=now()"
    vals = list(updates.values()) + [account_id]
    with pool.connection() as c, c.transaction():
        c.execute(f"UPDATE accounts SET {sets} WHERE id=%s", vals)
    return {"ok": True}

# ---------- contact creation ----------"""

if old in src:
    src = src.replace(old, new, 1)
    print("OK: PATCH endpoint added")
else:
    print("MISS")

f.write_text(src, encoding="utf-8")
print("Done")
