import json
import sys

p = ".debug/atlas/workflows/auto_so_pr_from_needs_fusion/primary-path/test-data-request.json"
d = json.load(open(p, encoding="utf-8"))
print("TOP KEYS:", list(d.keys()))
for k in d:
    v = d[k]
    if isinstance(v, (str, int, float, bool)) or v is None:
        print(" ", k, "=", str(v)[:200])
    elif isinstance(v, list):
        print(" ", k, "list len", len(v))
    else:
        print(" ", k, "dict keys", list(v.keys())[:20])

tpl = d.get("replayDataPayloadTemplate") or {}
print("TEMPLATE KEYS:", list(tpl.keys()))
for k in tpl:
    v = tpl[k]
    if isinstance(v, dict):
        print("  tpl", k, "keys", list(v.keys()))
        for kk, vv in v.items():
            if isinstance(vv, dict):
                print("    ", kk, "keys", list(vv.keys()), "mode", (vv.get("capture") or {}).get("mode") if isinstance(vv.get("capture"), dict) else None, "hasResponse", vv.get("response") is not None)
print("RAW PRESERVE:", list((d.get("rawArtifactsToPreserve") or {}).keys()))
print("CONSISTENCY GROUPS:", len(d.get("consistencyGroups") or []))
for g in (d.get("consistencyGroups") or [])[:10]:
    print("  group", {kk: (vv if not isinstance(vv, (list, dict)) else (list(vv.keys()) if isinstance(vv, dict) else len(vv))) for kk, vv in g.items()})
print("OTHER KEYS detail:")
for k in d:
    if k not in ("replayDataPayloadTemplate", "rawArtifactsToPreserve", "consistencyGroups", "decisionContext"):
        print("  ", k, "->", type(d[k]).__name__, len(json.dumps(d[k])) if not isinstance(d[k], str) else len(d[k]))
