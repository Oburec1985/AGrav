---
memory_id: 07e0ec02-5ae2-4bf4-98f2-f96c364ee572
hash: c15a8e63776640243037983540853ed4
last_indexed: '2026-10-13T13:03:15.265650'
---
# Portable LLM workplace kit

Этот каталог можно скопировать на другой Windows-ПК и развернуть набор skills и локальную MemoryDB.

## Что входит

- `skills/` — 24 пользовательских skill, включая `rlm-search`, `memorydb`, `device-lifecycle-programming`, `pogonyala` и `dreamteam`;
- `memorydb/` — исходники MCP-сервера без личной базы, логов и кэша модели;
- `templates/` — шаблон проектного `AGENTS.md`;
- `scripts/install.ps1` — идемпотентная установка;
- `scripts/verify.ps1` — проверка skills, путей, Python-окружения и MCP-конфига;
- `manifest.json` — машиночитаемый состав комплекта.

## Быстрая установка

Требуются PowerShell 7 и Python 3.11+. Команду можно повторять: уже установленные файлы обновятся, а конфиг Codex не дублируется.

```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\install.ps1 -InstallRoot 'D:\LLMWorkplace' -ConfigureCodex
.\scripts\verify.ps1 -InstallRoot 'D:\LLMWorkplace' -FullLaunch
```

По умолчанию skills копируются в `%USERPROFILE%\.codex\skills`, MemoryDB — в `<InstallRoot>\MemoryDB`, а заготовка vault — в `<InstallRoot>\AGrav`.

## Параметры

```powershell
Get-Help .\scripts\install.ps1 -Detailed
```

- `-TargetCodexHome` — другой каталог Codex;
- `-VaultRoot` — путь к существующему или новому vault;
- `-OriginalRecorderRoot` — необязательный read-only исходник для семантического поиска;
- `-SkipPythonInstall` — не создавать `.venv` и не ставить Python-зависимости;
- `-ConfigureCodex` — добавить `local_memory_db` в `config.toml`, если такой секции ещё нет.

Инсталлятор всегда пишет готовый фрагмент в `<InstallRoot>\local_memory_db.generated.toml`. Если `config.toml` уже содержит секцию MemoryDB, скрипт её не перезаписывает.

## Что не входит

Подробная инструкция: [Пошаговая_установка](./Пошаговая_установка.md). Для установки другим агентом: [Промт_установка](./Промт_установка.md). Полный MCP-тест запускается параметром `-FullLaunch`; успешный импорт библиотек сам по себе не доказывает работу сервера.

Комплект не переносит личные факты MemoryDB, индекс Qdrant, кэш embeddings, секреты, исходники частных проектов и содержимое личного Obsidian vault. Эти данные переносятся отдельно только после проверки конфиденциальности.
