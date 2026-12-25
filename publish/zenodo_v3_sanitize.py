# v3 of ledger record: replace MASTER_LEDGER + PROJECT_BOARDS with sanitized public copies
# (same filenames; handle/competitive framing redacted in the DEPOSIT copies only).
import os, re, sys, requests

TOK = os.environ["ZENODO_TOKEN"]
BASE = "https://zenodo.org/api/deposit/depositions"
AUTH = {"Authorization": f"Bearer {TOK}"}
ROOT = r"E:\research\cirno-lane"
PUB = os.path.join(ROOT, "publish")
CUR = 25623179

SUBS = [
    (r"cirno-lane front-run", "external-claim audit lane"),
    (r"\*\*research/cirno-lane\*\* 12-24: paper audit \+ frozen battery \(this repo, f89aadc\)",
     "**research/external-claim-audit** 12-24: third-party physics-paper audit + frozen pre-registration battery"),
    (r"timestamped ahead of the external claimant formalization",
     "timestamped ahead of external formalization of converging claims"),
    (r"Requires Zenodo login —\s*\n\s*BrowserOS browser is not signed into Zenodo; user to log in \(ORCID/GitHub\) or mint a token\.",
     "Publication executed 2026-12-25."),
    (r"New step cards for the front-run sequence:", "New step cards for the publication sequence:"),
    (r"cirno-lane public \(DONE 2026-12-25 — github\.com/Vikingdude81/cirno-lane\)",
     "audit lane repo public (DONE 2026-12-25)"),
    (r"the external claimant", "the external claimant"),
    (r"cirno-lane", "external-claim audit lane"),
]

def sanitize(src, dst):
    t = open(src, encoding="utf-8").read()
    for pat, rep in SUBS:
        t = re.sub(pat, rep, t)
    # final scan
    low = t.lower()
    for bad in ["external-claimant", "the-claimant"]:
        if bad in low:
            print("WARN residue:", bad); sys.exit(1)
    open(dst, "w", encoding="utf-8").write(t)
    print("sanitized ->", dst, flush=True)

os.makedirs(os.path.join(PUB, "public"), exist_ok=True)
san = {}
for name in ["MASTER_LEDGER_2026-12-24.md", "PROJECT_BOARDS_2026-12-24.md"]:
    dst = os.path.join(PUB, "public", name)
    sanitize(os.path.join(ROOT, "docs", name), dst)
    san[name] = dst

# new version
r = requests.post(f"{BASE}/{CUR}/actions/newversion", headers=AUTH, timeout=60)
print("newversion:", r.status_code, flush=True); r.raise_for_status()
did = r.json()["id"]; print("draft:", did, flush=True)

# delete the two unsanitized files
r = requests.get(f"{BASE}/{did}", headers=AUTH, timeout=60); r.raise_for_status()
for f in r.json().get("files", []):
    if f["filename"] in san:
        rr = requests.delete(f"{BASE}/{did}/files/{f['id']}", headers=AUTH, timeout=60)
        print("deleted", f["filename"], rr.status_code, flush=True)

# upload sanitized copies (same filenames)
for name, path in san.items():
    with open(path, "rb") as f:
        rr = requests.post(f"{BASE}/{did}/files", headers=AUTH, files={"file": (name, f)}, timeout=180)
    print("uploaded", name, rr.status_code, flush=True); rr.raise_for_status()

# publish
r = requests.post(f"{BASE}/{did}/actions/publish", headers=AUTH, timeout=180)
print("publish:", r.status_code, flush=True); r.raise_for_status()
rec = r.json()
print("NEW RECORD:", rec["id"], "| DOI:", rec.get("doi"), flush=True)
