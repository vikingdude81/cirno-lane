# Resume deposit 25622524: upload files then publish. Safe to re-run (skips existing files).
import json, os, sys, time, requests

TOK = os.environ["ZENODO_TOKEN"]
BASE = "https://zenodo.org/api/deposit/depositions"
AUTH = {"Authorization": f"Bearer {TOK}"}
ROOT = r"E:\research\cirno-lane"
DID = 25622524

FILES = [
    ("MASTER_LEDGER_2026-12-24.md", os.path.join(ROOT, "docs", "MASTER_LEDGER_2026-12-24.md")),
    ("PROJECT_BOARDS_2026-12-24.md", os.path.join(ROOT, "docs", "PROJECT_BOARDS_2026-12-24.md")),
    ("AUDIT_soliton_paper_2026-12-24.md", os.path.join(ROOT, "docs", "AUDIT_soliton_paper_2026-12-24.md")),
    ("doc_timeline.json", os.path.join(ROOT, "publish", "doc_timeline.json")),
    ("repo_timeline.json", os.path.join(ROOT, "publish", "repo_timeline.json")),
    ("Life_Before_Language_v1.pdf", os.path.join(ROOT, "publications", "Life_Before_Language_v1.pdf")),
    ("When_Identity_Is_Load_Bearing_v1.pdf", os.path.join(ROOT, "publications", "When_Identity_Is_Load_Bearing_v1_submission.pdf")),
]

def have_files():
    r = requests.get(f"{BASE}/{DID}", headers=AUTH, timeout=60)
    r.raise_for_status()
    return {f["filename"] for f in r.json().get("files", [])}

for key, path in FILES:
    for attempt in range(3):
        if key in have_files():
            print("exists", key, flush=True); break
        try:
            sz = os.path.getsize(path)
            print("uploading", key, f"{sz}B attempt", attempt+1, flush=True)
            with open(path, "rb") as f:
                rr = requests.post(f"{BASE}/{DID}/files", headers=AUTH,
                                   files={"file": (key, f)}, timeout=180)
            print(" ->", rr.status_code, flush=True)
            if rr.status_code < 400:
                break
        except Exception as e:
            print(" !", type(e).__name__, str(e)[:120], flush=True)
        time.sleep(5)
    else:
        print("FAILED", key, flush=True); sys.exit(1)

print("final file set:", sorted(have_files()), flush=True)
r = requests.post(f"{BASE}/{DID}/actions/publish", headers=AUTH, timeout=180)
print("publish:", r.status_code, flush=True)
if r.status_code < 400:
    rec = r.json()
    print("RECORD id:", rec["id"], flush=True)
    print("DOI:", rec.get("doi"), flush=True)
    print("html:", rec.get("links", {}).get("record_html"), flush=True)
else:
    print(r.text[:800], flush=True)
    sys.exit(1)
