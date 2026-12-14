---
name: agrav-knowledge-base
description: Work with the AGrav Obsidian knowledge base at D:\works\AGrav. Use when
  the user mentions AGrav, the knowledge base, Obsidian vault, system skills, project
  memory, AGrav documentation, project standards, Relationships.md, history changes,
  or asks to work on projects whose context may live in AGrav.
memory_id: 16c55737-cd3c-431e-8cdd-69878dc2475c
hash: 447add7c7cca13315b55d38e29dce04f
last_indexed: '2026-10-13T13:03:02.171517'
---
# AGrav Knowledge Base

## Core Workflow

Treat `D:\works\AGrav` as the user's living external memory and primary source of project context.

At the start of every project task, read [project-iteration-log](../project-iteration-log/SKILL.md), the existing project journal and, when available, AGrav work status. This requirement applies to every harness independently of the chosen domain skill.

At the start of an AGrav-related task, read only the relevant entry points:
- `D:\works\AGrav\README_AI.md`
- `D:\works\AGrav\00_Система\Оглавление.md`
- `D:\works\AGrav\00_Система\Глобальный_индекс_работ.md` when the task refers to prior work, another project, folder, or chat
- `D:\works\AGrav\00_Система\Скиллы_ИИ.md`
- `D:\works\AGrav\00_Система\Код_Стандарты.md` when code standards matter
- `D:\works\AGrav\00_Система\skills\rlm-search\SKILL.md` for long-context / recursive research (RLM)
- `D:\works\AGrav\00_Система\Relationships.md` when architecture, project links, or new knowledge items matter
- `D:\works\AGrav\20_Проекты\Цех_Проектов.md` when choosing or locating an active project

Then search the specific domain folders before acting:
- `10_Работа` for work and engineering context
- `15_Дом` for home/network/infrastructure context
- `20_Проекты` for active project context
- `30_Библиотека` for books and reference material

## Knowledge Base Rules

Keep AGrav current when the task changes durable knowledge:
- Record important results, architectural decisions, and nontrivial fixes in the relevant AGrav note.
- Add or update globally reusable work topics in `D:\works\AGrav\00_Система\Глобальный_индекс_работ.md`; keep details in project logs and documentation.
- Add significant session/change entries to `D:\works\AGrav\90_Архив\История_изменений.md`, newest entry near the top under the title.
- Update `Relationships.md` when adding a significant project, technology, dependency, or knowledge item.
- Preserve the existing folder logic instead of placing scripts or notes in the vault root.
- For repeated tools, use the pattern `00_Система\Инструменты\ToolName.md` plus `00_Система\Инструменты\ToolName\` for scripts.
- New documents should include a backlink to the system index or the relevant section index.

If AGrav and the current code disagree, inspect both. Correct stale AGrav notes when the fix is obvious; ask the user for genuinely architectural conflicts.

## Canonical engineering and investigation rules

Read [Код_Стандарты](../../Код_Стандарты.md) for encodings, naming, builds and tests. For memory/CPU/hot paths use [runtime-programming](../runtime-programming/SKILL.md); for object structure and safe changes use [clear-code](../clear-code/SKILL.md); for fault investigation and logging use [error-investigation](../error-investigation/SKILL.md). The [iteration-log contract](../project-iteration-log/SKILL.md) owns the project journal, not a harness-specific CHANGELOG policy.

## Response Style

Answer the user in Russian unless they ask otherwise. Be brief, practical, and include parameter explanations when giving technical instructions.
## Error Investigation Memory

Use [error-investigation](../error-investigation/SKILL.md) for the project-local errors journal and evidence; link to it from the iteration log instead of copying it. Keep navigation and semantic links current using [maintenance](../../Инструменты/Сборка_Мусора.md).
