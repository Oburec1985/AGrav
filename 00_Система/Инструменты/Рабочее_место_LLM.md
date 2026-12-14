---
memory_id: f1f6dd63-362b-4ee5-81d1-483ae412e2af
hash: 7c0528b36aa725edc891d9bd39f215af
last_indexed: '2026-11-13T15:41:19.826073'
---
# Рабочее место LLM-агентов (DSH) на SKRIPNIKPC2

> Точка входа: [системное оглавление](../Оглавление.md) · Что делали последним: [Состояние работ](../Состояние_работ.md) · Маршрутизатор навыков: [Скиллы_ИИ.md](../Скиллы_ИИ.md)

## Контекст и связность

Рабочее место построено так, чтобы работу любого агента можно было поднять в любом
новом чате. Три слоя и их связка:

| Слой | Что хранит | Точка входа |
| --- | --- | --- |
| AGrav (внешняя память) | состояние работ, реестр проектов, индекс, история, правила | [Состояние работ](../Состояние_работ.md), [Оглавление](../Оглавление.md) |
| Журналы проектов | подробная хронология итераций внутри каждого проекта | ссылки из состояния работ и из [Цеха Проектов](../../20_Проекты/Цех_Проектов.md) |
| MemoryDB (локальные факты и производные индексы) | проверенные факты с тегом `project:<имя>`, находимые по смыслу | MCP-сервер `local_memory_db` |

Замкнутость обеспечивает [контракт трёх следов](../skills/project-iteration-log/SKILL.md). Журнал проекта — первичный источник и обязателен для любого харнесса даже без AGrav/MCP. Состояние AGrav — навигация, MemoryDB — проверенные факты и короткие записи итераций. Полный формат и правила краткости хранятся только в skill.

Проверка целостности — `D:\LLMWorkplace\scripts\check-context.ps1`: обходит журналы,
сверяет индекс, историю, состояние и ссылки, читает факты прямо из
`MemoryDB\data\records` и пишет отчёт
[context-audit.md](./Рабочее_место_LLM/context-audit.md). Ненулевой код возврата
означает настоящий разрыв цепочки, а не просто давно закрытый проект.

Установка выполнена по переносимому комплекту `llm-workplace-kit` и инструкции
`Промт_установка.md` из проекта
`D:\works\AGrav\20_Проекты\Настройка_рабочего_места_LLM_агентов`.
Ниже — что фактически установлено, где лежит, как проверено и что осталось ограничением.

## 1. Компьютер и харнесс

| Что | Значение |
| --- | --- |
| ОС | Windows 10 Pro 10.0.19045 (build 19045), ru-RU |
| Харнесс | DeepSeek Harness (DSH) 44.0.0, пакет `@deepseek-ai/dsh` 0.2.0-rc.2 |
| Как запускается | Electron-приложение `DeepSeek Harness.exe`, профиль `desktop`, Web UI `http://127.0.0.1:19387` |
| Shell установки | Windows PowerShell 5.1 (PowerShell 7 на машине отсутствует) |
| Python | 3.14.5 (`C:\Users\User\AppData\Local\Programs\Python\Python314\python.exe`) |
| Git | `C:\Program Files\Git\cmd\git.exe` |
| Домашний каталог DSH | `C:\Users\User\.dsh` (`DSH_HOME`) |
| Профиль DSH | `C:\Users\User\.dsh\profiles\desktop` |
| Патч профиля | `C:\Users\User\.dsh\profiles\desktop\cordis.patch.yml` |
| Каталог скиллов DSH | `C:\Users\User\.agents\skills` (ранг 500) |
| Проектный каталог скиллов | `D:\works\OburecGH\.agents\skills` (ранг 200) |

Дополнительно: `Codex` на машине остаётся отдельным харнессом со своими skills в
`C:\Users\User\.codex\skills`. Этот комплект настройки Codex **не меняет**.

## 2. Пути рабочего места

