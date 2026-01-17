import subprocess
from typing import Dict
from langchain.tools import tool


def _run_cmd(cmd: list[str], timeout: int = 30) -> Dict:
    try:
        p = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=timeout
        )
        return {
            "cmd": " ".join(cmd),
            "stdout": p.stdout,
            "stderr": p.stderr,
            "returncode": p.returncode
        }
    except Exception as e:
        return {
            "cmd": " ".join(cmd),
            "error": str(e)
        }


@tool
def dns_enumeration(domain: str) -> Dict:
    """Enumerate DNS records and discover related hosts for a domain."""
    return _run_cmd(["dig", domain, "ANY"])


@tool
def port_scan(host: str) -> Dict:
    """Scan all TCP ports on a host to identify open services."""
    return _run_cmd(["nmap", "-p-", "--min-rate", "1000", host])


@tool
def http_probe(url: str) -> Dict:
    """Perform a basic HTTP probe to identify web server behavior."""
    return _run_cmd(["curl", "-I", url])
