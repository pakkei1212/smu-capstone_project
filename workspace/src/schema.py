from pydantic import BaseModel
from typing import TypedDict, List, Optional, Literal

Category = Literal[
    "PRE: Reconnaissance",
    "PRE: Enumeration",
    "OWASP:A01",
    "OWASP:A02",
    "OWASP:A03",
    "OWASP:A04",
    "OWASP:A05",
    "OWASP:A06",
    "OWASP:A07",
    "OWASP:A08",
    "OWASP:A09",
    "OWASP:A10",
    "POST: Verification",
    "POST: Reporting"
]

TaskStatus = Literal["pending", "in_progress", "completed", "failed"]

class TaskNode(TypedDict):
    # Identity
    id: str                          # e.g. "T3"
    
    # Semantics
    category: Category              # e.g. "A05: Security Misconfiguration"
    description: str                 # fine-grained actionable task
    assigned_agent: str              # ReconAgent | VulnAgent | ExploitAgent
    
    # Scope
    target_asset: Optional[str]      # asset ID or URI (e.g. "H1", "/login")
    
    # Control
    status: TaskStatus
    depends_on: List[str]            # task IDs
    
    # Provenance (optional but recommended)
    produced_assets: List[str]       # asset IDs discovered by this task
    notes: Optional[str]             # short summary (NOT raw output)

class AssetNode(TypedDict):
    id: str                          # e.g. "H1", "S1", "E1"
    type: Literal["host", "service", "endpoint"]
    value: str                       # domain, IP, protocol, path
    discovered_by: Optional[str]     # task ID
    metadata: dict                   # small structured metadata only

class HostAsset(AssetNode):
    type: Literal["host"]
    services: List[str]              # service IDs

class ServiceAsset(AssetNode):
    type: Literal["service"]
    host: str                        # host ID
    port: int
    protocol: str                    # tcp / udp
    endpoints: List[str]             # endpoint IDs

class EndpointAsset(AssetNode):
    type: Literal["endpoint"]
    service: str                     # service ID
    path: str                        # "/login"
    methods: List[str]               # GET, POST
    auth_required: Optional[bool]

class PentestState(TypedDict):
    # Control plane
    tasks: dict[str, TaskNode]
    
    # Knowledge plane
    assets: dict[str, AssetNode]
    
    # Execution metadata
    current_task: Optional[str]      # task ID
    history: List[str]               # human-readable trace