| Назначение | Путь |
| --- | --- |
| Корень установки | `D:\LLMWorkplace` |
| Runtime MemoryDB | `D:\LLMWorkplace\MemoryDB` |
| Python окружения | `D:\LLMWorkplace\MemoryDB\.venv\Scripts\python.exe` |
| Данные памяти (создаются при первом факте) | `D:\LLMWorkplace\MemoryDB\data` |
| Кэш модели embeddings | `D:\LLMWorkplace\MemoryDB\model_cache` |
| Сгенерированный MCP-фрагмент | `D:\LLMWorkplace\local_memory_db.generated.toml` |
| Патч DSH (sidecar) | `D:\LLMWorkplace\dsh_local_memory_db.patch.yml` |
| Скрипты установки | `D:\LLMWorkplace\scripts\install-dsh.ps1`, `register-mcp-dsh.ps1` |
| Логи и отчёты | `D:\LLMWorkplace\*.log`, `verify-*.log`, `smoke-*.txt` |
| Vault (внешняя память) | `D:\works\AGrav` — **существующий рабочий vault**, не пустой |
| Продуктовые исходники | `D:\works\OburecGH` |
| Оригинальный Recorder | `D:\works\windev-v3.9` (read-only, по смыслу) |

`D:\LLMWorkplace` выбран вместо домашнего каталога C: из-за свободного места
(D: ~1.5 ТБ против ~0.29 ТБ на C:) и потому, что комплект сам рекомендует этот путь.

## 3. Навыки: 24 skill и два корня DSH

Комплект содержит 24 навыка. Все установлены целиком — с `agents/`, `references/`,
`scripts/` и вложенными документами — и в двух местах, которые харнесс реально
сканирует:

- `C:\Users\User\.agents\skills` — общий пользовательский корень, работает во всех
  проектах DSH;
- `D:\works\OburecGH\.agents\skills` — проектный корень текущего рабочего каталога;
- `D:\works\AGrav\00_Система\skills` — зеркало в vault, чтобы маршрутизатор
  [Скиллы_ИИ.md](../Скиллы_ИИ.md) вёл на реально существующие файлы.

Состав: `agrav-knowledge-base`, `autonomous-device-debug`,
`centralized-deployment-config`, `channel-picker-search`, `clear-code`,
`device-lifecycle-programming`, `dreamteam`, `error-investigation`,
`extensible-program-architecture`, `global-work-index`, `lazarus-integrations`,
`lazarus-lcl-ui`, `lazarus-native-apps`, `learn-from-fixes`, `memorydb`,
`multi-agent-skill-guard`, `pogonyala`, `project-iteration-log`,
`recorder-unit-pipeline`, `recorderlnx`, `rlm-search`, `runtime-programming`,
`sharedutils-catalog`, `software-user-manuals`.

Подстановка шаблонных токенов выполнена: `AGRAV_ROOT=D:\works\AGrav`,
`OBURECGH_ROOT=D:\works\OburecGH`, `MEMORYDB_ROOT=D:\LLMWorkplace\MemoryDB`,
`ORIGINAL_RECORDER_ROOT=D:\works\windev-v3.9`,
`PYTHON_EXE=D:\LLMWorkplace\MemoryDB\.venv\Scripts\python.exe`.
Незаменённых токенов `{{...}}` не осталось ни в одном файле навыков.

**Проверка обнаружения харнессом:** после установки каталог навыков DSH обновился
без перезапуска приложения — все 24 навыка появились в каталоге сессии, и харнесс
действительно прочитал выбранный `SKILL.md`. Формат DSH: каталог `<имя>/SKILL.md`
с YAML-frontmatter, формат комплекта совместим без конвертации.

## 4. База знаний AGrav

Vault `D:\works\AGrav` уже существовал и использовался как рабочая внешняя память.
Комплект не создавал его заново и не перезаписывал личные данные. Что сделано:

- проверено наличие обязательных точек входа: `README_AI.md`,
  `00_Система\Оглавление.md`, `00_Система\Скиллы_ИИ.md`,
  `00_Система\Глобальный_индекс_работ.md`, `00_Система\Relationships.md`,
  `00_Система\Код_Стандарты.md`, `20_Проекты\Цех_Проектов.md`,
  `90_Архив\История_изменений.md`;
