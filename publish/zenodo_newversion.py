# New version of Zenodo record 25622524: drop AUDIT_soliton file, neutralize description.
import os, sys, time, requests

TOK = os.environ["ZENODO_TOKEN"]
BASE = "https://zenodo.org/api/deposit/depositions"
AUTH = {"Authorization": f"Bearer {TOK}"}
JH = {**AUTH, "Content-Type": "application/json"}
REC = 25622524

# 1) new version draft
r = requests.post(f"{BASE}/{REC}/actions/newversion", headers=AUTH, timeout=60)
print("newversion:", r.status_code, flush=True)
r.raise_for_status()
dep = r.json()
did = dep["id"]
print("draft id:", did, flush=True)

# 2) get draft, delete the audit file
r = requests.get(f"{BASE}/{did}", headers=AUTH, timeout=60)
r.raise_for_status()
d = r.json()
for f in d.get("files", []):
    if "AUDIT" in f["filename"]:
        rr = requests.delete(f"{BASE}/{did}/files/{f['id']}", headers=AUTH, timeout=60)
        print("deleted", f["filename"], rr.status_code, flush=True)
        rr.raise_for_status()

# 3) neutralize description
desc = (
    "Consolidated update of the Bearer Theory / Life Before Language research program. "
    "Builds on the two deposited preprints: Life Before Language (doi:10.5281/zenodo.22761208) and "
    "When Identity Is Load-Bearing (doi:10.5281/zenodo.22761149). This deposit freezes a complete, "
    "timestamped ledger of the program's pre-registered experiments and their run order across lanes "
    "(FourD D-arc identity program D1-D11, computational-metaphysics v1-v6.1, motion-lgi L5 flow-geometry "
    "+ replication, protolang referential-game bearer lock-in, Peirce EG E1-E3, Gabriel's Horn / FTTF, "
    "LPF structural lanes, QRNG spine), together with repository, vault, GitHub project-board and software-DOI "
    "inventory, and a machine-readable per-repo/per-document timeline (97 repos; program GitHub origin "
    "2025-12-01). Machine-reproducible: git first-add dates per PREREG/RESULTS artifact; full dumps included "
    "as files. Deposit purpose: prior-art timestamping."
)
meta = d["metadata"]
meta["description"] = desc
meta.pop("references", None)
r = requests.put(f"{BASE}/{did}", headers=JH, json={"metadata": meta}, timeout=60)
print("meta update:", r.status_code, flush=True)
r.raise_for_status()

# 4) publish
r = requests.post(f"{BASE}/{did}/actions/publish", headers=AUTH, timeout=180)
print("publish:", r.status_code, flush=True)
r.raise_for_status()
rec = r.json()
print("NEW RECORD id:", rec["id"], flush=True)
print("NEW DOI:", rec.get("doi"), flush=True)
print("concept:", rec.get("conceptdoi") or rec.get("links", {}).get("record_html"), flush=True)
