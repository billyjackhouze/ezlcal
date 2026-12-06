import psycopg, os
from dotenv import load_dotenv
from pathlib import Path
load_dotenv(Path(r"C:\Apps\ezlcal\backend\.env"))
with psycopg.connect(os.environ["DATABASE_URL"]) as c:
    c.execute("ALTER TABLE contacts ADD COLUMN IF NOT EXISTS office_id text")
    c.execute("ALTER TABLE accounts ADD COLUMN IF NOT EXISTS primary_contact_id text")
    
    # Backfill office_id on contacts from account_offices.contact_id
    c.execute("""
        UPDATE contacts ct
        SET office_id = sub.office_id
        FROM (
            SELECT contact_id, id as office_id,
                   ROW_NUMBER() OVER (PARTITION BY contact_id ORDER BY updated_at DESC) as rn
            FROM account_offices
            WHERE contact_id IS NOT NULL AND NOT deleted
        ) sub
        WHERE ct.id = sub.contact_id AND sub.rn = 1
    """)
    r = c.execute("SELECT COUNT(*) FROM contacts WHERE office_id IS NOT NULL").fetchone()
    print(f"OK: {r[0]} contacts backfilled with office_id")
