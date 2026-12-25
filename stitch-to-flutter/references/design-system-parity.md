# Design System parity

Read the project theme and design documentation, screen map, accepted overrides, component catalog and relevant skill(s) before mapping. For Literie Royale use the provided profile; inspect `lib/app/theme/app_colors.dart`, `docs/design/README.md`, `docs/design/STITCH_SCREEN_MAP.md` when available. No token in this package is an approved Literie Royale value.

## Authority and reconciliation
Owner-approved decision > accepted system and documented screen overrides > structured DESIGN.md > HTML/CSS/Tailwind > screen.png > clarification. Project-specific documented precedence wins where applicable, unless the owner explicitly overrides it. A discrepancy is evidence, not a license to change a global theme. Record conflicts with scope, source and semantic role. Use exact approved tokens; do not use nearest RGB matches. A matching literal color in an unrelated semantic role is not an acceptable replacement.

Run audit with theme directory and optional repeated `--widget-dir` paths. Static scanner finds common Dart `const`/`final` declarations, `Color(0xAARRGGBB)`, literal ARGB/RGBO constructors, simple aliases, TextStyle fields, numeric spacing and radii, ThemeData/ColorScheme and shared-widget class references. Dynamic getters, computed expressions, import resolution, class scopes, Material defaults, theme inheritance and named colors may need Dart analyzer or manual inspection. Do not treat an incomplete inventory as evidence a token is absent from the entire app.

| Classification | Action |
|---|---|
| Exact match | Verify role, brightness, state and reuse existing token. |
| Existing alias | Trace statically resolved alias; prefer canonical project convention. |
| Potential equivalent | Inspect semantics/units; no automatic substitution. |
| Missing token | Search relevant shared components; propose explicit approved scoped addition only if necessary. |
| Conflicting token | Record discrepancy, apply authority with evidence; ask owner if unclear. |
| Unresolved dynamic value | Inspect runtime/project context, do not guess. |

## Bounded plan
Before editing: name target route, source and approved screen, list exact files allowed to change and purpose, identify shared widgets to reuse, list state coverage, tests and explicit non-goals. Read controllers/repositories for behavior only. Preserve providers, callbacks, keys, focus, semantics, permissions and routes. Do not duplicate components or add packages without approval. If shared theme modification affects other screens, stop for authorization. Track unrelated dirty changes and never reset them. Compare final diff against allowlist; report exceptions, do not revert unrelated work.
