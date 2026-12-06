import psycopg, os
from dotenv import load_dotenv
from pathlib import Path
load_dotenv(Path(r"C:\Apps\ezlcal\backend\.env"))
with psycopg.connect(os.environ["DATABASE_URL"]) as c:
    # Add website column if not exists
    c.execute("""
        ALTER TABLE contacts ADD COLUMN IF NOT EXISTS website text NOT NULL DEFAULT ''
    """)
    print("OK: website column added")
    
    # Check columns now
    cols = c.execute("""
        SELECT column_name FROM information_schema.columns 
        WHERE table_name='contacts' ORDER BY ordinal_position
    """).fetchall()
    print("Columns:", [r[0] for r in cols])