- в `00_Система\Скиллы_ИИ.md` маршрутизатор расширен со 9 до 24 навыков: добавлены
  разделы «Навигация по базе знаний и память», «Организация мультиагентной работы»,
  «Стек Lazarus / Delphi и общие утилиты», «Продуктовые навыки Recorder»;
- в vault добавлено зеркало недостающих 15 навыков (было 9, стало 24);
- все ссылки в маршрутизаторе указывают на существующие файлы этого компьютера.

Личные и приватные данные vault (аккаунты, персональные папки, содержимое заметок)
не переносились и не изменялись.

## 5. MemoryDB: локальная семантическая память и MCP

Установлено:

- исходники MemoryDB без личных данных — `D:\LLMWorkplace\MemoryDB`;
- отдельное окружение `.venv` (Python 3.14.5) с зависимостями из
  `requirements.txt`: `qdrant-client==1.18.0`, `fastembed==0.8.0`, `mcp==1.27.2`,
  `pydantic`, `PyYAML`;
- MCP-сервер зарегистрирован в DSH как stdio-сервер `local_memory_db`.

Способ регистрации (важно для будущих правок): DSH **не использует** формат
`[mcp_servers.*]` из `config.toml`. Регистрация — это строка в патче профиля
`C:\Users\User\.dsh\profiles\desktop\cordis.patch.yml`, внутри управляемого
участка:

```yaml
- insert:
    - id: mcp-local-memory-db
      name: '@deepseek-ai/dsh-mcp-client'
      config:
        serverName: local_memory_db
        transport: stdio
        command: 'D:\LLMWorkplace\MemoryDB\.venv\Scripts\python.exe'
        args: ['D:\LLMWorkplace\MemoryDB\src\main.py']
        env: { PYTHONPATH: 'D:\LLMWorkplace\MemoryDB', AGRAV_ROOT: 'D:\works\AGrav', ... }
```

`insert` без `id` добавляет строку на **host-плоскость**, и её инструменты видит
любой агент, включая пресет `standard`. Патчить `preset-standard` по `id` нельзя:
патч заменяет `config` целиком, то есть уничтожил бы весь встроенный список
плагинов пресета. Проверено экспериментально через `dsh --dump-config`.

Безопасность данных: рабочая база Codex
`D:\works\AGrav\20_Проекты\MemoryDB\data` **не подключена** и не изменялась.
Установка использует отдельный каталог данных, а smoke-тест — собственную
временную базу. Новая память создана пустой и затем наполнена осознанно.

Текущее содержимое новой памяти на 2026-10-13: 3 долговременных факта
(`RecorderLnx` — что такое оригинальный Recorder и где его исходники; модель
записи `.dat`/`.x`/`.mera` и правило `WriteTared`; порядок семантического поиска
по исходникам оригинала и кодировка cp1251) и индекс исходников оригинального
Recorder — 1906 чанков коллекции `source_code` по `D:\works\windev-v3.9`
(индексация read-only, исходники не изменялись).

## 6. Что проверено (факты запуска)

| Проверка | Команда | Результат |
| --- | --- | --- |
| Импорт зависимостей MemoryDB | `verify.ps1 -InstallRoot D:\LLMWorkplace -TargetCodexHome C:\Users\User\.agents` | `MemoryDB Python imports: OK`, `LLM workplace verification: OK`, exit 0 |
| Полный MCP smoke-test | `<venv>\python.exe <kit>\scripts\smoke_mcp.py D:\LLMWorkplace` | `{"status":"PASS"}` , exit 0 |
| Композиция профиля DSH | `dsh --profile dshtest --dump-config` с тем же патчем | MCP-строка принята, пресет `standard` сохранён, предупреждений загрузчика нет |
| Доступность MCP в харнессе | инструменты `mcp__local_memory_db__*` в каталоге сессии | сервер подключён, 8 инструментов видны модели |
| Запись, поиск и удаление факта через харнесс | `save_memory_fact` → `search_memory_facts` → `delete_memory_fact` | факт сохранён (UUID выдан), найден по смыслу (score 0.546), удалён; память снова пуста |
| Поиск по vault через харнесс | `search_vault_notes("маршрутизатор навыков AGrav")` | 3 результата; лучший `00_Система/Оглавление.md`, раздел «Точки входа», score 0.622 |
| Индекс исходников оригинала | `sync_original_recorder_sources(dry_run=true/false)` | 1906 чанков, `errors: 0`; повторный прогон обновил 2 чанка, 1904 пропустил |
| Семантический поиск по коду оригинала | `search_original_recorder_sources("назначение Recorder…")` | возвращены `mtc\scalarscn.cpp` 547–562, `rcsdk\include\Property.h` 235–269 и др.; диапазон подтверждён чтением файла в cp1251 |
| Долговременные факты | `save_memory_fact` ×3 → `search_memory_facts` | 3 факта сохранены, находятся по смыслу (score 0.44–0.74), файлы записей на диске |
| Обнаружение навыков | каталог навыков сессии DSH | 24 навыка, `SKILL.md` читается харнессом |
| Повторная установка | повторный запуск `install-dsh.ps1` и `register-mcp-dsh.ps1` | путь идемпотентен, дублей нет, данные сохраняются |

