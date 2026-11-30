import json
import base64
from pathlib import Path
from getpass import getpass
from urllib.request import Request, urlopen
from urllib.error import HTTPError

BASE = "https://smartregion-logistics-v3.onrender.com"
KEY = getpass("Enter BASYX API key: ").strip()

if not KEY:
    raise SystemExit("API key is required")

seed = Path(__file__).resolve().parents[1] / (
    "AAS/repository_seed/SmartRegion_Repository_Seed.json"
)

data = json.loads(seed.read_text())

def request(method, endpoint, payload=None):
    req = Request(
        BASE + endpoint,
        data=json.dumps(payload).encode() if payload is not None else None,
        headers={
            "X-API-Key": KEY,
            "Content-Type": "application/json"
        },
        method=method
    )
    return urlopen(req, timeout=180)

def import_items(endpoint, items):
    for item in items:
        identifier = base64.urlsafe_b64encode(
            item["id"].encode()
        ).decode().rstrip("=")

        name = item.get("idShort", item["id"])

        try:
            with request("GET", f"/{endpoint}/{identifier}"):
                print("SKIPPED:", name, "- already exists")
            continue
        except HTTPError as e:
            if e.code != 404:
                raise

        with request("POST", f"/{endpoint}", item) as r:
            print("IMPORTED:", name, r.status)

print("\nImporting submodels...")
import_items("submodels", data["submodels"])

print("\nImporting AAS shells...")
import_items("shells", data["assetAdministrationShells"])

print("\nVerifying cloud repository...")

for endpoint in ["shells", "submodels"]:
    with request("GET", f"/{endpoint}") as r:
        result = json.loads(r.read())
        print(endpoint, ":", len(result["result"]))

print("\nIMPORT COMPLETED")
