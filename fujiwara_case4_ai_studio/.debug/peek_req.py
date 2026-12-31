import json

d = json.load(open(".debug/atlas/workflows/auto_so_pr_from_needs_fusion/primary-path/test-data-request.json", encoding="utf-8"))
print("INSTRUCTIONS:")
for x in d["instructions"]:
    print(" -", x[:220])
tdt = d["testDataTemplate"]
print("testDataTemplate keys", list(tdt.keys()), "status", tdt.get("status"), "capturePolicy", tdt.get("capturePolicy"))
for k, v in tdt["nodes"].items():
    print("NODE", k, "keys", list(v.keys()), "capture", v.get("capture"), "input", str(v.get("input"))[:120], "respLen", len(json.dumps(v.get("response"), ensure_ascii=False)) if v.get("response") is not None else None)
print("replay template node entry sample:")
for k, v in d["replayDataPayloadTemplate"]["nodes"].items():
    print(" ", k, json.dumps(v, ensure_ascii=False)[:260])
