import json
from typing import Dict, Any, List


class StatePromptSerializer:
    """
    Serializes the current pentest graph state into a
    planner-specific, READ-ONLY view.
    """

    def __init__(
        self,
        max_tasks: int = 10,
        max_assets: int = 10,
        max_vulns: int = 5,
        max_exploits: int = 5,
    ):
        self.max_tasks = max_tasks
        self.max_assets = max_assets
        self.max_vulns = max_vulns
        self.max_exploits = max_exploits

    # --------------------------------------------------
    # Public API
    # --------------------------------------------------
    def serialize(self, state: Dict[str, Any]) -> str:
        planner_view = {
            "tasks": self._serialize_tasks(state.get("tasks", {})),
            "assets": self._serialize_assets(state.get("assets", {})),
            "vulnerabilities": self._serialize_vulnerabilities(
                state.get("vulnerabilities", {})
            ),
            "exploits": self._serialize_exploits(
                state.get("exploits", {})
            ),
        }

        return json.dumps(planner_view, indent=2)

    # --------------------------------------------------
    # Tasks (semantic + recency aware)
    # --------------------------------------------------
    def _serialize_tasks(self, tasks: Dict[str, Dict]) -> List[Dict]:
        """
        Include:
        - all pending tasks
        - most recently completed tasks (up to max_tasks)
        """

        pending = []
        completed = []

        for task in tasks.values():
            entry = {
                "id": task["id"],
                "category": task["category"],
                "description": task["description"],
                "target": task.get("target_asset"),
                "status": task["status"],
                "depends_on": task.get("depends_on", []),
                "produced_assets": task.get("produced_assets", []),
            }

            if task["status"] == "pending":
                pending.append(entry)
            elif task["status"] == "completed":
                completed.append(entry)

        # Assume tasks are appended chronologically
        completed = completed[-self.max_tasks:]

        return pending + completed

    # --------------------------------------------------
    # Assets (multi-type, planner-friendly)
    # --------------------------------------------------
    def _serialize_assets(
        self,
        assets: Dict[str, Dict]
    ) -> List[Dict[str, Any]]:
        """
        Serialize assets for planner consumption.
        Supports multiple asset types (host, service, endpoint).
        """

        serialized: List[Dict[str, Any]] = []

        for asset in assets.values():
            asset_type = asset.get("type")

            base = {
                "id": asset.get("id"),
                "type": asset_type,
                "value": asset.get("value"),
                "discovered_by": asset.get("discovered_by"),
                "metadata": asset.get("metadata", {}),
            }

            # -----------------------------
            # Host
            # -----------------------------
            if asset_type == "host":
                base.update({
                    "services": asset.get("services", [])
                })

            # -----------------------------
            # Service
            # -----------------------------
            elif asset_type == "service":
                base.update({
                    "host": asset.get("host"),
                    "port": asset.get("port"),
                    "protocol": asset.get("protocol"),
                    "endpoints": asset.get("endpoints", [])
                })

            # -----------------------------
            # Endpoint
            # -----------------------------
            elif asset_type == "endpoint":
                base.update({
                    "service": asset.get("service"),
                    "path": asset.get("path"),
                    "methods": asset.get("methods", []),
                    "auth_required": asset.get("auth_required")
                })

            # -----------------------------
            # Fallback (future asset types)
            # -----------------------------
            else:
                base.update({
                    "raw": asset
                })

            serialized.append(base)

        # Keep only most recent / relevant assets
        return serialized[-self.max_assets:]

    # --------------------------------------------------
    # Vulnerabilities (confirmed only)
    # --------------------------------------------------
    def _serialize_vulnerabilities(self, vulns: Dict[str, Dict]) -> List[Dict]:
        confirmed = [
            {
                "id": v["id"],
                "category": v["category"],
                "asset": v["asset"],
                "confidence": v.get("confidence"),
                "discovered_by": v.get("discovered_by"),
            }
            for v in vulns.values()
            if v.get("status") == "confirmed"
        ]

        return confirmed[-self.max_vulns:]

    # --------------------------------------------------
    # Exploit Attempts (recent signal)
    # --------------------------------------------------
    def _serialize_exploits(self, exploits: Dict[str, Dict]) -> List[Dict]:
        attempts = [
            {
                "id": e["id"],
                "vulnerability": e["vulnerability"],
                "technique": e["technique"],
                "status": e["status"],
                "notes": e.get("notes"),
            }
            for e in exploits.values()
        ]

        return attempts[-self.max_exploits:]
