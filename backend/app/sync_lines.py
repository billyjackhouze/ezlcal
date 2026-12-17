"""
sync_lines.py — Sync EZLine line items (Clamps, PipeJacks, SpecialtyItems) from FM Live
to Postgres quote_lines table.

Usage:
    python app/sync_lines.py

Reads FM connection info from the same env vars as fmsync.py / sync_quotes.py.
"""
import os, ssl, json, urllib.request, urllib.parse, base64, socket
from datetime import datetime, timezone
from dotenv import load_dotenv
import psycopg2
from psycopg2.extras import execute_values

load_dotenv()

FM_HOST_RAW = "https://fms26.alamark.com"
FM_DB       = "ez-line_Live"
FM_USER     = os.getenv("FM_USER", "")
FM_PASS     = os.getenv("FM_PASSWORD", "")
DB_URL      = os.getenv("DATABASE_URL", "")
FM_HOSTNAME = "fms26.alamark.com"

# ── SSL / hostname helpers ────────────────────────────────────────────────────

def _ssl_ctx():
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    ctx.check_hostname = False
    ctx.verify_mode    = ssl.CERT_NONE
    return ctx

def _resolve_host(raw_url: str) -> str:
    """Replace hostname with IP to avoid SNI BAD_SIGNATURE."""
    p = urllib.parse.urlparse(raw_url)
    try:
        ip = socket.gethostbyname(p.hostname)
        return raw_url.replace(p.hostname, ip)
    except Exception:
        return raw_url

HOST = _resolve_host(FM_HOST_RAW)

# ── FM Data API helpers ───────────────────────────────────────────────────────

CTX = _ssl_ctx()

def _login() -> str:
    b64  = base64.b64encode(f"{FM_USER}:{FM_PASS}".encode()).decode()
    url  = f"{HOST}/fmi/data/v1/databases/{FM_DB}/sessions"
    req  = urllib.request.Request(
        url,
        data    = b"{}",
        method  = "POST",
        headers = {
            "Authorization": f"Basic {b64}",
            "Content-Type":  "application/json",
            "Host":          FM_HOSTNAME,
        },
    )
    resp = json.loads(urllib.request.urlopen(req, context=CTX).read())
    return resp["response"]["token"]

def _logout(token: str):
    url = f"{HOST}/fmi/data/v1/databases/{FM_DB}/sessions/{token}"
    req = urllib.request.Request(url, method="DELETE",
          headers={"Authorization": f"Bearer {token}", "Host": FM_HOSTNAME})
    try: urllib.request.urlopen(req, context=CTX)
    except Exception: pass

def _fetch_all(token: str, layout: str, fields: list[str], job_numbers: set) -> list[dict]:
    """
    Page through all records on `layout`, return only those whose
    JOB_NUMBER is in job_numbers.
    """
    offset  = 1
    limit   = 1000
    kept    = []
    total   = None
    scanned = 0

    while True:
        url = (f"{HOST}/fmi/data/v1/databases/{FM_DB}/layouts/"
               f"{urllib.parse.quote(layout)}/records"
               f"?_offset={offset}&_limit={limit}")
        req = urllib.request.Request(
            url,
            headers={"Authorization": f"Bearer {token}", "Host": FM_HOSTNAME},
        )
        try:
            data = json.loads(urllib.request.urlopen(req, context=CTX).read())
        except Exception as e:
            print(f"  ERROR fetching {layout} offset {offset}: {e}")
            break

        records = data["response"].get("data", [])
        if total is None:
            total = data["response"].get("dataInfo", {}).get("totalRecordCount", 0)

        for rec in records:
            fd = rec.get("fieldData", {})
            jn = str(fd.get("JOB_NUMBER", "") or "").strip()
            if jn in job_numbers:
                kept.append({f: fd.get(f) for f in fields} | {"JOB_NUMBER": jn})

        scanned += len(records)
        if scanned % 10000 == 0:
            print(f"    scanned {scanned:,}, kept {len(kept):,}...")

        if len(records) < limit:
            break
        offset += limit

    print(f"  {layout}: scanned {scanned:,}, kept {len(kept):,}")
    return kept

# ── Postgres helpers ──────────────────────────────────────────────────────────

