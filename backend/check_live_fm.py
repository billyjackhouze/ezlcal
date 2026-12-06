import urllib.request, json, os, base64, ssl
from dotenv import load_dotenv
from pathlib import Path
load_dotenv(Path(r"C:\Apps\ezlcal\backend\.env"))

host = os.environ.get("FM_LIVE_HOST","").replace("https://","").replace("http://","")
db = os.environ.get("FM_LIVE_DB","")
user = os.environ.get("FM_LIVE_USER","")
pw = os.environ.get("FM_LIVE_PASSWORD","")
print(f"Host: {host}, DB: {db}, User: {user}")

creds = base64.b64encode(f"{user}:{pw}".encode()).decode()
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

req = urllib.request.Request(
    f"https://{host}/fmi/data/v1/databases/{db}/sessions",
    data=b"{}",
    headers={"Content-Type":"application/json","Authorization":f"Basic {creds}"},
    method="POST"
)
try:
    with urllib.request.urlopen(req, context=ctx, timeout=15) as r:
        data = json.loads(r.read())
        token = data["response"]["token"]
        print("Login OK — token:", token[:10])
        # List layouts
        req2 = urllib.request.Request(
            f"https://{host}/fmi/data/v1/databases/{db}/layouts",
            headers={"Authorization":f"Bearer {token}"}
        )
        with urllib.request.urlopen(req2, context=ctx, timeout=15) as r2:
            layouts = json.loads(r2.read())["response"]["layouts"]
            print(f"Layouts ({len(layouts)}):")
            for l in layouts[:20]:
                print(" ", l.get("name",""))
except Exception as e:
    print("ERROR:", e)
