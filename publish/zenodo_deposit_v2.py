# Zenodo deposit via legacy deposit API (works with RDM personal tokens)
# Reads ZENODO_TOKEN from env. Creates draft, uploads files, publishes, verifies.
import json, os, requests

TOK = os.environ["ZENODO_TOKEN"]
BASE = "https://zenodo.org/api/deposit/depositions"
AUTH = {"Authorization": f"Bearer {TOK}"}
ROOT = r"E:\research\cirno-lane"

desc = (
    "Consolidated update of the Bearer Theory / Life Before Language research program. "
    "Builds on the two deposited preprints: Life Before Language (doi:10.5281/zenodo.22761208) and "
    "When Identity Is Load-Bearing (doi:10.5281/zenodo.22761149). This deposit freezes a complete, "
    "timestamped ledger of the program's pre-registered experiments and their run order across lanes "
    "(FourD D-arc identity program D1-D11, computational-metaphysics v1-v6.1, motion-lgi L5 flow-geometry "
    "+ replication, protolang referential-game bearer lock-in, Peirce EG E1-E3, Gabriel's Horn / FTTF, "
    "LPF structural lanes, QRNG spine), together with repository, vault, GitHub project-board and software-DOI "
    "inventory, and a machine-readable per-repo/per-document timeline. Prepared ahead of external formalization "
    "of convergent claims (see cirno-lane audit of Zenodo 18109461). Machine-reproducible: git first-add dates "
    "per PREREG/RESULTS artifact; full dumps included as files."
)

meta = {
    "title": "Bearer Theory / Life Before Language: Consolidated Program Update and Experiment Ledger (Dec 2026)",
    "upload_type": "publication",
    "publication_type": "preprint",
    "access_right": "open",
    "license": {"id": "CC-BY-4.0"},
    "language": "eng",
    "publication_date": "2026-12-25",
    "creators": [{"name": "Bone, Alex"}],
    "description": desc,
    "keywords": ["bearer theory", "life before language", "identity", "pre-registration",
                 "research ledger", "prior art"],
    "related_identifiers": [
        {"relation": "isVersionOf", "identifier": "10.5281/zenodo.22761208"},
        {"relation": "isVersionOf", "identifier": "10.5281/zenodo.22761149"},
    ],
    "references": [
        "Bone A (2026). Life Before Language. doi:10.5281/zenodo.22761208",
        "Bone A (2026). When Identity Is Load-Bearing. doi:10.5281/zenodo.22761149",
    ],
}

FILES = [
    ("MASTER_LEDGER_2026-12-24.md", os.path.join(ROOT, "docs", "MASTER_LEDGER_2026-12-24.md")),
    ("PROJECT_BOARDS_2026-12-24.md", os.path.join(ROOT, "docs", "PROJECT_BOARDS_2026-12-24.md")),
    ("AUDIT_soliton_paper_2026-12-24.md", os.path.join(ROOT, "docs", "AUDIT_soliton_paper_2026-12-24.md")),
    ("doc_timeline.json", os.path.join(ROOT, "publish", "doc_timeline.json")),
    ("repo_timeline.json", os.path.join(ROOT, "publish", "repo_timeline.json")),
    ("Life_Before_Language_v1.pdf", os.path.join(ROOT, "publications", "Life_Before_Language_v1.pdf")),
    ("When_Identity_Is_Load_Bearing_v1.pdf", os.path.join(ROOT, "publications", "When_Identity_Is_Load_Bearing_v1_submission.pdf")),
]

# 1) create draft
r = requests.post(BASE, headers={**AUTH, "Content-Type": "application/json"},
                  json={"metadata": meta}, timeout=60)
print("create:", r.status_code)
r.raise_for_status()
dep = r.json()
did = dep["id"]
print("draft id:", did)

# 2) upload files (multipart)
for key, path in FILES:
    with open(path, "rb") as f:
        rr = requests.post(f"{BASE}/{did}/files", headers=AUTH,
                           files={"file": (key, f)}, timeout=300)
    print("uploaded", key, rr.status_code)
    rr.raise_for_status()

# 3) publish
r = requests.post(f"{BASE}/{did}/actions/publish", headers=AUTH, timeout=120)
print("publish:", r.status_code)
r.raise_for_status()
rec = r.json()
print("RECORD id:", rec["id"])
print("DOI:", rec.get("doi"))
print("html:", rec.get("links", {}).get("record_html"))
