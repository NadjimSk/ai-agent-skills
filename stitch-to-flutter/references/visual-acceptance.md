# Native Android and visual acceptance

Read installed `android-control` and `flutter-test-android-visually` instructions and follow their documented workflows; do not replace them. If unavailable, report it and request only necessary capability/authorization. Check `adb devices -l` and select exact serial; offline/unauthorized/multiple ambiguous devices block capture. Confirm device display awake/unlocked with owner cooperation, app identity/version/build, route/state, locale, orientation, text scale, logical size/DPR, safe fixture, and capture authorization. Never bypass a lock, install APK or perform business mutations without authorization. Use stable element IDs/semantics and exact context; avoid ambiguous coordinate taps.

Binary-safe capture fallback only if existing skills permit it: Git Bash/Linux `adb -s SERIAL exec-out screencap -p > actual.png`. Windows PowerShell 5.1 redirection is not binary safe; use Python in a local authorized shell instead:

```python
import subprocess
from pathlib import Path
with Path('actual.png').open('wb') as f:
    subprocess.run(['adb', '-s', 'SERIAL', 'exec-out', 'screencap', '-p'], stdout=f, check=True)
```

Use a fresh file name, validate PNG via comparison script; on capture failure discard partial file, record failure and do not use it. Keep originals and fingerprints; protect customer information; no screenshot upload without authorization. Record device serial (redact if needed), app version/build and capture context in checkpoint.

## Comparison
Run comparison at native pixel size, side by side, with labels and dimensions. Different sizes are legitimate; no implicit resize. If removing status/nav bars or selecting ROI, use explicit LTRB crop per image, document why and retain originals. For equal compared dimensions `--difference` adds 50/50 overlay and RGB absolute difference (not registration or acceptance). Alpha is composited onto white for those images. No automated perceptual verdict. Different live content, fonts, DPR, platform rendering or bars may cause expected differences.

## Vision capability gate
Check tools actually available: local image open/read tool that returns image pixels to a vision-capable model, or attachment-only model with images attached. A path alone or tool returning metadata is not enough. Inspect reference and actual independently, then side-by-side; record capability and filenames/hashes. If unavailable, request attachment where appropriate, deliver artifacts and mark genuine visual inspection NOT VERIFIED. OCR, dimensions, pixel statistics and UI hierarchy are supplemental, not complete visual inspection.

Inspect hierarchy, alignment, spacing, dimensions, typography, semantic color, iconography, borders, radii, shadows, scroll and state controls. Report concrete discrepancy (region, reference vs actual, evidence, impact), distinguish expected platform/data differences, prioritize behavior/accessibility and major layout before cosmetics. Correct only within allowlist, rerun tests, recapture same state, compare again. Archive per iteration. Stop on unresolved design authority, missing authorization, unavailable vision, or scope change; don't loop endlessly. Record remaining differences and owner decision. Final statuses: tests PASS/FAIL/NOT RUN; native capture VERIFIED/NOT VERIFIED; genuine visual inspection VERIFIED/NOT VERIFIED; agent parity assessment PASS/FAIL/PARTIAL/NOT ASSESSED with evidence; owner acceptance PENDING/ACCEPTED/REJECTED (explicit only).
