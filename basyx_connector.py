"""
BaSyx REST API Connector
Pushes hierarchical AAS to Eclipse BaSyx AAS Environment Server
Architecture: Python → REST API → BaSyx (Docker) → AAS Storage
"""
import requests, base64, json
from typing import Optional

class BaSyxConnector:
    def __init__(self, base_url="http://localhost:8081"):
        self.base_url = base_url.rstrip("/")
        self.headers  = {"Content-Type":"application/json","Accept":"application/json"}

    def _b64(self, s): return base64.urlsafe_b64encode(s.encode()).decode().rstrip("=")
    def _get(self, ep): return requests.get(f"{self.base_url}{ep}", headers=self.headers, timeout=10)
    def _post(self, ep, payload): return requests.post(f"{self.base_url}{ep}", headers=self.headers, json=payload, timeout=10)
    def _put(self, ep, payload):  return requests.put(f"{self.base_url}{ep}",  headers=self.headers, json=payload, timeout=10)

    def check_connection(self):
        try:
            r = self._get("/shells")
            if r.status_code in (200,404):
                print(f"[BaSyx] ✓ Connected: {self.base_url}")
                return True
        except: pass
        print(f"[BaSyx] ✗ Cannot reach {self.base_url}")
        print("[BaSyx]   Start with: docker-compose up -d")
        return False

    def upload_submodel(self, sm):
        sm_id = sm["id"]
        r = self._post("/submodels", sm)
        if r.status_code == 201:
            print(f"[BaSyx] ✓ Submodel created: {sm_id}")
            return True
        elif r.status_code == 409:
            r2 = self._put(f"/submodels/{self._b64(sm_id)}", sm)
            if r2.status_code in (200,204):
                print(f"[BaSyx] ↻ Submodel updated: {sm_id}")
                return True
        print(f"[BaSyx] ✗ Submodel failed: {sm_id} — {r.status_code}")
        return False

    def upload_shell(self, shell):
        shell_id = shell["id"]
        r = self._post("/shells", shell)
        if r.status_code == 201:
            print(f"[BaSyx] ✓ Shell created: {shell_id}")
            return True
        elif r.status_code == 409:
            r2 = self._put(f"/shells/{self._b64(shell_id)}", shell)
            if r2.status_code in (200,204):
                print(f"[BaSyx] ↻ Shell updated: {shell_id}")
                return True
        print(f"[BaSyx] ✗ Shell failed: {shell_id} — {r.status_code}")
        return False

    def push_environment(self, aas_env):
        print("\n[BaSyx] Pushing Industry 4.0 AAS environment...")
        ok = True
        for sm in aas_env.get("submodels",[]):
            ok = self.upload_submodel(sm) and ok
        for shell in aas_env.get("assetAdministrationShells",[]):
            ok = self.upload_shell(shell) and ok
        status = "✓ All uploaded" if ok else "⚠ Some failures"
        print(f"\n[BaSyx] {status} — Browse: http://localhost:3000")
        return ok

    def get_factory_emissions(self):
        r = self._get("/submodels/dXJuOmluZHVzdHJ5NDA6c3VibW9kZWw6ZmFjdG9yeTpjYXJib24")
        return r.json() if r.status_code == 200 else None
