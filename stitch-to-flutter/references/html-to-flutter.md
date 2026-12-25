# HTML-to-Flutter mapping

Translate intent, not DOM or JavaScript. First identify existing widgets and styling contracts. Use Flutter layout constraints instead of copying fixed browser dimensions. Examples are generic, not production code or business logic.

| Stitch intent | Flutter mapping |
|---|---|
| display:flex row/column | Row / Column / Flex; map align-items to CrossAxisAlignment and justify-content to MainAxisAlignment. |
| flex-grow, shrink | Expanded / Flexible in a bounded main axis; do not assume web flex algorithm. |
| flex-wrap | Wrap with spacing/runSpacing, or responsive layout. |
| CSS grid | GridView with fixed or max cross-axis extent; SliverGrid in unified scrolling; use explicit spans only as needed. |
| padding/margin/gap | EdgeInsetsDirectional, Padding, SizedBox, shared spacing tokens; distinguish internal vs external spacing. |
| max-width | ConstrainedBox inside Align/Center; use LayoutBuilder for breakpoints. |
| surface, card, radius, shadow | Existing Card/shared component or DecoratedBox using existing theme; Material elevation is not identical to CSS shadow. |
| text hierarchy | Theme.of(context).textTheme or project TextStyles; CSS line-height px / font-size px becomes Flutter height ratio if both approved. |
| buttons and forms | Project button/input component, existing controller, focus, validation and callbacks; retain disabled/loading states. |
| status badge | Shared semantic status widget; never infer business status from a color. |
| navigation | Existing go_router route/shell/drawer/tab; preserve deep links and back behavior. |
| sticky/fixed | Existing Scaffold, SliverAppBar, bottomNavigationBar or justified Stack; avoid overlaps. |
| scroll | ListView/CustomScrollView for long content; SingleChildScrollView only for small bounded sections. |
| icon/font/image | Match approved icon and asset; verify license and existing font registration; do not fetch remote prototype assets automatically. |

Example: a row with long label and trailing action:

```dart
Row(
  children: [
    Expanded(child: Text(label, style: Theme.of(context).textTheme.bodyMedium)),
    const SizedBox(width: 12), // illustrative; replace with approved spacing token
    existingAction,
  ],
)
```

Example: adaptive columns based on available width (threshold illustrative, not approved):

```dart
LayoutBuilder(builder: (context, constraints) {
  return constraints.maxWidth >= 600
      ? Row(children: [Expanded(child: first), Expanded(child: second)])
      : Column(children: [first, second]);
})
```

Do not mechanically map CSS px to logical px or web font names to arbitrary substitutes. Preserve text wrapping and reading order. Match border widths, radius, color and shadow individually, with approved overrides. Don't import HTML into a WebView or embed prototype JavaScript as a workaround. Map each illustrative action to an existing real action or flag it as unsupported; keep real values and API behavior.
