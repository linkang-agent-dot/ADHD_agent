"""Publish the approved single-file survey to no-billing Firebase Hosting via REST.

Credentials remain in gcloud's own store; no tokens are saved to this project.
The existing Workspace/OAuth/Forms configuration is never changed.
"""
from pathlib import Path
import gzip
import hashlib
import json
import re
import subprocess
import time
from urllib.parse import urlparse
import requests

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
PROJECT = "calm-repeater-489707-n1"
STATE = HERE / "deployment.json"
state = json.loads(STATE.read_text(encoding="utf-8")) if STATE.exists() else {"project_id": PROJECT}
assert state["project_id"] == PROJECT

def save():
    STATE.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")

def note(message):
    print(message, flush=True)

auth = subprocess.run(["gcloud.cmd", "auth", "print-access-token"], capture_output=True, timeout=45)
if auth.returncode:
    raise RuntimeError("Google Cloud login is required")
session = requests.Session()
session.headers["Authorization"] = "Bearer " + auth.stdout.decode().strip()
session.headers["x-goog-user-project"] = PROJECT

def api(method, url, **kwargs):
    assert urlparse(url).hostname in {
        "firebase.googleapis.com", "firebasehosting.googleapis.com",
        "upload-firebasehosting.googleapis.com", "cloudbilling.googleapis.com",
    }
    response = session.request(method, url, timeout=60, **kwargs)
    if not response.ok:
        try:
            error = response.json().get("error", {})
        except ValueError:
            error = {"message": "Non-JSON response"}
        state["last_error"] = {"http": response.status_code, "url": url, "error": error}
        save()
        raise RuntimeError(json.dumps(state["last_error"], ensure_ascii=False))
    return response.json() if response.content else {}

def run():
    source = ROOT / "public-release" / "index.html"
    assert [p.name for p in source.parent.iterdir()] == ["index.html"]
    raw = source.read_bytes()
    text = raw.decode("utf-8")
    assert "PRIVATE KEY-----" not in text
    assert not re.search(r'''(?i)(?:token|api[_-]?key|secret|password|passwd)\s*[=:]\s*["'][^"']{8,}["']''', text)
    sha = hashlib.sha256(raw).hexdigest()
    assert state.get("source_sha256", sha) == sha, "Source changed: review before creating another release"
    state["source_sha256"] = sha
    billing = api("GET", f"https://cloudbilling.googleapis.com/v1/projects/{PROJECT}/billingInfo",
                  headers={"x-goog-user-project": None})
    assert billing.get("billingEnabled") is False, "Expected an unbilled project; stopped"
    state["billing_enabled"] = False
    save()
    note("Verified: no Cloud Billing account is enabled")

    management = "https://firebase.googleapis.com/v1beta1/"
    if not state.get("firebase_project_ready"):
        response = session.get(management + "projects/" + PROJECT, timeout=30)
        if response.ok:
            state["firebase_project_ready"] = True
            save()
        else:
            assert response.status_code == 404, "Firebase project lookup failed; not retrying a mutation"
            if not state.get("add_firebase_operation"):
                operation = api("POST", management + "projects/" + PROJECT + ":addFirebase", json={})
                state["add_firebase_operation"] = operation["name"]
                save()
            deadline = time.monotonic() + 180
            while time.monotonic() < deadline:
                operation = api("GET", management + state["add_firebase_operation"])
                if operation.get("done"):
                    if operation.get("error"):
                        state["last_error"] = operation["error"]
                        save()
                        raise RuntimeError(json.dumps(operation["error"]))
                    state["firebase_project_ready"] = True
                    save()
                    break
                note("Firebase project setup pending")
                time.sleep(3)
            assert state.get("firebase_project_ready"), "Firebase setup is still pending; operation saved"
    note("Firebase project ready")
    hosting = "https://firebasehosting.googleapis.com/v1beta1/"
    site_id = state.get("site_id", "tavern-legend-survey")
    if not state.get("site_created"):
        listing = api("GET", hosting + f"projects/{PROJECT}/sites")
        owned = {site["name"].rsplit("/", 1)[-1]: site for site in listing.get("sites", [])}
        if site_id not in owned:
            site = api("POST", hosting + f"projects/{PROJECT}/sites", params={"siteId": site_id}, json={})
        else:
            site = owned[site_id]
        state.update(site_id=site_id, site_name=site["name"], url=site["defaultUrl"], site_created=True)
        save()
    note("Hosting site: " + state["url"])
    if not state.get("version_name"):
        version = api("POST", hosting + f"sites/{site_id}/versions", json={"config": {"headers": [{
            "glob": "**", "headers": {"Cache-Control": "no-cache", "X-Content-Type-Options": "nosniff"}
        }]}})
        state["version_name"] = version["name"]
        save()
    version = state["version_name"]
    if not state.get("version_finalized"):
        compressed = gzip.compress(raw, compresslevel=9, mtime=0)
        digest = hashlib.sha256(compressed).hexdigest()
        populate = api("POST", hosting + version + ":populateFiles", json={"files": {"/index.html": digest}})
        if digest in populate.get("uploadRequiredHashes", []):
            api("POST", populate["uploadUrl"].rstrip("/") + "/" + digest,
                data=compressed, headers={"Content-Type": "application/octet-stream"})
        result = api("PATCH", hosting + version, params={"updateMask": "status"}, json={"status": "FINALIZED"})
        assert result["status"] == "FINALIZED"
        state["version_finalized"] = True
        save()
    if not state.get("release_name"):
        releases = api("GET", hosting + f"sites/{site_id}/releases", params={"pageSize": 20})
        matching = [x for x in releases.get("releases", []) if x.get("version", {}).get("name") == version]
        release = matching[0] if matching else api("POST", hosting + f"sites/{site_id}/releases", params={"versionName": version}, json={})
        state["release_name"] = release["name"]
        state["release_time"] = release.get("releaseTime")
        save()
    state["status"] = "deployed_pending_public_verification"
    state.pop("last_error", None)
    save()
    note("Released: " + state["url"])

if __name__ == "__main__":
    run()
