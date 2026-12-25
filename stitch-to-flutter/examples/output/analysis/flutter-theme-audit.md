# Flutter theme audit

Read-only. No application files changed.

## Inventory
| ID | Symbol | Category | Value / expression | Status | Source |
|---|---|---|---|---|---|
| 1 | DemoColors.primary | color | #11243AFF | literal | examples/fixture theme/app_colors.dart:3 |
| 2 | DemoColors.aliasColor | color | #11243AFF | alias | examples/fixture theme/app_colors.dart:4 |
| 3 | DemoColors.surface | color | #FFFFFFFF | literal | examples/fixture theme/app_colors.dart:5 |
| 4 | DemoColors.dynamicColor | color | Theme.of(context).colorScheme.primary | unresolved | examples/fixture theme/app_colors.dart:6 |
| 5 | DemoTokens.gap | spacing | 12 | literal | examples/fixture theme/app_colors.dart:9 |
| 6 | DemoTokens.radius | radius | 12 | literal | examples/fixture theme/app_colors.dart:10 |
| 7 | DemoTokens.body | typography | TextStyle(fontSize: 16, fontWeight: FontWeight.w500) | partial | examples/fixture theme/app_colors.dart:11 |
| 8 | DemoTokens.light | theme | ThemeData(colorScheme: ColorScheme.light()) | unresolved | examples/fixture theme/app_colors.dart:12 |

## Reconciliation
| Stitch ID | Value | Classification | Dart IDs | Reason |
|---|---|---|---|---|
| 1 | #11243A | Exact match | [1, 2] | Identical RGBA value; semantic role still requires verification. |
| 2 | 12px | Unresolved dynamic value | [] | Static comparison cannot establish this value. |
| 3 | var(--primary) | Unresolved dynamic value | [] | Static comparison cannot establish this value. |
| 4 | calc(2 * var(--space)) | Unresolved dynamic value | [] | Static comparison cannot establish this value. |
| 5 | 12px | Potential equivalent | [5, 6] | Numeric CSS px versus Dart logical pixels is not proven equivalent; verify role and scale. |
| 6 | grid | Unresolved dynamic value | [] | Static comparison cannot establish this value. |
| 7 | 16px | Missing token | [] | Numeric CSS px versus Dart logical pixels is not proven equivalent; verify role and scale. |
| 8 | Demo | Unresolved dynamic value | [] | Static comparison cannot establish this value. |
| 9 | url("demo.woff2") | Unresolved dynamic value | [] | Static comparison cannot establish this value. |
| 10 | #11243A | Exact match | [1, 2] | Identical RGBA value; semantic role still requires verification. |
| 11 | Demo, sans-serif | Unresolved dynamic value | [7] | Static comparison cannot establish this value. |
| 12 | 12px | Potential equivalent | [5, 6] | Numeric CSS px versus Dart logical pixels is not proven equivalent; verify role and scale. |
| 13 | #11243A | Exact match | [1, 2] | Identical RGBA value; semantic role still requires verification. |
| 14 | flex | Unresolved dynamic value | [] | Static comparison cannot establish this value. |
| 15 | column | Unresolved dynamic value | [] | Static comparison cannot establish this value. |
| 16 | 12px | Potential equivalent | [5, 6] | Numeric CSS px versus Dart logical pixels is not proven equivalent; verify role and scale. |
| 17 | grid | Unresolved dynamic value | [] | Static comparison cannot establish this value. |
| 18 | repeat(2, minmax(0, 1fr)) | Unresolved dynamic value | [] | Static comparison cannot establish this value. |
| 19 | #ffffff | Exact match | [3] | Identical RGBA value; semantic role still requires verification. |
| 20 | 16px | Missing token | [] | Numeric CSS px versus Dart logical pixels is not proven equivalent; verify role and scale. |
| 21 | 0.8 | Unresolved dynamic value | [] | Static comparison cannot establish this value. |
| 22 | card | Unresolved dynamic value | [] | Static comparison cannot establish this value. |
| 23 | 12px | Potential equivalent | [5, 6] | Numeric CSS px versus Dart logical pixels is not proven equivalent; verify role and scale. |
| 24 | #11243A | Exact match | [1, 2] | Identical RGBA value; semantic role still requires verification. |
| 25 | 14px | Missing token | [] | Numeric CSS px versus Dart logical pixels is not proven equivalent; verify role and scale. |
| 26 | 16px | Missing token | [] | Numeric CSS px versus Dart logical pixels is not proven equivalent; verify role and scale. |
| 27 | #224466 | Conflicting token | [1] | Same normalized name has a different literal color; owner authority review required. |
| 28 | #FFFFFF | Exact match | [3] | Identical RGBA value; semantic role still requires verification. |
| 29 | #11243A | Existing alias | [1, 2] | Identical RGBA value; semantic role still requires verification. |
| 30 | 12px | Potential equivalent | [5, 6] | Numeric CSS px versus Dart logical pixels is not proven equivalent; verify role and scale. |
| 31 | 16px | Missing token | [] | Numeric CSS px versus Dart logical pixels is not proven equivalent; verify role and scale. |

## Theme references
- {'source': 'examples/fixture theme/app_colors.dart', 'line': 6, 'value': 'Theme.of'}
- {'source': 'examples/fixture theme/app_colors.dart', 'line': 11, 'value': 'TextStyle'}
- {'source': 'examples/fixture theme/app_colors.dart', 'line': 11, 'value': 'TextStyle'}
- {'source': 'examples/fixture theme/app_colors.dart', 'line': 12, 'value': 'ThemeData'}
- {'source': 'examples/fixture theme/app_colors.dart', 'line': 12, 'value': 'ThemeData'}
- {'source': 'examples/fixture theme/app_colors.dart', 'line': 12, 'value': 'ColorScheme'}

## Shared widget candidates

## Limitations
- Heuristic Dart scan, not analyzer AST or runtime ThemeData. Imports, shadowing, nested comments, getters, computed expressions, inheritance and conditional themes may be unresolved.
- Exact colors do not establish semantic equivalence; inspect roles. No nearest-color substitutions.
