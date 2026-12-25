# JSON contract · schema_version 1.0

UTF-8 JSON objects. Each report has `schema_version: "1.0"` and `kind`; additive fields may appear, consumers should ignore unknown fields. IDs are integers local to one report, not persistent across runs. Paths are input paths, line numbers one-based (approximate for embedded declarations). Hashes SHA-256 lowercase hex. Arrays may be empty. No output is a design approval.

## stitch-analysis
`input` string, `files` object keyed by required filename with `sha256` and `bytes`, `screenshot` {width,height,format}, `tokens` array, `conflicts`, `duplicates`, `unresolved`, `breakpoints`, `assets`, `inventory` tag-count map, `elements` array, `limitations` string array.
Token required fields: id, property, value (authored string), source, line, context, conditions (string array), category, status (`extracted` literal/authored declaration; `inferred` supported utility interpretation; `unresolved` dynamic/unsupported). Optional name, normalized_color (#RRGGBBAA), important (bool). An extracted declaration is not a computed style. Conflicts contain key, token_ids, values, reason; duplicates property, value, token_ids. Unresolved contains token_id/reason or source/line/reason plus optional context/value. Assets contain source,line,attribute,value and optional tag. Breakpoints contain source,line,value. Elements contain id,tag,line,classes,style,attributes, parent_id (integer or null), and text_excerpt (direct text, up to 240 characters; excludes scripts/styles). Parent relationships are approximate, not a browser DOM.

## flutter-theme-audit
`theme_dir`, `stitch_analysis_sha256`, `sources` [{path,sha256}], `entries` [{id,name,qualified_name,category,expression,source,line,status, optional normalized_color/alias_of/numeric_value/fields}], `references` [{source,line,value}], `widgets` [{name,source,line}], `comparisons` [{token_id,property,value,classification,candidate_ids,reason}], `limitations`. Status literal/alias/partial/unresolved. Classification vocabulary is exactly: Exact match; Existing alias; Potential equivalent; Missing token; Conflicting token; Unresolved dynamic value. IDs in candidate_ids refer to entries. Alias resolution is static and heuristic.

## visual-comparison
`reference` and `actual` objects {path,sha256,original_size:[w,h],compared_size:[w,h],crop_ltrb:null or [l,t,r,b],scale:1,aspect_ratio}; original_dimensions_equal and compared_dimensions_equal booleans; alignment string; artifacts array of relative filenames; genuine_visual_inspection always NOT VERIFIED from script; acceptance always NOT ASSESSED from script; limitations array. Comparison canvas has native-size panels with padding/labels; it is not a registered or resized overlay. Agent/owner evaluation is separate.

Complete generated examples are in `examples/output/`. Synthetic tokens are not brand tokens.
