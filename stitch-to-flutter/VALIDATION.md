# Validation report — stitch-to-flutter v1.0.0

## Executed validation
- Runtime: Python 3.13.5, Linux x86_64, Pillow 12.3.0, tinycss2 1.5.1.
- `python scripts/validate_skill.py`: PASS — metadata, all 14 workflow gates, required files, links, JSON examples, dependency discovery, four CLI help commands and three full smoke commands.
- `python -m unittest discover -s tests -v`: **26 passed, 0 failed** (13.822 s in final source-tree run).
- Synthetic examples: analyzer 31 declarations, 4 unresolved records, 1 named conflict candidates; audit 8 theme declarations, 31 comparisons. Comparison original sizes [360, 640] and [390, 700]; no cropping or scaling.
- Audit classifications: Conflicting token: 1, Exact match: 6, Existing alias: 1, Missing token: 5, Potential equivalent: 5, Unresolved dynamic value: 13.

## Coverage
ZIP and directory parity, invalid ZIP, traversal and unsafe path rejection, duplicate entries, symlinks, case-insensitive parent collisions, multiple revisions, missing files, CSS variables, inline declarations, arbitrary and responsive utilities, literal/dynamic Tailwind config, component hierarchy, conflicting DESIGN.md/HTML tokens, unresolved CSS, Flutter color matching/aliases/constructor formats, missing tokens, paths with spaces, mismatched screenshots, explicit crop/difference, invalid PNG, bad schema, CLI usage, structural validation.

## Scope and limitations
No Windows filesystem, real Literie Royale project, approved screen exports, native Android device or complementary skill implementation was accessible in the execution environment. The profile uses the provided paths; no private project values were invented. No app source edited and no APK installed. Windows/Git Bash compatibility is designed but not executed. No real Flutter rendering, actual device capture, model-registry installation, or genuine application visual acceptance was tested. Example screenshots are synthetic, not a Stitch export or Flutter capture. Static extraction is deliberately incomplete and cannot establish browser cascade or dynamic Dart values. No browser-computed extraction is included. No general agent skill-creator was available; the package uses name/description metadata, progressive disclosure and executable validation.
