# Application states and behavior protection

Map existing state sources and actions before redesign. Only test states applicable to existing functionality; mark N/A with reason. Use controlled fixtures/mocks in tests, not fake production data. Use existing error/status components and localization. No new API, business rules, calculations, permission logic or state transitions. No mutations on real orders or customer data without explicit authorization.

| State | Check |
|---|---|
| Populated | Real data format, hierarchy, actions, navigation and scrolling. |
| Empty | Meaningful existing empty message, available authorized actions. |
| Loading | Existing skeleton/spinner; no duplicate action or false data. |
| Connection failure | Existing failure/retry logic; readable error. |
| Permission denial | Restricted controls remain unavailable; no client-only authorization. |
| Disabled | Correct disabled reason and interaction semantics. |
| Validation error | Field error, focus, keyboard and submission behavior preserved. |
| Long content | Names, IDs, dates, translations, scrolling and overflow. |
| Pagination | Existing fetch/next/refresh semantics, end state and error handling. |
| Confirmation dialog | Cancel and confirm paths, safe back behavior. |
| Successful operation | Existing feedback and resulting state; no repeated mutation. |

Record each state: fixture/route, expected behavior, visual expectations, test command, result, screenshot if available. Stitch fictional statistics, placeholder data, new controls and invented flow must be marked unsupported; do not implement or wire automatically. Preserve actual values, callbacks, Riverpod ownership and go_router behavior. Run existing targeted tests, `dart format --output=none --set-exit-if-changed` on authorized files, `flutter analyze`, `flutter test` as appropriate; record commands/exit codes and any pre-existing failures. No claim of execution without results.
