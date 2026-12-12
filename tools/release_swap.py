"""Replace the APK attached to a GitHub release with a freshly built one.

release.py is idempotent: if an asset with the same name exists it leaves it
alone. That is normally what you want, but here we have just rebuilt the APK
with a corrected version, so the stale asset has to go first.
"""
import json
import subprocess
import sys
import urllib.request
from pathlib import Path

REPO = "SeanTheGoon67/Anya-AI"
TAG = sys.argv[1]
APK = Path(sys.argv[2])

# the token lives in the credential manager, not the environment
out = subprocess.run(
    [r"C:\Program Files\Git\mingw64\bin\git-credential-manager.exe", "get"],
    input="protocol=https\nhost=github.com\n\n",
    capture_output=True, text=True, check=True).stdout
token = next(l.split("=", 1)[1] for l in out.splitlines()
             if l.startswith("password="))


def api(url, method="GET", data=None, ctype=None):
    r = urllib.request.Request(url, method=method, data=data)
    r.add_header("Authorization", "token " + token)
    r.add_header("User-Agent", "anya-release")
    r.add_header("Accept", "application/vnd.github+json")
    if ctype:
        r.add_header("Content-Type", ctype)
    return urllib.request.urlopen(r, timeout=120)


rel = json.load(api(f"https://api.github.com/repos/{REPO}/releases/tags/{TAG}"))
for a in rel["assets"]:
    if a["name"] == APK.name:
        print(f"removing old asset {a['name']} ({a['size']} bytes)")
        api(f"https://api.github.com/repos/{REPO}/releases/assets/{a['id']}",
            method="DELETE")

data = APK.read_bytes()
url = (rel["upload_url"].split("{")[0]
       + f"?name={APK.name}&label={APK.name}")
res = api(url, method="POST", data=data,
          ctype="application/vnd.android.package-archive")
print("upload status:", res.status, len(data), "bytes")

rel = json.load(api(f"https://api.github.com/repos/{REPO}/releases/tags/{TAG}"))
for a in rel["assets"]:
    print("attached:", a["name"], a["size"], "bytes", a["browser_download_url"])
