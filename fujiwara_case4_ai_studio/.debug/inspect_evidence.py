import glob
import json

p = glob.glob(".debug/atlas/workflows/auto_so_pr_from_needs_fusion/primary-path/test-data/*/recording-evidence.json")[0]
d = json.load(open(p, encoding="utf-8"))
nr = d["artifacts"]["nodeResponses"]
print("nodeResponses type", type(nr).__name__)
if isinstance(nr, dict):
    keys = list(nr.keys())
else:
    keys = [x.get("nodeCode") for x in nr]
print("keys", keys)
for key in keys:
    o = nr[key] if isinstance(nr, dict) else key
    entry = nr[key] if isinstance(nr, dict) else o
    print("==", key, "entry keys", list(entry.keys()) if isinstance(entry, dict) else type(entry).__name__)
    resp = entry.get("response") if isinstance(entry, dict) else entry
    if isinstance(resp, str):
        print("   response is string len", len(resp), resp[:80].replace("\n", " "))
        try:
            resp = json.loads(resp)
        except Exception:
            continue
    if isinstance(resp, dict):
        print("   resp keys", list(resp.keys())[:40])
        if isinstance(resp.get("items"), list):
            its = resp["items"]
            print("   items n", len(its), "item0 keys", list(its[0].keys())[:50] if its else None)
    size = len(json.dumps(resp, ensure_ascii=False))
    print("   resp size", size)
