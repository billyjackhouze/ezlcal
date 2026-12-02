import psycopg, os
from dotenv import load_dotenv
from pathlib import Path
load_dotenv(Path(r"C:\Apps\ezlcal\backend\.env"))
with psycopg.connect(os.environ["DATABASE_URL"], row_factory=psycopg.rows.dict_row) as c:
    # Check accounts table has parent_id
    cols = c.execute("SELECT column_name FROM information_schema.columns WHERE table_name='accounts' ORDER BY ordinal_position").fetchall()
    print("accounts cols:", [r["column_name"] for r in cols])
    # Sample some parent relationships
    rows = c.execute("SELECT name, parent_id, root_id FROM accounts WHERE parent_id IS NOT NULL LIMIT 5").fetchall()
    for r in rows: print(dict(r))
