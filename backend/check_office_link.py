import psycopg, os
from dotenv import load_dotenv
from pathlib import Path
load_dotenv(Path(r"C:\Apps\ezlcal\backend\.env"))
with psycopg.connect(os.environ["DATABASE_URL"], row_factory=psycopg.rows.dict_row) as c:
    # Check if contacts has office_id
    cols = c.execute("SELECT column_name FROM information_schema.columns WHERE table_name='contacts' ORDER BY ordinal_position").fetchall()
    print("contacts cols:", [r["column_name"] for r in cols])
    
    # Check account_offices columns
    cols2 = c.execute("SELECT column_name FROM information_schema.columns WHERE table_name='account_offices' ORDER BY ordinal_position").fetchall()
    print("account_offices cols:", [r["column_name"] for r in cols2])
    
    # Sample offices for White Water Midstream
    rows = c.execute("""
        SELECT o.id, o.office_type, o.address, o.city, o.state, a.name
        FROM account_offices o
        JOIN accounts a ON a.id=o.account_id
        WHERE a.name ILIKE '%white water%' AND NOT o.deleted
        LIMIT 5
    """).fetchall()
    print("\nSample offices:")
    for r in rows: print(dict(r))
