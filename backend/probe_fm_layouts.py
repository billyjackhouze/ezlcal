import urllib.request, json, os
from dotenv import load_dotenv
from pathlib import Path
load_dotenv(Path(r"C:\Apps\ezlcal\backend\.env"))

host = os.environ.get("FM_HOST", "fms26.alamark.com")
db = os.environ.get("FM_DATABASE", "ez-line")
user = os.environ.get("FM_USER", "")
pw = os.environ.get("FM_PASSWORD", "")

import base64
creds = base64.b64encode(f"{user}:{pw}".encode()).decode()

# Login
req = urllib.request.Request(
    f"https://{host}/fmi/data/v1/databases/{db}/sessions",
    data=b"{}",
    headers={"Content-Type":"application/json","Authorization":f"Basic {creds}"},
    method="POST"
)
import ssl
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

with urllib.request.urlopen(req, context=ctx) as r:
    token = json.loads(r.read())["response"]["token"]
print("Token:", token[:10])

# List layouts
req2 = urllib.request.Request(
    f"https://{host}/fmi/data/v1/databases/{db}/layouts",
    headers={"Authorization":f"Bearer {token}"}
)
with urllib.request.urlopen(req2, context=ctx) as r:
    layouts = json.loads(r.read())["response"]["layouts"]

# Find clamp/pipejack/specialty layouts
keywords = ["clamp","pipe","jack","specialty","structural","schedule","API"]
for l in layouts:
    name = l.get("name","")
    if any(k.lower() in name.lower() for k in keywords):
        print(name)