Дополнительно выполнена индексация реального vault:
`sync_vault_notes(dry_run=true)` показал «Создано новых индексов: 556, Обновлено: 8,
Пропущено: 1017, Удалено устаревших: 0», после чего выполнена запись. Отметки
индексации (`memory_id`, `hash`, `last_indexed`) дописаны в frontmatter заметок —
это ожидаемое поведение инструмента, а не повреждение базы.

Доказательства вызовов через сам харнесс:
[harness-mcp-check.md](./Рабочее_место_LLM/harness-mcp-check.md).

MCP smoke-test прошёл полный сценарий в двух отдельных процессах сервера:
`initialize` → `list_tools` (8 инструментов) → `save_memory_fact` →
`sync_vault_notes` → `search_vault_notes` (нашёл `check.md` во временном vault) →
`search_memory_facts` → `list_memory_facts` → повторный запуск с проверкой
сохранности → `delete_memory_fact` только собственного тестового факта.

Восемь инструментов сервера: `save_memory_fact`, `search_memory_facts`,
`list_memory_facts`, `delete_memory_fact`, `sync_vault_notes`,
`search_vault_notes`, `sync_original_recorder_sources`,
`search_original_recorder_sources`.

Модель embeddings `sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2`
скачана при первом запуске и закэширована в `D:\LLMWorkplace\MemoryDB\model_cache`.

## 7. Повторная установка и следующий запуск

```powershell
Set-ExecutionPolicy -Scope Process Bypass
# 1. навыки + MemoryDB + артефакты конфигурации (идемпотентно)
& 'D:\LLMWorkplace\scripts\install-dsh.ps1' `
    -KitRoot 'D:\works\AGrav\20_Проекты\Настройка_рабочего_места_LLM_агентов\distribution\llm-workplace-kit'
