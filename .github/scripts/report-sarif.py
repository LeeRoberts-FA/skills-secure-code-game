"""Read local CodeQL results without exposing code snippets or credentials."""
import json
import os
from pathlib import Path

files = sorted(Path(os.environ["SARIF_DIRECTORY"]).rglob("*.sarif"))
if not files:
    raise SystemExit("No SARIF files found; cannot verify scan findings")
for path in files:
    for run in json.loads(path.read_text())["runs"]:
        results = run.get("results", [])
        print(f"FINDINGS total={len(results)} file={path.name}")
        for result in results:
            for location in result.get("locations", [])[:1]:
                loc = location.get("physicalLocation", {})
                uri = loc.get("artifactLocation", {}).get("uri", "unknown")
                line = loc.get("region", {}).get("startLine", 0)
                print(f"FINDING {result.get('ruleId', 'unknown')} {uri}:{line}")
