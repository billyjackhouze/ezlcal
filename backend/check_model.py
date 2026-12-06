import psycopg, os
from dotenv import load_dotenv
from pathlib import Path
load_dotenv(Path(r"C:\Apps\ezlcal\backend\.env"))
with psycopg.connect(os.environ["DATABASE_URL"], row_factory=psycopg.rows.dict_row) as c:
    # Check contact_accounts columns
    cols = c.execute("SELECT column_name FROM information_schema.columns WHERE table_name='contact_accounts' ORDER BY ordinal_position").fetchall()
    print("contact_accounts:", [r["column_name"] for r in cols])
    
    # Check accounts columns
    cols2 = c.execute("SELECT column_name FROM information_schema.columns WHERE table_name='accounts' ORDER BY ordinal_position").fetchall()
    print("accounts:", [r["column_name"] for r in cols2])
    
    # How many contacts share offices currently
    r = c.execute("SELECT COUNT(*) FROM account_offices WHERE contact_id IS NOT NULL").fetchone()
    print("offices with contact_id:", r["count"])
