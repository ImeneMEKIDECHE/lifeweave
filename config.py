import os
from pathlib import Path

_CREDS = None

def get_creds():
    global _CREDS
    if _CREDS is not None:
        return _CREDS

    creds = {}
    # Locate the Aura credentials file downloaded from console.neo4j.io
    # (matches any file named Neo4j-<instance-id>-Created-<date>.txt in ~/Downloads)
    downloads = Path.home() / "Downloads"
    aura_files = sorted(downloads.glob("Neo4j-*-Created-*.txt"), reverse=True)
    if aura_files:
        with open(aura_files[0]) as f:
            for line in f:
                line = line.strip()
                if "=" in line and not line.startswith("#"):
                    k, v = line.split("=", 1)
                    creds[k] = v

    creds["ANTHROPIC_API_KEY"] = os.environ.get("ANTHROPIC_API_KEY", "")
    _CREDS = creds
    return _CREDS

def neo4j_config():
    c = get_creds()
    return {
        "uri": c.get("NEO4J_URI", ""),
        "username": c.get("NEO4J_USERNAME", ""),
        "password": c.get("NEO4J_PASSWORD", ""),
        "database": c.get("NEO4J_DATABASE", "neo4j"),
    }

def anthropic_key():
    return get_creds().get("ANTHROPIC_API_KEY", "")
