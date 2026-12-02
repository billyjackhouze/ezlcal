import urllib.request, json, os, base64, ssl
from dotenv import load_dotenv
from pathlib import Path
load_dotenv(Path(r"C:\Apps\ezlcal\backend\.env"))

host = os.environ.get("FM_HOST","").replace("https://","").replace("http://","")
db = os.environ.get("FM_DB","")
user = os.environ.get("FM_USER","")
pw = os.environ.get("FM_PASSWORD","")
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
with urllib.request.urlopen(req, context=ctx) as r:
    token = json.loads(r.read())["response"]["token"]
print("Token OK:", token[:10])

req2 = urllib.request.Request(
    f"https://{host}/fmi/data/v1/databases/{db}/layouts",
    headers={"Authorization":f"Bearer {token}"}
)
with urllib.request.urlopen(req2, context=ctx) as r:
    layouts = json.loads(r.read())["response"]["layouts"]

keywords = ["clamp","pipe","jack","specialty","structural","API_","SCHEDULE"]
print("\nMatching layouts:")
for l in layouts:
    name = l.get("name","")
    if any(k.lower() in name.lower() for k in keywords):
        print(" ", name)
