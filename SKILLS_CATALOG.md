# Skills Catalog

Verification date: 2026-12-25. `Verified` means the public GitHub repository was reachable and the requested skill path was found during catalog preparation. License values are reported only when exposed by the repository metadata; otherwise they are `Not verified`.

## Original skills

| Name | Purpose | Original repository | Author | License | Scope | Command | Invocation | Status |
|---|---|---|---|---|---|---|---|---|
| Stitch to Flutter | Approved Stitch export to Flutter workflow with parity and safety gates | [NadjimSk/ai-agent-skills](https://github.com/NadjimSk/ai-agent-skills) | NadjimSk | Not verified | Project | `npx skills add NadjimSk/ai-agent-skills --skill stitch-to-flutter` | Ask the agent to implement an explicitly approved Stitch screen in an existing Flutter app | Verified; preserved unchanged |
| Project Reporting | Report-first project analysis and documentation | [NadjimSk/ai-agent-skills](https://github.com/NadjimSk/ai-agent-skills) | NadjimSk | Not verified | Project | `npx skills add NadjimSk/ai-agent-skills --skill project-reporting` | Ask the agent to create or maintain a structured project report | Verified |

## Third-party skills

All entries below are references only; this repository does not copy their contents. Licenses are repository-level metadata and should be rechecked before use.

### General — global installation

| Name | Purpose | Original repository / author | License | Command | Scope | Invocation example | Status |
|---|---|---|---|---|---|---|---|
| Windows PowerShell | Windows PowerShell agent guidance | [LukeTsengTW/windows-powershell-agent-skill](https://github.com/LukeTsengTW/windows-powershell-agent-skill) / LukeTsengTW | MIT | `npx skills add LukeTsengTW/windows-powershell-agent-skill` | Global | Ask for PowerShell 5.1-compatible commands | Verified |
| Writing Plans; Executing Plans; Systematic Debugging; Verification Before Completion; Test-Driven Development; Requesting Code Review; Receiving Code Review | Planning, execution, debugging, verification, testing, and review workflows | [obra/superpowers](https://github.com/obra/superpowers) / obra | MIT | `npx skills add obra/superpowers --skill <name>` | Global | Invoke by asking for a writing plan, systematic debugging, or review workflow | Verified; exact names confirmed |

### Backend — project installation

| Name | Purpose | Original repository / author | License | Command | Scope | Invocation example | Status |
|---|---|---|---|---|---|---|---|
| Async Python Patterns | Async Python design and implementation patterns | [wshobson/agents](https://github.com/wshobson/agents) / wshobson | MIT | `npx skills add wshobson/agents --skill async-python-patterns` | Project | Ask to design or review async Python code | Verified |
| FastAPI Patterns | FastAPI architecture and implementation patterns | [affaan-m/ecc](https://github.com/affaan-m/ecc) / affaan-m | MIT | `npx skills add affaan-m/ecc --skill fastapi-patterns` | Project | Ask to structure or review a FastAPI endpoint | Verified |
| PostgreSQL Best Practices | PostgreSQL and Supabase database practices | [supabase/agent-skills](https://github.com/supabase/agent-skills) / Supabase | MIT | `npx skills add supabase/agent-skills --skill supabase-postgres-best-practices` | Project | Ask to review a schema or query | Verified |

### Flutter — project installation

| Name | Original repository / author | License | Command | Status |
|---|---|---|---|---|
| Stitch to Flutter | [NadjimSk/ai-agent-skills](https://github.com/NadjimSk/ai-agent-skills) / NadjimSk | Not verified | `npx skills add NadjimSk/ai-agent-skills --skill stitch-to-flutter` | Verified; original |
| Official Flutter Skills | [flutter/agent-plugins](https://github.com/flutter/agent-plugins) / Flutter | BSD-3-Clause | `npx skills add flutter/agent-plugins` | Repository verified; exact default selection not verified |
| Official Dart Skills | [dart-lang/skills](https://github.com/dart-lang/skills) / Dart | BSD-3-Clause | `npx skills add dart-lang/skills` | Repository verified; exact default selection not verified |
| Flutter Expert | [jeffallan/claude-skills](https://github.com/jeffallan/claude-skills) / jeffallan | MIT | `npx skills add jeffallan/claude-skills --skill flutter-expert` | Verified |
| Flutter Custom Design System | [TheSimpleApp/flutter-app-skills](https://github.com/TheSimpleApp/flutter-app-skills) / TheSimpleApp | MIT | `npx skills add TheSimpleApp/flutter-app-skills --skill flutter-custom-design-system` | Verified |
| Flutter Test Android Visually | Run Flutter on a physical device/emulator, navigate, capture real ADB screenshots, read Flutter/logcat logs, and report evidence-based visual/runtime results; optional Figma comparison | [lukas-hinterleitner/visual-app-skills](https://github.com/lukas-hinterleitner/visual-app-skills) / Lukas Hinterleitner | Apache-2.0 | `npx skills add lukas-hinterleitner/visual-app-skills --skill flutter-test-android-visually` | Project | Ask to run the Flutter app on Android and verify a UI change with a captured screenshot and logs | Verified; Android/Flutter only; bundled helpers are Bash `.sh` scripts |
| Android ADB | Discover and select devices, install/launch apps, interact by tap/swipe/text/key events, capture screenshots, record screens, and inspect logcat | [jaxkodex/skills](https://github.com/jaxkodex/skills) / jaxkodex | Not verified | `npx skills add jaxkodex/skills --skill adb` | Project | Ask to inspect an Android device, capture a screenshot, or investigate logcat | Verified; repository license not exposed as SPDX metadata; examples are Bash/Linux-oriented |

### Astro — project installation

| Name | Original repository / author | License | Command | Status |
|---|---|---|---|---|
| Astro Framework | [astrolicious/agent-skills](https://github.com/astrolicious/agent-skills) / astrolicious | Not verified | `npx skills add astrolicious/agent-skills --skill astro` | Verified |
| Astro Best Practices | [incluud/astro-agent-skills](https://github.com/incluud/astro-agent-skills) / incluud | MIT | `npx skills add incluud/astro-agent-skills --skill astro-best-practices` | Verified |
| Astro SEO; Astro Content Collections | [Lexington-Themes/astro-skills](https://github.com/Lexington-Themes/astro-skills) / Lexington-Themes | Not verified | `npx skills add Lexington-Themes/astro-skills --skill <name>` | Verified; exact names confirmed |

## Agent targets and security

The official CLI documents `github-copilot`, `codex`, `kimi-code-cli`, and other agent identifiers; this catalog defaults to `github-copilot` and accepts `-Agent codex` or another explicit identifier. Qwen4 and DeepSeek are not asserted as CLI identifiers here; use the CLI's current supported-agent list before targeting them. The CLI installs to the current project by default and uses `-g` for global scope. Never pass secrets on the command line, inspect the plan, and stop on source or skill-name failures.

## Flutter Android testing workflow and compatibility

Recommended order: Writing Plans → Stitch to Flutter → Flutter Expert → Flutter Test Android Visually → Android ADB → Systematic Debugging → Verification Before Completion.

Testing cycle: Implement → Run → Capture Screenshot → Inspect → Compare with approved Stitch design → Fix → Retest. `flutter-test-android-visually` explicitly supports Android devices/emulators, Flutter execution, ADB screenshots, UI navigation, Flutter/logcat logs, and concrete verdicts. It is Android-only and includes Bash helper scripts, so Windows users should translate them to PowerShell or invoke equivalent installed tools. `adb` supports device discovery, APK installation, app launching, taps, swipes, text/key input, screenshots, screen recording, and logcat; its instructions use Bash utilities such as `grep`, `which`, `ls`, `sleep`, `xargs`, and Unix paths. Both require Flutter/Android SDK tooling and `adb` in a resolvable SDK `platform-tools` location; USB debugging or an emulator is required for live testing, and multiple devices require an explicit serial.

Screenshot capture is not visual verification by itself. The PNG must be successfully made available to a vision-capable model and actually inspected. If the model cannot inspect the image, report capture/log evidence only and mark visual verification as not verified. These skills must not be used to modify a device or application without explicit authorization.

Deferred candidate: [ai-dashboad/flutter-skill](https://github.com/ai-dashboad/flutter-skill) — not approved for installation, MCP configuration, or Flutter dependency integration.

## Verification notes

The official CLI documentation is the Vercel Labs `skills` repository and its command reference. Repositories were checked through public GitHub metadata and repository trees. No skill was installed during this task. The two repository entries whose license is `Not verified` require an upstream license review before redistribution or organizational use.
