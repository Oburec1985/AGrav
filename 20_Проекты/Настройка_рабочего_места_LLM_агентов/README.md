---
memory_id: 7f088e35-9b25-43d0-98a5-50fff532fe5a
hash: 91511f825da1240157804db4c35ffb6e
last_indexed: '2026-10-13T13:03:14.704496'
---
# Настройка рабочего места для разработки с LLM-агентами

> Раздел: [Цех проектов](../Цех_Проектов.md) · [Системное оглавление](../../00_Система/Оглавление.md)

Материалы для короткой презентации о том, как организовать инструкции, skills, проектные правила и внешнюю память разработчика без дублирования.

## Актуальная презентация

Отдельный проект для дальнейшей доработки: [Oburec1985/llm-workplace-presentation](https://github.com/Oburec1985/llm-workplace-presentation). Локальный checkout: `D:\works\llm-workplace-presentation`. [Инструкция веб-чату](https://github.com/Oburec1985/llm-workplace-presentation/blob/main/WEB_CHAT.md) описывает правку презентации из репозитория; история и установочный комплект остаются в этом исходном проекте.

Версия **v4 от 14 декабря 2026, 14 слайдов**: [PowerPoint](./output/LLM_workplace_Agrav_v4.pptx) и [PDF](./output/LLM_workplace_Agrav_v4.pdf). 12 основных слайдов и 2 справочных. Добавлены архитектура SignalStudio с Graphify и примеры четырёх проектов. Готовые файлы в этой папке обновлены из проверенной сборки отдельного репозитория и совпадают с ней по SHA-256. Иконки, схемы, таблица и текст редактируются в PowerPoint; заметки содержат пояснения и источники.

Текущие исходники, скриншот SignalStudio и команды сборки находятся в [отдельном репозитории](https://github.com/Oburec1985/llm-workplace-presentation/tree/codex/graphify-project-examples), локально `D:\works\llm-workplace-presentation`. Старые `src/` и `outline.md` этого проекта сохраняют историю предыдущей редакции на 12 слайдов; для пересборки актуального файла используйте отдельный проект. Прежний PPTX сохранён в `.build-v4/before-14-slides/`.

v2 и v3 сохранены как предыдущие версии. Установочные ZIP остаются снимками от 13 октября 2026; обновление презентации не означает повторной проверки или обновления этих архивов.

## Состав

- `skill-system-audit.md` — результаты ревизии AGrav и принятая модель ответственности;
- `outline.md` — исторический сценарий предыдущей редакции;
- `Приложения/` — каталог рекомендуемых skills, инструментов и уровней установки;
- `src/` — редактируемый исходник генерации презентации;
- `output/` — проверенный `.pptx`;
- `output/LLM_workplace_Agrav_v3.pptx` — версия из 13 слайдов с MemoryDB, RLM, командой Погонялы и развёртыванием;
- `distribution/llm-workplace-kit/` — переносимый комплект skills, MemoryDB, шаблонов и PowerShell-установщика;
- `cach/notes_last_state.md` — журнал итераций проекта.

## Перенос на другой ПК

Актуальный архив `llm-workplace-kit-current.zip` формируется [сборщиком](../../00_Система/Инструменты/Рабочее_место_LLM/build_current_kit.py) и доступен в [артефактах CI](https://github.com/Oburec1985/AGrav/actions/workflows/vault-integrity.yml). Старый `output/llm-workplace-kit.zip` — только исторический локальный снимок. После распаковки актуального комплекта запустить `scripts/install.ps1`, затем `scripts/verify.ps1 -FullLaunch`. В комплект входят `Пошаговая_установка.md` и `Промт_установка.md` для адаптации к другому LLM-харнессу. Личные данные MemoryDB и Obsidian vault в архив не входят.

## Основной принцип

Каждое обязательное правило имеет одного владельца. Системный промт и индексы объясняют, когда открыть профильный skill, но не пересказывают его содержание.

## Актуальный контракт памяти и журналирования

В любом харнессе при любой проектной итерации обязателен [project-iteration-log](../../00_Система/skills/project-iteration-log/SKILL.md): краткий профессионально сформулированный запрос, дата/время, фактический результат, проверка, статус. [Подключение в рабочих проектах](../../00_Система/Инструменты/Рабочее_место_LLM.md#обязательное-журналирование-в-любом-харнессе). Старые архивы и копии `distribution`/`handoff` отражают исторические снимки и не являются действующей версией правил; при установке использовать канонический skill из AGrav. Их проверка в октябре не подтверждает новую установку.

## Актуальный выпуск комплекта

Исторические архивы 13.10.2026 не перезаписываются. [Сборщик актуального комплекта](../../00_Система/Инструменты/Рабочее_место_LLM/build_current_kit.py) получает канонические skills и код MemoryDB текущей ревизии, включает универсальный установщик журналирования и создаёт отдельный ZIP с контрольными суммами. Инструкция и ограничения проверки: [рабочее место LLM](../../00_Система/Инструменты/Рабочее_место_LLM.md#выпуск-актуального-комплекта).

## Связанные материалы и происхождение

### Датированные результаты проверок рабочего места

- [context-audit-2026-12-14.md](cach/context-audit-2026-12-14.md)
- [context-audit-git-current-2026-12-14.md](cach/context-audit-git-current-2026-12-14.md)
- [context-audit-git-update-2026-12-14.md](cach/context-audit-git-update-2026-12-14.md)
- [context-audit-publish-2026-12-14.md](cach/context-audit-publish-2026-12-14.md)
- [context-audit-rebuild14-2026-12-14.md](cach/context-audit-rebuild14-2026-12-14.md)
- [context-audit-v4-2026-12-14.md](cach/context-audit-v4-2026-12-14.md)

### Исторические поставочные копии

Это документы исторической поставки, не действующие правила и не новый источник знания. Не индексировать их в MemoryDB. Текущие оригиналы указаны отдельно.

- [Проверка_полного_запуска.md](output/%D0%9F%D1%80%D0%BE%D0%B2%D0%B5%D1%80%D0%BA%D0%B0_%D0%BF%D0%BE%D0%BB%D0%BD%D0%BE%D0%B3%D0%BE_%D0%B7%D0%B0%D0%BF%D1%83%D1%81%D0%BA%D0%B0.md) — [handoff](handoff/%D0%9F%D1%80%D0%BE%D0%B2%D0%B5%D1%80%D0%BA%D0%B0_%D0%BF%D0%BE%D0%BB%D0%BD%D0%BE%D0%B3%D0%BE_%D0%B7%D0%B0%D0%BF%D1%83%D1%81%D0%BA%D0%B0.md)
- [С_чего_начать.md](%D0%9F%D1%80%D0%B8%D0%BB%D0%BE%D0%B6%D0%B5%D0%BD%D0%B8%D1%8F/%D0%9F%D0%BE%D1%88%D0%B0%D0%B3%D0%BE%D0%B2%D0%B0%D1%8F_%D1%83%D1%81%D1%82%D0%B0%D0%BD%D0%BE%D0%B2%D0%BA%D0%B0.md) — [handoff](handoff/%D0%A1_%D1%87%D0%B5%D0%B3%D0%BE_%D0%BD%D0%B0%D1%87%D0%B0%D1%82%D1%8C.md)
- [memorydb/docs/architecture.md](../MemoryDB/docs/architecture.md) — [distribution](distribution/llm-workplace-kit/memorydb/docs/architecture.md) · [handoff](handoff/llm-workplace-kit/memorydb/docs/architecture.md)
- [memorydb/docs/llm_memory_instructions.md](../MemoryDB/docs/llm_memory_instructions.md) — [distribution](distribution/llm-workplace-kit/memorydb/docs/llm_memory_instructions.md) · [handoff](handoff/llm-workplace-kit/memorydb/docs/llm_memory_instructions.md)
- [memorydb/docs/README.md](../MemoryDB/docs/README.md) — [distribution](distribution/llm-workplace-kit/memorydb/docs/README.md) · [handoff](handoff/llm-workplace-kit/memorydb/docs/README.md)
- [skills/agrav-knowledge-base/SKILL.md](../../00_%D0%A1%D0%B8%D1%81%D1%82%D0%B5%D0%BC%D0%B0/skills/agrav-knowledge-base/SKILL.md) — [distribution](distribution/llm-workplace-kit/skills/agrav-knowledge-base/SKILL.md) · [handoff](handoff/llm-workplace-kit/skills/agrav-knowledge-base/SKILL.md)
- [skills/autonomous-device-debug/SKILL.md](../../00_%D0%A1%D0%B8%D1%81%D1%82%D0%B5%D0%BC%D0%B0/skills/autonomous-device-debug/SKILL.md) — [distribution](distribution/llm-workplace-kit/skills/autonomous-device-debug/SKILL.md) · [handoff](handoff/llm-workplace-kit/skills/autonomous-device-debug/SKILL.md)
- [skills/centralized-deployment-config/SKILL.md](../../00_%D0%A1%D0%B8%D1%81%D1%82%D0%B5%D0%BC%D0%B0/skills/centralized-deployment-config/SKILL.md) — [distribution](distribution/llm-workplace-kit/skills/centralized-deployment-config/SKILL.md) · [handoff](handoff/llm-workplace-kit/skills/centralized-deployment-config/SKILL.md)
- [skills/channel-picker-search/SKILL.md](../../00_%D0%A1%D0%B8%D1%81%D1%82%D0%B5%D0%BC%D0%B0/skills/channel-picker-search/SKILL.md) — [distribution](distribution/llm-workplace-kit/skills/channel-picker-search/SKILL.md) · [handoff](handoff/llm-workplace-kit/skills/channel-picker-search/SKILL.md)
- [skills/clear-code/SKILL.md](../../00_%D0%A1%D0%B8%D1%81%D1%82%D0%B5%D0%BC%D0%B0/skills/clear-code/SKILL.md) — [distribution](distribution/llm-workplace-kit/skills/clear-code/SKILL.md) · [handoff](handoff/llm-workplace-kit/skills/clear-code/SKILL.md)
- [skills/device-lifecycle-programming/SKILL.md](../../00_%D0%A1%D0%B8%D1%81%D1%82%D0%B5%D0%BC%D0%B0/skills/device-lifecycle-programming/SKILL.md) — [distribution](distribution/llm-workplace-kit/skills/device-lifecycle-programming/SKILL.md) · [handoff](handoff/llm-workplace-kit/skills/device-lifecycle-programming/SKILL.md)
- [skills/dreamteam/SKILL.md](../../00_%D0%A1%D0%B8%D1%81%D1%82%D0%B5%D0%BC%D0%B0/skills/dreamteam/SKILL.md) — [distribution](distribution/llm-workplace-kit/skills/dreamteam/SKILL.md) · [handoff](handoff/llm-workplace-kit/skills/dreamteam/SKILL.md)
- [skills/extensible-program-architecture/SKILL.md](../../00_%D0%A1%D0%B8%D1%81%D1%82%D0%B5%D0%BC%D0%B0/skills/extensible-program-architecture/SKILL.md) — [distribution](distribution/llm-workplace-kit/skills/extensible-program-architecture/SKILL.md) · [handoff](handoff/llm-workplace-kit/skills/extensible-program-architecture/SKILL.md)
- [skills/global-work-index/SKILL.md](../../00_%D0%A1%D0%B8%D1%81%D1%82%D0%B5%D0%BC%D0%B0/skills/global-work-index/SKILL.md) — [distribution](distribution/llm-workplace-kit/skills/global-work-index/SKILL.md) · [handoff](handoff/llm-workplace-kit/skills/global-work-index/SKILL.md)
- [skills/lazarus-integrations/SKILL.md](../../00_%D0%A1%D0%B8%D1%81%D1%82%D0%B5%D0%BC%D0%B0/skills/lazarus-integrations/SKILL.md) — [distribution](distribution/llm-workplace-kit/skills/lazarus-integrations/SKILL.md) · [handoff](handoff/llm-workplace-kit/skills/lazarus-integrations/SKILL.md)
- [skills/lazarus-lcl-ui/SKILL.md](../../00_%D0%A1%D0%B8%D1%81%D1%82%D0%B5%D0%BC%D0%B0/skills/lazarus-lcl-ui/SKILL.md) — [distribution](distribution/llm-workplace-kit/skills/lazarus-lcl-ui/SKILL.md) · [handoff](handoff/llm-workplace-kit/skills/lazarus-lcl-ui/SKILL.md)
- [skills/lazarus-native-apps/references/context7-sources.md](../../00_%D0%A1%D0%B8%D1%81%D1%82%D0%B5%D0%BC%D0%B0/skills/lazarus-native-apps/references/context7-sources.md) — [distribution](distribution/llm-workplace-kit/skills/lazarus-native-apps/references/context7-sources.md) · [handoff](handoff/llm-workplace-kit/skills/lazarus-native-apps/references/context7-sources.md)
- [skills/lazarus-native-apps/SKILL.md](../../00_%D0%A1%D0%B8%D1%81%D1%82%D0%B5%D0%BC%D0%B0/skills/lazarus-native-apps/SKILL.md) — [distribution](distribution/llm-workplace-kit/skills/lazarus-native-apps/SKILL.md) · [handoff](handoff/llm-workplace-kit/skills/lazarus-native-apps/SKILL.md)
- [skills/multi-agent-skill-guard/SKILL.md](../../00_%D0%A1%D0%B8%D1%81%D1%82%D0%B5%D0%BC%D0%B0/skills/multi-agent-skill-guard/SKILL.md) — [distribution](distribution/llm-workplace-kit/skills/multi-agent-skill-guard/SKILL.md) · [handoff](handoff/llm-workplace-kit/skills/multi-agent-skill-guard/SKILL.md)
- [skills/pogonyala/SKILL.md](../../00_%D0%A1%D0%B8%D1%81%D1%82%D0%B5%D0%BC%D0%B0/skills/pogonyala/SKILL.md) — [distribution](distribution/llm-workplace-kit/skills/pogonyala/SKILL.md) · [handoff](handoff/llm-workplace-kit/skills/pogonyala/SKILL.md)
- [skills/project-iteration-log/SKILL.md](../../00_%D0%A1%D0%B8%D1%81%D1%82%D0%B5%D0%BC%D0%B0/skills/project-iteration-log/SKILL.md) — [distribution](distribution/llm-workplace-kit/skills/project-iteration-log/SKILL.md) · [handoff](handoff/llm-workplace-kit/skills/project-iteration-log/SKILL.md)
- [skills/recorder-unit-pipeline/SKILL.md](../../00_%D0%A1%D0%B8%D1%81%D1%82%D0%B5%D0%BC%D0%B0/skills/recorder-unit-pipeline/SKILL.md) — [distribution](distribution/llm-workplace-kit/skills/recorder-unit-pipeline/SKILL.md) · [handoff](handoff/llm-workplace-kit/skills/recorder-unit-pipeline/SKILL.md)
- [skills/recorderlnx/SKILL.md](../../00_%D0%A1%D0%B8%D1%81%D1%82%D0%B5%D0%BC%D0%B0/skills/recorderlnx/SKILL.md) — [distribution](distribution/llm-workplace-kit/skills/recorderlnx/SKILL.md) · [handoff](handoff/llm-workplace-kit/skills/recorderlnx/SKILL.md)
- [skills/rlm-search/references/reference.md](../../00_%D0%A1%D0%B8%D1%81%D1%82%D0%B5%D0%BC%D0%B0/skills/rlm-search/references/reference.md) — [distribution](distribution/llm-workplace-kit/skills/rlm-search/references/reference.md) · [handoff](handoff/llm-workplace-kit/skills/rlm-search/references/reference.md)
- [skills/software-user-manuals/SKILL.md](../../00_%D0%A1%D0%B8%D1%81%D1%82%D0%B5%D0%BC%D0%B0/skills/software-user-manuals/SKILL.md) — [distribution](distribution/llm-workplace-kit/skills/software-user-manuals/SKILL.md) · [handoff](handoff/llm-workplace-kit/skills/software-user-manuals/SKILL.md)
- [templates/AGENTS.md](../../AGENTS.md) — [distribution](distribution/llm-workplace-kit/templates/AGENTS.md) · [handoff](handoff/llm-workplace-kit/templates/AGENTS.md)