# 2. регистрация MCP в профиле DSH (перезаписывает только свой управляемый участок, делает backup)
& 'D:\LLMWorkplace\scripts\register-mcp-dsh.ps1'
```

После изменения патча профиля нужен перезапуск приложения DeepSeek Harness —
штатным способом, через закрытие и повторный запуск. Если сервер уже виден в
каталоге инструментов (`mcp__local_memory_db__*`), перезапуск не требуется.

## 8. Ограничения и оговорки

- **PowerShell 7 отсутствует.** Комплектный `scripts\install.ps1` написан в UTF-8
  без BOM и содержит кириллические литералы; Windows PowerShell 5.1 читает такой
  файл в ANSI (cp1251) и падает с ~23 ошибками разбора. Поэтому установка идёт
  через ASCII-адаптер `install-dsh.ps1` из этого рабочего места. Логика копирования
  и подстановки токенов сохранена, формат вывода — DSH вместо Codex.
- **`verify.ps1 -FullLaunch` возвращает 1 на PowerShell 5.1**, хотя сам smoke-test
  проходит (exit 0). Причина — сервер пишет журнал в stderr, а строгий режим 5.1
  превращает первую же строку stderr в завершающую ошибку обёртки. Проверка
  выполнена раздельно: `verify.ps1` без `-FullLaunch` (exit 0) и прямой запуск
  `smoke_mcp.py` (exit 0, `status: PASS`).
- **`recorderlnx` / `sharedutils-catalog` / `lazarus-*` — предметный пакет.**
  Исходники найдены: `D:\works\OburecGH\Lazarus\RecorderLnx`, общие утилиты
  `D:\works\OburecGH\sharedUtils` и `D:\works\OburecGH\Lazarus\SharedUtils`,
  оригинальный Recorder `D:\works\windev-v3.9`. Отдельного каталога `recorderlnx`
  в корне OburecGH нет — навык адресует `Lazarus\RecorderLnx`, что и записано в
  подстановке.
- **Индекс исходников Recorder проиндексирован** — 1906 чанков по
  `D:\works\windev-v3.9`, ошибок 0. Повторный `sync_original_recorder_sources`
  обновляет только изменённое, поэтому обычная работа RecorderLnx переиндексации
  не требует.
- **`sync_vault_notes` изменяет сами заметки** — дописывает frontmatter
  (`memory_id`, `hash`, `last_indexed`). Индексация реального vault выполнена и
  проверена поиском; при следующей синхронизации изменится только то, что реально
  изменилось.
- **Ключи моделей вводятся через `C:\Users\User\Desktop\Set-KimiApiKey.bat`.**
  Скрипт спрашивает ключ Kimi (платформа platform.kimi.ai / Moonshot), сохраняет его
  в пользовательскую переменную `KIMI_MOONSHOT_API_KEY` (`HKCU\Environment`) через
  `setx`, показывает только первые символы, с `/test` проверяет ключ запросом
  `GET https://api.moonshot.ai/v1/models`, с `/delete` удаляет переменную. Ключ
  хранится только в реестре и не пишется в файлы проекта. После сохранения харнесс
  нужно **полностью перезапустить**: он читает окружение при старте. Провайдер
  `kimi-coding` в `cordis.patch.yml` этому ключу не соответствует — он подписочный
  (`api.kimi.com/coding`, `KIMI_CODING_API_KEY`); для ключа Moonshot нужен отдельный
  провайдер с base URL `https://api.moonshot.ai/v1`.
- **Рабочая база MemoryDB Codex не мигрирована.** Комплект не переносит личные
  факты, индекс Qdrant и кэш модели; это делается отдельно после проверки
  конфиденциальности.
- **MCP-инструменты доступны уже в текущей сессии** (`mcp__local_memory_db__*`),
  перезапуск для работы не обязателен. Перезапуск нужен только если после правки
  патча инструменты не появились.
- **`rg` (ripgrep) не установлен.** Навыки используют его для точного поиска;
  пока доступны только встроенные средства поиска харнесса.
- **Сервер MemoryDB запускается приложением DSH** и держит файловую блокировку
  локальной Qdrant. Второй процесс с тем же каталогом данных работать не будет —
  это ожидаемое ограничение, а не ошибка установки.

## 9. Связанные файлы

Скрипты установки и обслуживания (копии, пригодные для повторного запуска):

- [install-dsh.ps1](./Рабочее_место_LLM/install-dsh.ps1) — навыки, MemoryDB, `.venv`, артефакты конфигурации;
- [register-mcp-dsh.ps1](./Рабочее_место_LLM/register-mcp-dsh.ps1) — регистрация MCP в профиле DSH с проверкой через `--dump-config`;
- `D:\LLMWorkplace\scripts\check-context.ps1` — аудит связности трёх слоёв, отчёт [context-audit.md](./Рабочее_место_LLM/context-audit.md);
- `D:\LLMWorkplace\scripts\install-blender-mcp.ps1` и `register-blender-mcp-dsh.ps1` — подготовка Blender MCP (ждёт установки Blender).

Доказательства запусков:

- [verify-dsh.txt](./Рабочее_место_LLM/verify-dsh.txt) — проверка комплекта, exit 0;
- [smoke-result.json](./Рабочее_место_LLM/smoke-result.json) — итог полного MCP-теста, `status: PASS`;
- [smoke-mcp-trace.txt](./Рабочее_место_LLM/smoke-mcp-trace.txt) — выжимка журнала сервера (запись, индексация, поиск, удаление);
- [smoke-stdout.txt](./Рабочее_место_LLM/smoke-stdout.txt), [smoke-stderr.txt](./Рабочее_место_LLM/smoke-stderr.txt) — полный вывод теста;
- [harness-mcp-check.md](./Рабочее_место_LLM/harness-mcp-check.md) — вызовы MCP-инструментов изнутри сессии DSH;
- [pip-install-tail.txt](./Рабочее_место_LLM/pip-install-tail.txt) — итог установки зависимостей в `.venv`.

Конфигурация:

- [local_memory_db.generated.toml](./Рабочее_место_LLM/local_memory_db.generated.toml) — фрагмент в формате Codex (справочно, DSH его не читает);
- [dsh_local_memory_db.patch.yml](./Рабочее_место_LLM/dsh_local_memory_db.patch.yml) — тот же сервер в формате патча DSH.

Комплект-источник:
`D:\works\AGrav\20_Проекты\Настройка_рабочего_места_LLM_агентов\distribution\llm-workplace-kit`.

## Связанные материалы

- [MemoryDB: документация проекта](../../20_%D0%9F%D1%80%D0%BE%D0%B5%D0%BA%D1%82%D1%8B/MemoryDB/docs/README.md)
- [Архитектура памяти и источники знаний](../../20_%D0%9F%D1%80%D0%BE%D0%B5%D0%BA%D1%82%D1%8B/MemoryDB/docs/architecture.md)
- [Индексатор заметок AGrav](%D0%98%D0%BD%D0%B4%D0%B5%D0%BA%D1%81%D0%B0%D1%82%D0%BE%D1%80_%D0%91%D0%97.md)
- [Комплект и презентация рабочего места](../../20_%D0%9F%D1%80%D0%BE%D0%B5%D0%BA%D1%82%D1%8B/%D0%9D%D0%B0%D1%81%D1%82%D1%80%D0%BE%D0%B9%D0%BA%D0%B0_%D1%80%D0%B0%D0%B1%D0%BE%D1%87%D0%B5%D0%B3%D0%BE_%D0%BC%D0%B5%D1%81%D1%82%D0%B0_LLM_%D0%B0%D0%B3%D0%B5%D0%BD%D1%82%D0%BE%D0%B2/README.md)
- [Карта каталогов](../../%D0%9D%D0%B0%D0%B2%D0%B8%D0%B3%D0%B0%D1%86%D0%B8%D1%8F_%D0%BA%D0%B0%D1%82%D0%B0%D0%BB%D0%BE%D0%B3%D0%BE%D0%B2/AGrav%20%E2%80%94%20%D0%BA%D0%B0%D1%82%D0%B0%D0%BB%D0%BE%D0%B3.md)

## Обязательное журналирование в любом харнессе

Владелец правила — [project-iteration-log](../skills/project-iteration-log/SKILL.md), а не инструкции конкретного приложения. Подключать как обязательное сквозное правило, а не только как skill, выбираемый маршрутизатором.