def _get_conn():
    return psycopg2.connect(DB_URL)

def _ensure_table(cur):
    cur.execute("""
        CREATE TABLE IF NOT EXISTS quote_lines (
            id              SERIAL PRIMARY KEY,
            job_number      TEXT NOT NULL,
            line_type       TEXT NOT NULL,  -- 'clamp' | 'pipejack' | 'specialty'
            fm_record_id    TEXT,           -- __Kp_* primary key from FM
            kf_quote        TEXT,           -- _Kf_Quote FK
            line_nbr        INTEGER,
            description     TEXT,
            tag             TEXT,
            quantity        NUMERIC,
            unit_price      NUMERIC,
            line_price      NUMERIC,
            status          TEXT,
            pipe_size       TEXT,
            assembly        TEXT,
            clamp_selection TEXT,
            figure          TEXT,
            notes           TEXT,
            synced_at       TIMESTAMPTZ DEFAULT NOW(),
            UNIQUE (fm_record_id, line_type)
        )
    """)
    cur.execute("CREATE INDEX IF NOT EXISTS idx_ql_job ON quote_lines(job_number)")
    cur.execute("CREATE INDEX IF NOT EXISTS idx_ql_type ON quote_lines(line_type)")

def _clean(v):
    if v is None: return None
    return str(v).replace(chr(0), "").strip() or None

def _safe_num(v):
    try:    return float(str(v).replace(",", "")) if v not in (None, "", "?") else None
    except: return None

def _safe_int(v):
    try:    return int(float(str(v))) if v not in (None, "", "?") else None
    except: return None

# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    conn = _get_conn()
    cur  = conn.cursor()
    _ensure_table(cur)
    conn.commit()

    # Load job numbers that exist in our quotes table
    cur.execute("SELECT DISTINCT job_number FROM account_quotes WHERE job_number IS NOT NULL")
    job_numbers = {row[0] for row in cur.fetchall()}
    print(f"Loaded {len(job_numbers):,} job numbers from quotes table")

    token = _login()
    now   = datetime.now(timezone.utc)
    rows  = []

    try:
        # ── CLAMPS ───────────────────────────────────────────────────────────
        print("Fetching Clamps...")
        clamp_fields = [
            "__Kp_Clamps", "_Kf_Quote", "LineNbr", "DESCRIPTION", "TAG",
            "QUANTITY", "Unit Price", "Total_Line_Item_Price", "CLAMP_STATUS",
            "PIPE SIZE", "Assembly", "ClampSelection",
        ]
        for r in _fetch_all(token, "all fields -- Clamps", clamp_fields, job_numbers):
            rows.append((
                r["JOB_NUMBER"], "clamp",
                str(r.get("__Kp_Clamps") or ""),
                str(r.get("_Kf_Quote") or ""),
                _safe_int(r.get("LineNbr")),
                str(r.get("DESCRIPTION") or ""),
                str(r.get("TAG") or ""),
                _safe_num(r.get("QUANTITY")),
                _safe_num(r.get("Unit Price")),
                _safe_num(r.get("Total_Line_Item_Price")),
                str(r.get("CLAMP_STATUS") or ""),
                str(r.get("PIPE SIZE") or ""),
                str(r.get("Assembly") or ""),
                str(r.get("ClampSelection") or ""),
                None,   # figure
                None,   # notes
                now,
            ))
        # ── PIPEJACKS (via SCHEDULE portal prtl_PJ) ──────────────────────────
        print("Fetching PipeJacks (via SCHEDULE portals)...")
        pj_offset = 1; pj_limit = 100
        while True:
            try:
                _url = (f"{HOST}/fmi/data/v1/databases/{urllib.parse.quote(FM_DB)}/layouts/"
                        f"SCHEDULE/records?_offset={pj_offset}&_limit={pj_limit}")
                _req = urllib.request.Request(_url, headers={"Authorization": f"Bearer {token}", "Host": FM_HOSTNAME})
                _data = json.loads(urllib.request.urlopen(_req, context=CTX).read())
            except Exception as _e:
                print(f"  PJ ERROR at offset {pj_offset}: {_e}"); break
            _recs = _data["response"].get("data", [])
            for _rec in _recs:
                _fd = _rec.get("fieldData", {})
                _jn = str(_fd.get("JOB_NUMBER", "") or "").strip()
                if _jn not in job_numbers: continue
                for _pr in _rec.get("portalData", {}).get("prtl_PJ", []):
                    rows.append((
                        _jn, "pipejack",
                        str(_pr.get("recordId", "")),
                        None,
                        _safe_int(_pr.get("PipeJacks::LineNbr")),
                        _clean(_pr.get("PipeJacks::DESCRIPTION")),
                        _clean(_pr.get("PipeJacks::TAG")),
                        _safe_num(_pr.get("PipeJacks::QUANTITY")),
                        None,
                        _safe_num(_pr.get("PipeJacks::LineItemPrice")),
                        _clean(_pr.get("PipeJacks::PIPE_JACK_STATUS")),
                        None, None, None, None, None, now,
                    ))
            if len(_recs) < pj_limit: break
            if pj_offset % 5000 == 1: print(f"    PJ scanned {pj_offset:,}...")
            pj_offset += pj_limit
        pj_count = sum(1 for r in rows if r[1]=="pipejack")
        print(f"  PipeJacks: kept {pj_count:,} rows")
        # ── SPECIALTY ITEMS ──────────────────────────────────────────────────
        print("Fetching SpecialtyItems...")
        si_fields = [
            "__Kp_SpecialtyItems", "_Kf_Quote", "LineNbr", "DESCRIPTION", "TAG",
            "QUANTITY", "Unit Price", "LINE_ITEM_PRICE", "STATUS",
            None, None, None,  # no pipe size / assembly / clamp_selection
        ]
        si_fields_clean = [
            "__Kp_SpecialtyItems", "_Kf_Quote", "LineNbr", "DESCRIPTION", "TAG",
            "QUANTITY", "Unit Price", "LINE_ITEM_PRICE", "STATUS", "NOTES",
        ]
        for r in _fetch_all(token, "SpecialtyItems", si_fields_clean, job_numbers):
            rows.append((
                r["JOB_NUMBER"], "specialty",
                str(r.get("__Kp_SpecialtyItems") or ""),
                str(r.get("_Kf_Quote") or ""),
                _safe_int(r.get("LineNbr")),
                str(r.get("DESCRIPTION") or ""),
                str(r.get("TAG") or ""),
                _safe_num(r.get("QUANTITY")),
                _safe_num(r.get("Unit Price")),
                _safe_num(r.get("LINE_ITEM_PRICE")),
                str(r.get("STATUS") or ""),
                None,   # pipe_size
                None,   # assembly
                None,   # clamp_selection
                None,   # figure
                str(r.get("NOTES") or ""),
                now,
            ))

    finally:
        _logout(token)

    print(f"\nUpserting {len(rows):,} line item rows...")

    execute_values(cur, """
        INSERT INTO quote_lines (
            job_number, line_type, fm_record_id, kf_quote,
            line_nbr, description, tag,
            quantity, unit_price, line_price,
            status, pipe_size, assembly, clamp_selection, figure, notes, synced_at
        ) VALUES %s
        ON CONFLICT (fm_record_id, line_type) DO UPDATE SET
            job_number      = EXCLUDED.job_number,
            kf_quote        = EXCLUDED.kf_quote,
            line_nbr        = EXCLUDED.line_nbr,
            description     = EXCLUDED.description,
            tag             = EXCLUDED.tag,
            quantity        = EXCLUDED.quantity,
            unit_price      = EXCLUDED.unit_price,
            line_price      = EXCLUDED.line_price,
            status          = EXCLUDED.status,
            pipe_size       = EXCLUDED.pipe_size,
            assembly        = EXCLUDED.assembly,
            clamp_selection = EXCLUDED.clamp_selection,
            figure          = EXCLUDED.figure,
            notes           = EXCLUDED.notes,
            synced_at       = EXCLUDED.synced_at
    """, rows, page_size=500)

    conn.commit()
    cur.execute("SELECT line_type, COUNT(*) FROM quote_lines GROUP BY line_type ORDER BY line_type")
    for row in cur.fetchall():
        print(f"  {row[0]}: {row[1]:,} in DB")
    cur.close()
    conn.close()
    print("Done.")

if __name__ == "__main__":
    main()







