# Zenodo deposit: consolidated program ledger (Dec 2026)
# Reads ZENODO_TOKEN from env. Creates draft, uploads files, publishes, verifies.
import json, os, sys, requests

TOK = os.environ["ZENODO_TOKEN"]
BASE = "https://zenodo.org/api"
H = {"Authorization": f"Bearer {TOK}", "Content-Type": "application/json"}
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
    "publication_date": "2026-12-25",
    "creators": [{"person_or_org": {"name": "Bone, Alex", "type": "personal"}}],
    "resource_type": {"id": "publication"},
    "language": {"id": "eng"},
    "license": {"id": "cc-by-4.0"},
    "access_right": {"id": "open"},
    "description": desc,
    "keywords": ["bearer theory", "life before language", "identity", "pre-registration",
                 "research ledger", "prior art"],
    "related_identifiers": [
        {"identifier": "10.5281/zenodo.22761208", "relation_type": {"id": "is_version_of"},
         "resource_type": {"id": "publication"}},
        {"identifier": "10.5281/zenodo.22761149", "relation_type": {"id": "is_version_of"},
         "resource_type": {"id": "publication"}},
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
r = requests.post(f"{BASE}/records", headers=H, json={"metadata": meta}, timeout=60)
r.raise_for_status()
draft = r.json()
did = draft["id"]
print("draft id:", did)

# 2) register files
r = requests.post(f"{BASE}/records/drafts/{did}/files", headers=H,
                  json=[{"key": k} for k, _ in FILES], timeout=60)
r.raise_for_status()
links = {e["key"]: e["link"] for e in r.json()["entries"]}

# 3) upload contents
for key, path in FILES:
    with open(path, "rb") as f:
        rr = requests.put(links[key], headers={"Authorization": f"Bearer {TOK}"},
                          data=f, timeout=300)
    print("uploaded", key, rr.status_code)
    rr.raise_for_status()

# 4) publish
r = requests.post(f"{BASE}/records/drafts/{did}/actions/publish", headers=H, timeout=120)
print("publish:", r.status_code)
r.raise_for_status()
rec = r.json()
print("RECORD id:", rec["id"])
print("DOI:", rec["concept_recid"] if "concept_recid" in rec else rec.get("doi"))
print("links self:", rec["links"].get("self"))
print("doi_url:", rec["links"].get("doi_url"))
