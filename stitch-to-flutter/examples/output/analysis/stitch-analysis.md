# Stitch analysis

Screenshot: 360 × 640 px. Static extraction, not computed styles.

## Source fingerprints
- DESIGN.md: `716b5cfe571c55f4354d79aee52078d41793e928f6eeec69a7a3040bd2368b50`
- code.html: `1399703b1455d7513d28809c3bbbe85a3006ff321396dc46a1339f9d9620ce69`
- screen.png: `d54dd6224df4c5c956bba46d45bff4e4bce14d23a77f5bffacdfe4178c23c2ae`

## Inventory
body: 1, button: 1, div: 1, head: 1, html: 1, img: 1, main: 1, script: 1, style: 1

## Tokens
| ID | Property / name | Value | Status | Source / context |
|---|---|---|---|---|
| 1 | --primary  | #11243A | extracted | code.html:2 :root  |
| 2 | --space  | 12px | extracted | code.html:2 :root  |
| 3 | background  | var(--primary) | unresolved | code.html:3 .card  |
| 4 | padding  | calc(2 * var(--space)) | unresolved | code.html:3 .card  |
| 5 | border-radius  | 12px | extracted | code.html:3 .card  |
| 6 | display  | grid | extracted | code.html:4 .card @media (min-width: 600px) |
| 7 | gap  | 16px | extracted | code.html:4 .card @media (min-width: 600px) |
| 8 | font-family  | Demo | extracted | code.html:5 @font-face   |
| 9 | src  | url("demo.woff2") | extracted | code.html:5 @font-face   |
| 10 | color primary | #11243A | extracted | code.html:6 tailwind.config.theme.colors  |
| 11 | font-family body | Demo, sans-serif | unresolved | code.html:6 tailwind.config.theme.fontFamily  |
| 12 | spacing 3 | 12px | extracted | code.html:6 tailwind.config.theme.spacing  |
| 13 | background-color  | #11243A | inferred | code.html:7 element 5 &lt;body&gt; class bg-primary  |
| 14 | display  | flex | inferred | code.html:7 element 6 &lt;main&gt; class flex  |
| 15 | flex-direction  | column | inferred | code.html:7 element 6 &lt;main&gt; class flex-col  |
| 16 | gap  | 12px | inferred | code.html:7 element 6 &lt;main&gt; class gap-3  |
| 17 | display  | grid | inferred | code.html:7 element 6 &lt;main&gt; class md:grid md |
| 18 | grid-template-columns  | repeat(2, minmax(0, 1fr)) | inferred | code.html:7 element 6 &lt;main&gt; class grid-cols-2  |
| 19 | background-color  | #ffffff | extracted | code.html:7 element 7 inline style  |
| 20 | font-size  | 16px | extracted | code.html:7 element 7 inline style  |
| 21 | opacity  | 0.8 | extracted | code.html:7 element 7 inline style  |
| 22 | utility-class  | card | unresolved | code.html:7 element 7 &lt;div&gt; class card  |
| 23 | border-radius  | 12px | extracted | code.html:7 element 7 &lt;div&gt; class rounded-[12px]  |
| 24 | color  | #11243A | extracted | code.html:7 element 7 &lt;div&gt; class text-[#11243A]  |
| 25 | padding-inline  | 14px | extracted | code.html:7 element 8 &lt;button&gt; class px-[14px]  |
| 26 | font-size  | 16px | extracted | code.html:7 element 8 &lt;button&gt; class text-[16px]  |
| 27 | color primary | #224466 | extracted | DESIGN.md:5 Colors  |
| 28 | color surface | #FFFFFF | extracted | DESIGN.md:6 Colors  |
| 29 | aliascolor aliasColor | #11243A | extracted | DESIGN.md:7 Colors  |
| 30 | gap gap | 12px | extracted | DESIGN.md:9 Spacing  |
| 31 | font-size font-size | 16px | extracted | DESIGN.md:11 Typography  |

## Conflicts
1 entries.
- {"key": "primary", "token_ids": [1, 10, 27], "values": ["#11243AFF", "#224466FF"], "reason": "Same normalized name, differing declarations; verify role, scope and authority"}

## Duplicates
5 entries.
- {"property": "border-radius", "value": "12px", "token_ids": [5, 23]}
- {"property": "display", "value": "grid", "token_ids": [6, 17]}
- {"property": "color", "value": "#11243AFF", "token_ids": [10, 24]}
- {"property": "gap", "value": "12px", "token_ids": [16, 30]}
- {"property": "font-size", "value": "16px", "token_ids": [20, 26, 31]}

## Unresolved
4 entries.
- {"token_id": 3, "reason": "Expression, unsupported utility or dynamic/context-dependent value"}
- {"token_id": 4, "reason": "Expression, unsupported utility or dynamic/context-dependent value"}
- {"token_id": 11, "reason": "Expression, unsupported utility or dynamic/context-dependent value"}
- {"token_id": 22, "reason": "Expression, unsupported utility or dynamic/context-dependent value"}

## Breakpoints
2 entries.
- {"source": "code.html", "line": 4, "value": "@media (min-width: 600px)"}
- {"source": "code.html", "line": 7, "value": "md"}

## Assets
2 entries.
- {"source": "code.html", "line": 7, "tag": "img", "attribute": "src", "value": "icon.svg"}
- {"source": "code.html", "line": 5, "attribute": "css-url", "value": "demo.woff2"}

## Limitations
- Static declarations only; no computed cascade, specificity, inheritance, browser layout or JS execution.
- Named conflicts and duplicates are candidates, not cascade errors.
- Owner approval of the screen/version must be established separately.
