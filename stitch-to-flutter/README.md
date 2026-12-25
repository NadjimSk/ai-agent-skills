# stitch-to-flutter · v1.0.0

A portable instruction skill and offline evidence toolchain for existing Flutter apps. No model-specific APIs, network access, browser rendering or automatic project edits. Python 3.10+; Pillow (PNG validation/comparison and named colors) and tinycss2 (safe CSS syntax parser). Use a local virtual environment.

## Install
Unzip so `stitch-to-flutter/SKILL.md` is directly inside a directory your agent can read. For a registry, follow that agent's documented skill directory/import procedure; compatibility of individual registries is not asserted. Alternatively give the agent the absolute path to `SKILL.md` and tell it to follow it and referenced files. No registry is required. Do not overwrite complementary skills.

From the extracted skill root (Windows PowerShell, no activation needed):

```powershell
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts/validate_skill.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Linux / Git Bash (use `.venv/Scripts/python.exe` in Git Bash on Windows):

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/validate_skill.py
.venv/bin/python -m unittest discover -s tests -v
```

Use the venv interpreter in the following commands (or activate the environment). Package installation may need network access; runtime scripts do not. No global installation. The skill itself can be read even without Python.

## Commands (from skill root)

```text
python scripts/analyze_stitch.py --input "examples/fixture export" --output-dir "work/analysis"
python scripts/audit_flutter_theme.py --theme-dir "examples/fixture theme" --stitch-analysis "work/analysis/stitch-analysis.json" --output-dir "work/analysis"
python scripts/compare_screens.py --reference "examples/fixture export/screen.png" --actual "examples/actual.png" --output-dir "work/comparison"
python scripts/validate_skill.py
```

`--input` accepts a ZIP or the exact extracted screen directory. `--widget-dir` can be repeated for shared Dart widgets. `--reference-crop L,T,R,B` and `--actual-crop L,T,R,B` explicitly select native-pixel regions (right/bottom exclusive). `--difference` adds overlay and RGB absolute difference only for equal-sized compared images. No resizing or hidden cropping. Choose a fresh output directory outside application source; reruns overwrite the named artifacts, so archive evidence per iteration. All tools return 0 on successful operation (not acceptance), 1 on processing failure, 2 on CLI misuse; validator also returns 3 for missing dependencies. Scripts never install packages or change app source when used as directed.

## Owner prompt example
“Use stitch-to-flutter at [path]. Project [path], approved screen [ID and exact version], export [path]. Read project rules and current screen. First produce the bounded plan and token audit. Do not alter business logic. Android installation/capture [authorization]. Stop for unresolved authority conflicts.”

## Package map
- `SKILL.md`: short workflow and guardrails.
- `references/`: detailed procedures, schema, Flutter mapping and acceptance.
- `examples/`: configurable Literie Royale profile, checkpoint, synthetic fixture and generated outputs (not project data or an actual Flutter render).
- `scripts/`: four entry points plus shared helpers.
- `tests/`: reproducible offline tests; `VALIDATION.md` and `INVENTORY.txt` document delivered verification.

## Limits
Static CSS extraction reports declarations and supported utility interpretations, not computed styles or screenshot-derived values. Unknown utilities, dynamic expressions, complex Tailwind config and free-form DESIGN.md need manual inspection. Dart scan is heuristic, not a Dart compiler. No automatic visual approval, native device control, asset downloads or browser JS execution. Physical Android and actual project validation require access and authorization. See [schema](references/schema.md) and [export analysis](references/stitch-export-analysis.md).