В каждом проекте добавлять короткий триггер в нативно читаемые правила харнесса: `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, правило Cursor или соответствующая настройка DSH/другого приложения. Правила конкретного проекта сохранять; нельзя перезаписывать их целиком. Для веб-чата открывать инструкции и журнал через GitHub и записывать результат в той же ветке. Если харнесс не поддерживает файловые правила, перенести тот же триггер в его поддерживаемую проектную инструкцию.

После подключения **проверить реальную загрузку** инструкции. Пробная итерация: запрос с разговорной формой и контекстом, нормализованная датированная запись в единственном журнале, повторное открытие в новой сессии, проверка доступных следов AGrav/MemoryDB. Повторный запуск не должен создавать дубль. Наличие файла само по себе не доказывает, что харнесс его читает.

Исторический комплект и снимки октября 2026 года не являются источником актуальной версии этого правила. При новой установке брать текущий skill из AGrav; старые проверенные архивы не подменять незаметно.

### Подключение существующего внешнего проекта

[install_journal_rules.py](Рабочее_место_LLM/install_journal_rules.py) — переносимый установщик на Python 3.10+ без внешних зависимостей. Из корня AGrav, для конкретного проекта:

```powershell
python "00_Система/Инструменты/Рабочее_место_LLM/install_journal_rules.py" --project "путь-к-проекту" --harness all
python "00_Система/Инструменты/Рабочее_место_LLM/install_journal_rules.py" --project "путь-к-проекту" --harness all --apply
python "00_Система/Инструменты/Рабочее_место_LLM/install_journal_rules.py" --project "путь-к-проекту" --harness all --check
```

Первая команда показывает план, вторая изменяет только выбранные правила и производную копию контракта, третья проверяет идемпотентность. Внешнему проекту достаточно одной переносимой копии в `.agents/agrav/project-iteration-log.md`; все харнессы получают короткий триггер со ссылкой на неё. Источник версии — канонический skill AGrav; копия имеет SHA-256 исходника и обновляется повторным запуском, её не редактировать вручную.

Выбирать `--harness agents`, `claude`, `gemini`, `cursor` или `all`. Для DSH и других харнессов указать `--instruction-file` с фактическим проектным файлом инструкций. Если известен единственный существующий журнал, передать `--journal` с путём относительно проекта. При отсутствии этого параметра выбор журнала выполняется по контракту. Не использовать установщик на самом vault AGrav: его корневые правила уже ссылаются на канонический skill. Для ещё не слитой ветки можно передать `--vault-url` с URL соответствующей ревизии для ссылок в копии.

Перед применением проверить план и diff, убедиться, что прежние инструкции не противоречат новому правилу, затем выполнить реальную пробную итерацию в каждом используемом харнессе. Наличие файлов и прохождение unit-тестов не заменяет проверку загрузки правил конкретным приложением.

[Тесты установщика](Рабочее_место_LLM/test_install_journal_rules.py): локально выполнены четыре теста на временном проекте (сохранение инструкций и BOM/CRLF, повторная установка, защита ручной копии и некорректных путей/маркеров, произвольный файл правил).

### Выпуск актуального комплекта

Исторические `distribution` и `handoff` — снимки. Новый комплект собирается из текущих канонических skills, исходников MemoryDB и проверяемого установочного каркаса. Из корня AGrav:

```powershell
python "00_Система/Инструменты/Рабочее_место_LLM/build_current_kit.py" --root . --output "scratch/llm-workplace-kit-current"
```

[Сборщик](Рабочее_место_LLM/build_current_kit.py) выпускает новый каталог и ZIP с manifest SHA-256, не переносит vault или данные памяти. После сборки на целевой машине проверить установку и полный MCP smoke-test, затем реальную пробную итерацию в нужном харнессе. Старые отчёты PASS не относятся к новому ZIP.

### Проверяемая запись без зависимости от харнесса

[journal_entry.py](Рабочее_место_LLM/journal_entry.py) входит в актуальный комплект. Он принимает JSON, подготовленный ведущим агентом после осмысленной нормализации запроса; не читает диалоги и не требует MCP. Обязательные поля: `id` (устойчивый ID итерации), `timestamp` (ISO с часовым поясом либо только дата), `title`, `request`, `done`, `verification`, `status`, `agrav`, `memorydb`; при частичной/заблокированной работе — `next_step`, по необходимости `decision`. Все поля краткие, в одну строку. В двух следах указывать реальный статус, а не придумывать успех.

```powershell
python scripts/journal_entry.py --project <project> --journal docs/iteration-log.md --entry-json <local-entry.json> --apply
python scripts/journal_entry.py --project <project> --journal docs/iteration-log.md --entry-json <local-entry.json> --check
```

Путь `docs/iteration-log.md` — пример; использовать существующий канонический журнал. Если его действительно нет, только тогда разрешён `--create`. Без `--apply` запись не меняется. При повторе той же итерации использовать прежний ID. [Тесты](Рабочее_место_LLM/test_journal_entry.py) проверяют общий журнал для четырёх адаптеров, повтор, обновление, неполные записи, путь и блокировку. Это проверка файлового контракта, а не доказательство поведения LLM в живом приложении.
