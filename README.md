# Personal AI Agent Skills Catalog

This repository catalogs reusable AI Agent Skills for Windows, PowerShell 5.1/7, VS Code, GitHub Copilot Chat, Codex, Qwen4, DeepSeek, and Kimi. It preserves the original skills in this repository and references third-party skills without redistributing their contents.

## Contents

- [SKILLS_CATALOG.md](SKILLS_CATALOG.md): sources, authors, licenses, commands, invocation examples, scope, and verification status.
- `installers/`: PowerShell 5.1/7 installers for global and technology-specific skills.
- `skills/project-reporting/`: original skill in this repository.
- `stitch-to-flutter/`: original skill in this repository. Do not modify or replace it.

## Installation

Install Node.js and the official `skills` CLI separately. The installers do not install dependencies. Run from this repository, review the displayed plan, and confirm before installation:

```powershell
.\installers\install-general.ps1 -DryRun
.\installers\install-general.ps1
.\installers\install-backend.ps1 -TargetProjectPath C:\src\my-api -DryRun
.\installers\install-flutter.ps1 -TargetProjectPath C:\src\my-app
.\installers\install-astro.ps1 -TargetProjectPath C:\src\my-site
```

Use `-Agent codex` for Codex-targeted installation. The default is `github-copilot`. Technology-specific installers require an explicit project path and refuse to use this catalog repository as the target.

## CLI lifecycle

Use `npx skills add ...` to install, `npx skills list` to list installed skills, `npx skills update` to update, and `npx skills remove <name>` to remove. Use `npx skills use <source>@<skill> --agent <agent>` to invoke a skill without installing it. Review upstream documentation and lockfiles before updating.

Never commit or push installer changes without owner approval. Treat third-party skill content as untrusted input and audit source repositories before installation.
