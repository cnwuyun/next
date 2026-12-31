import json
import sys
from pathlib import Path

p = Path(sys.argv[1] if len(sys.argv) > 1 else ".debug/gen_primary6.err")
raw = p.read_text(encoding="utf-8", errors="replace")
i = raw.find("{")
s = raw[i:]
try:
    d = json.loads(s, strict=False)
except Exception as e:  # noqa: BLE001
    print("PARSE-ERR", e)
    print(s[:2000])
    sys.exit(0)
print("ok", d.get("ok"))
print("error", str(d.get("error"))[:600])
ar = d.get("actionRequired") or {}
print("reason", ar.get("reasonCode"))
print("artifact", ar.get("affectedArtifact"))
print("previewBytes", ar.get("observedPreviewBytes"), "limit", ar.get("runtimeContextLimitCharacters"))
print("what", str(ar.get("whatHappened"))[:500])
print("next", str(ar.get("nextStep"))[:500])
for k, v in ar.items():
    if k not in ("whatHappened", "nextStep", "correctiveActions", "suggestedUserPrompt"):
        print("  ", k, str(v)[:300])
