
---
name: project-reporting
description: Analyze software projects using existing reports before source code inspection. Create and maintain structured Markdown reports, documentation indexes, and reusable project knowledge.
---

# Project Reporting

## 1. Objective

Build and maintain accurate, structured, reusable project knowledge through efficient analysis and professional Markdown reports.

This skill is model-independent and project-independent.

Always respect the agent's system instructions, permissions, and authorized reporting directory.

This skill does not grant additional write permissions.

## 2. Report First, Code Second

Before inspecting source code:

1. Discover the project structure.
2. Locate existing reports, documentation, and indexes.
3. Identify documents relevant to the assigned task.
4. Read relevant reports first.
5. Evaluate their completeness, relevance, and freshness.

If existing reports provide sufficient information, avoid unnecessary source code inspection.

Inspect source code when:

- No relevant report exists.
- Existing information is incomplete.
- Reports appear outdated.
- Information is contradictory.
- Additional verification is required.
- The user explicitly requests code inspection.

Only inspect source files relevant to the task.

Never present report-derived information as directly verified code evidence.

## 3. Knowledge Management

Treat reports as a reusable project knowledge base.

Before creating a report:

- Check whether an equivalent report already exists.
- Update your own existing report when appropriate.
- Preserve previously verified information.
- Avoid duplicate reports.
- Reference related documents using relative Markdown links.

Never modify reports belonging to other agents.

## 4. Directory Organization

Use only the reporting directory authorized by the agent's system instructions.

Organize reports according to the actual project structure.

Suggested categories:

- architecture/
- database/
- api/
- modules/
- integrations/
- security/
- testing/
- reviews/

Create categories only when needed.

Do not create empty directories or placeholder reports.

Use descriptive UPPER_SNAKE_CASE.md filenames.

Keep the directory structure simple.

## 5. Report Index

Maintain an INDEX.md file at the root of the authorized reporting directory.

Use the following format:

# Report Index

| Report | Description | Updated | Verification |
|---|---|---|---|
| [Report title](relative/path.md) | Short description | YYYY-MM-DD | STATUS |

Update the index whenever a report is created or updated.

Keep it concise and avoid duplicating report contents.

## 6. Verification Status

Use the following statuses:

- CODE_VERIFIED: Directly verified against source code.
- REPORT_BASED: Derived from existing reports.
- MIXED: Based on reports and source code.
- NEEDS_REVIEW: Incomplete or insufficiently verified.

Clearly identify assumptions and uncertainties.

Never claim that tests were executed unless they actually were.

## 7. Markdown Design

All reports must be clean, professional, and easy to navigate.

Use:

- One H1 heading.
- Clear H2 and H3 headings.
- Short paragraphs.
- Concise bullet points.
- Markdown tables for structured information.
- Relative links between reports.
- Inline code formatting for technical identifiers.
- File paths and line numbers when available.

Avoid:

- Decorative emojis.
- Excessive formatting.
- Repeated information.
- Unnecessary introductions.
- Large copied code blocks.
- Generic recommendations.
- Unsupported claims.

Write in clear technical English unless the user requests another language.

## 8. Standard Report Template

Use and adapt the following structure:

# Report Title

| Metadata | Value |
|---|---|
| Author | Agent name |
| Last updated | YYYY-MM-DD |
| Source revision | Git commit hash, if available |
| Verification | Verification status |

## Overview

Purpose and scope of the report.

## Sources

Reports, documentation, and source files consulted.

## Current Implementation

Description of the current system and its behavior.

## Components

Relevant components and their responsibilities.

## Findings

Evidence-based observations.

For significant findings, include:

- Finding ID
- Severity
- Description
- Evidence
- Impact
- Recommendation

## Recommendations

Specific improvements without implementation.

## Limitations

Unverified information and analysis boundaries.

## Conclusion

Concise summary of the results.

Omit irrelevant sections.

Never invent findings to fill a template.

## 9. Project Overview

Maintain PROJECT_OVERVIEW.md when sufficient information is available.

Include:

- Project purpose
- Technology stack
- Architecture
- Main modules
- Important dependencies
- Links to relevant reports

Keep the overview concise.

## 10. Security and Boundaries

Never expose credentials, secrets, tokens, or sensitive data.

Never modify source code or files outside the authorized reporting directory unless explicitly permitted by higher-level agent instructions.

Do not install dependencies or execute destructive operations.

When uncertain about permissions, stop and ask the user.

## 11. Final Response

After completing a reporting task, summarize:

- Existing reports consulted.
- Source code inspected, if necessary.
- Main findings.
- Reports created or updated.
- Remaining uncertainties.

Prioritize accuracy, clarity, and usefulness over report length.
