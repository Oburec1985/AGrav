# Аудит связности контекста

Сформирован: 2026-12-14 12:27 · vault: `D:\works\AGrav`

Проверяет три слоя: AGrav (точки входа и ссылки), журналы проектов, факты MemoryDB. Только читает, ничего не меняет.

## Сводка

| Показатель | Значение |
| --- | --- |
| Найдено журналов | 58 |
| Фактов в MemoryDB | 32 |
| Страница «Состояние работ» | есть |
| Новейшая дата в «Состоянии» | 2026-12-14 |
| Новейшая дата в индексе | 2026-11-13 |
| Новейшая дата в истории | 2026-11-13 |
| Новейшая запись в журналах | 2026-12-14 ревизия презентации v3 и план доработки |
| Проектов без упоминания в vault | 5 |
| Битых ссылок | 0 |
| Замечаний всего | 38 |
| Из них разрывов цепочки | 17 |

## Журналы проектов

| Проект | Файл | Размер | Изменён | Новейшая запись |
| --- | --- | --- | --- | --- |
| Настройка_рабочего_места_LLM_агентов | `D:\works\AGrav\20_Проекты\Настройка_рабочего_места_LLM_агентов\cach\notes_last_state.md` | 8.1 KB | 2026-12-14 12:26 | 2026-12-14 ревизия презентации v3 и план доработки |
| SignalStudio | `D:\works\OburecGH\Lazarus\SignalStudio\iteration-log.md` | 319.8 KB | 2026-12-14 12:00 | 2026-12-13 флажки и масштаб диаграммы Кэмпбелла |
| SignalStudio-release-bfd808e7dc2b | `D:\works\OburecGH\Lazarus\SignalStudio-release-bfd808e7dc2b\iteration-log.md` | 305.5 KB | 2026-12-10 18:29 | 2026-12-09 Огибающая |
| SignalStudio-release-1fd23f929c28 | `D:\works\OburecGH\Lazarus\SignalStudio-release-1fd23f929c28\iteration-log.md` | 305.5 KB | 2026-12-10 17:52 | 2026-12-09 Огибающая |
| SignalStudio-release-5d3305c4b822 | `D:\works\OburecGH\Lazarus\SignalStudio-release-5d3305c4b822\iteration-log.md` | 305.5 KB | 2026-12-10 17:53 | 2026-12-09 Огибающая |
| SignalStudio-release-ee7a0ebecacf | `D:\works\OburecGH\Lazarus\SignalStudio-release-ee7a0ebecacf\iteration-log.md` | 305.5 KB | 2026-12-10 17:50 | 2026-12-09 Огибающая |
| RecorderLnx | `D:\works\OburecGH\Lazarus\RecorderLnx\cach\notes_last_state.md` | 333.6 KB | 2026-12-01 17:35 | 2026-12-01 редактор мнемосхем и установщик 0.1.222 |
| portable-20261125 | `D:\works\OburecGH\installer\SignalStudio\portable-20261125\iteration-log.md` | 243 KB | 2026-11-25 14:38 | 2026-11-24 открытие проекта и инструмент корреляции |
| RecorderCoordinator | `D:\works\OburecGH\Lazarus\RecorderCoordinator\iteration-log.md` | 106.2 KB | 2026-11-17 19:42 | 2026-11-17 RCPanel: зависание и сохранение событий |
| OGlChartLaz | `D:\works\OburecGH\Lazarus\OGlChartLaz\cach\notes_last_state.md` | 2.7 KB | 2026-11-13 17:05 | 2026-11-13 курсор поверх выбранной линии |
| OburecGH | `D:\works\OburecGH\iteration-log.md` | 39.5 KB | 2026-11-11 11:17 | 2026-11-11 Очистка вспомогательных файлов Codex |
| 267 | `D:\works\AGrav\20_Проекты\ТКП\267\iteration-log.md` | 2.8 KB | 2026-11-13 18:51 | 2026-11-03 эскиз измерительной системы и предварительный перечень |
| RecorderLnx | `D:\works\OburecGH\Lazarus\RecorderLnx\iteration-log.md` | 64.3 KB | 2026-11-06 15:29 | 2026-11-02 LinuxSetupManager: роли NTP, состояние и UTF-8 |
| MemoryDB | `D:\works\AGrav\20_Проекты\MemoryDB\cach\notes_last_state.md` | 11.6 KB | 2026-11-02 14:12 | 2026-11-02 исследование объединения MemoryDB и ECC Memory Vault |
| Python_Excel | `D:\works\AGrav\00_Система\Инструменты\Python_Excel\cach\plan.md` | 4.5 KB | 2026-10-28 11:41 | 2026-10-28 повторный запуск и запись в оригинал |
| Win | `D:\works\OburecGH\installer\RecorderLnx\Win\iteration-log.md` | 13.5 KB | 2026-10-22 12:39 | 2026-10-22 свежая Windows-сборка 0.1.190 на MIC-315 |
| RecorderHostAgent | `D:\works\OburecGH\Lazarus\RecorderHostAgent\iteration-log.md` | 15.7 KB | 2026-10-22 12:53 | 2026-10-22 агент больше не умирает; выключение на MIC-315 не включал |
| 496 | `D:\works\AGrav\20_Проекты\ТКП\496\iteration-log.md` | 1.4 KB | 2026-11-13 18:51 | 2026-10-16 Таблица сигналов по ТЗ |
| 514 | `D:\works\AGrav\20_Проекты\ТКП\514\iteration-log.md` | 1.3 KB | 2026-10-19 16:33 | 2026-10-16 Каналы, требования и вопросы по ТЗ |
| OburecGH | `D:\works\OburecGH\cach\notes_last_state.md` | 21.1 KB | 2026-10-16 21:33 | 2026-10-16 Аннотации AKA и сравнение с оригиналом |
| plgControlCyclogram | `D:\works\OburecGH\recorder\plgControlCyclogram\iteration-log.md` | 3.7 KB | 2026-10-15 15:07 | 2026-10-15 Debug без оптимизации |
| RecorderLnx | `D:\works\OburecGH\Lazarus\RecorderLnx\cach\plan.md` | 223.2 KB | 2026-12-01 17:06 | 2026-10-14 абсолютный drag камеры по цветным осям |
| linux | `D:\works\OburecGH\installer\RecorderLnx\linux\iteration-log.md` | 39.6 KB | 2026-10-09 20:23 | 2026-10-09 автопорция MIC-185 установлена на KIP-3 |
| DriverContractsV2 | `D:\works\OburecGH\Lazarus\Tests\RecorderTests\DriverContractsV2\iteration-log.md` | 3.1 KB | 2026-10-07 15:21 | 2026-10-07 additive hardware-driver v2 contracts |
| plgCalibratorPascal | `D:\works\OburecGH\recorder\plgCalibratorPascal\cach\notes_last_state.md` | 2.3 KB | 2026-10-07 16:58 | 2026-10-07 проверен сбор данных в режиме поверки |
| 3d | `D:\works\OburecGH\3d\cach\notes_last_state.md` | 1.2 KB | 2026-10-01 17:53 | 2026-10-01 ошибка SetImages при размещении cBaseGlComponent |
| linux | `D:\works\OburecGH\installer\RecorderLnx\firebird\linux\iteration-log.md` | 2 KB | 2026-09-11 18:06 | 2026-09-11 установка запускается за один клик |
| Настройка WOL | `D:\works\OburecGH\installer\RecorderLnx\Настройка WOL\iteration-log.md` | 1 KB | 2026-09-11 17:35 | 2026-09-11 массовая настройка WOL |
| калькулятор | `D:\works\clients\тензо\инфа по тензо\калькулятор\iteration-log.md` | 5.4 KB | 2026-07-31 11:01 | 2026-07-31 добавлена колонка напряжения sigma в v01 |
| MemoryDB | `D:\works\AGrav\20_Проекты\MemoryDB\cach\plan.md` | 2.4 KB | 2026-06-09 14:53 |  |
| chart_lzr | `D:\works\OburecGH\.dsh-work\signalstudio-linux-extended2-20261118\SignalStudio\docs\SharedUtils\components\chart_lzr\cach\plan.md` | 0.9 KB | 2026-06-01 09:51 |  |
| chart_lzr | `D:\works\OburecGH\.dsh-work\signalstudio-linux-extended-20261118\SignalStudio\docs\SharedUtils\components\chart_lzr\cach\plan.md` | 0.9 KB | 2026-06-01 09:51 |  |
| OpenGLChartLazarus | `D:\works\AGrav\20_Проекты\Разработка_Delphi\OpenGLChartLazarus\cach\plan.md` | 4 KB | 2026-05-27 11:27 |  |
| chart_lzr | `D:\works\OburecGH\.dsh-work\signalstudio-release-20261117\SignalStudio\docs\SharedUtils\components\chart_lzr\cach\plan.md` | 0.9 KB | 2026-06-01 09:51 |  |
| chart_lzr | `D:\works\OburecGH\.dsh-work\signalstudio-3d-linux\snapshot-final\SignalStudio\docs\SharedUtils\components\chart_lzr\cach\plan.md` | 0.9 KB | 2026-06-01 09:51 |  |
| 002_trylEnu | `D:\works\OburecGH\wp\bu\002_trylEnu\cach\plan.md` | 1.1 KB | 2026-04-17 11:27 |  |
| chart_lzr | `D:\works\OburecGH\.dsh-work\signalstudio-3d-linux\snapshot\SignalStudio\docs\SharedUtils\components\chart_lzr\cach\plan.md` | 0.9 KB | 2026-06-01 09:51 |  |
| chart_lzr | `D:\works\OburecGH\.dsh-work\page3d-ui-check\SignalStudio\docs\SharedUtils\components\chart_lzr\cach\plan.md` | 0.9 KB | 2026-06-01 09:51 |  |
| plgCalibratorPascal | `D:\works\OburecGH\recorder\plgCalibratorPascal\cach\plan.md` | 0.7 KB | 2026-07-02 18:35 |  |
| YandexVideoAdCleaner | `D:\works\AGrav\20_Проекты\YandexVideoAdCleaner\cach\plan.md` | 0.4 KB | 2026-08-10 09:59 |  |
| ALF | `D:\works\AGrav\20_Проекты\ALF\cach\plan.md` | 1.5 KB | 2026-05-26 09:36 |  |
| chart_lzr | `D:\works\OburecGH\Lazarus\SignalStudio-release-ee7a0ebecacf\docs\SharedUtils\components\chart_lzr\cach\plan.md` | 0.9 KB | 2026-12-10 17:50 |  |
| chart_lzr | `D:\works\OburecGH\installer\SignalStudio\portable-20261125\docs\SharedUtils\components\chart_lzr\cach\plan.md` | 0.9 KB | 2026-11-25 14:38 |  |
| OburecGH | `D:\works\OburecGH\cach\plan.md` | 7.3 KB | 2026-10-09 15:07 |  |
| chart_lzr | `D:\works\OburecGH\Lazarus\SignalStudio-release-bfd808e7dc2b\docs\SharedUtils\components\chart_lzr\cach\plan.md` | 0.9 KB | 2026-12-10 18:29 |  |
| chart_lzr | `D:\works\OburecGH\Lazarus\SignalStudio-release-5d3305c4b822\docs\SharedUtils\components\chart_lzr\cach\plan.md` | 0.9 KB | 2026-12-10 17:53 |  |
| chart_lzr | `D:\works\OburecGH\Lazarus\SignalStudio-release-1fd23f929c28\docs\SharedUtils\components\chart_lzr\cach\plan.md` | 0.9 KB | 2026-12-10 17:52 |  |
| chart_lzr | `D:\works\OburecGH\Lazarus\SignalStudio\docs\SharedUtils\components\chart_lzr\cach\plan.md` | 0.9 KB | 2026-06-01 09:51 |  |
| chart_lzr | `D:\works\OburecGH\installer\SignalStudio\build-20261117\Lazarus\SignalStudio\docs\SharedUtils\components\chart_lzr\cach\plan.md` | 0.9 KB | 2026-06-01 09:51 |  |
| chart_lzr | `D:\works\OburecGH\Lazarus\SharedUtils\components\chart_lzr\cach\plan.md` | 0.9 KB | 2026-06-01 09:51 |  |
| AGrav | `D:\works\AGrav\cach\plan.md` | 1.9 KB | 2026-08-10 09:59 |  |
| chart_lzr | `D:\works\OburecGH\installer\SignalStudio\build-20261117-mera\Lazarus\SignalStudio\docs\SharedUtils\components\chart_lzr\cach\plan.md` | 0.9 KB | 2026-06-01 09:51 |  |
| chart_lzr | `D:\works\OburecGH\installer\SignalStudio\build-20261118-0131\docs\SharedUtils\components\chart_lzr\cach\plan.md` | 0.9 KB | 2026-06-01 09:51 |  |
| chart_lzr | `D:\works\OburecGH\installer\SignalStudio\build-20261118-current\docs\SharedUtils\components\chart_lzr\cach\plan.md` | 0.9 KB | 2026-06-01 09:51 |  |
| chart_lzr | `D:\works\OburecGH\installer\SignalStudio\build-20261123-embedded\docs\SharedUtils\components\chart_lzr\cach\plan.md` | 0.9 KB | 2026-06-01 09:51 |  |
| OGlChartLaz | `D:\works\OburecGH\Lazarus\OGlChartLaz\cach\plan.md` | 3.2 KB | 2026-06-08 10:02 |  |
| ClearBladeDB | `D:\works\OburecGH\Lazarus\Tests\ClearBladeDB\cach\plan.md` | 1.2 KB | 2026-07-22 17:08 |  |
| chart_lzr | `D:\works\OburecGH\installer\SignalStudio\linux-build-snapshot\docs\SharedUtils\components\chart_lzr\cach\plan.md` | 0.9 KB | 2026-06-01 09:51 |  |

## Замечания

### no-memory-project (9)

- **SignalStudio** — no fact tagged project:SignalStudio or matching project_context
- **SignalStudio-release-bfd808e7dc2b** — no fact tagged project:SignalStudio-release-bfd808e7dc2b or matching project_context
- **SignalStudio-release-1fd23f929c28** — no fact tagged project:SignalStudio-release-1fd23f929c28 or matching project_context
- **SignalStudio-release-5d3305c4b822** — no fact tagged project:SignalStudio-release-5d3305c4b822 or matching project_context
- **SignalStudio-release-ee7a0ebecacf** — no fact tagged project:SignalStudio-release-ee7a0ebecacf or matching project_context
- **portable-20261125** — no fact tagged project:portable-20261125 or matching project_context
- **OGlChartLaz** — no fact tagged project:OGlChartLaz or matching project_context
- **267** — no fact tagged project:267 or matching project_context
- **Python_Excel** — no fact tagged project:Python_Excel or matching project_context

### oversized-state (1)

- **RecorderLnx** — D:\works\OburecGH\Lazarus\RecorderLnx\cach\notes_last_state.md is 333.6 KB - archive, not a short state

### stale-journal (21)

- **portable-20261125** — D:\works\OburecGH\installer\SignalStudio\portable-20261125\iteration-log.md (modified 2026-11-25 14:38, age 18.9 d)
- **RecorderCoordinator** — D:\works\OburecGH\Lazarus\RecorderCoordinator\iteration-log.md (modified 2026-11-17 19:42, age 26.7 d)
- **OGlChartLaz** — D:\works\OburecGH\Lazarus\OGlChartLaz\cach\notes_last_state.md (modified 2026-11-13 17:05, age 30.8 d)
- **OburecGH** — D:\works\OburecGH\iteration-log.md (modified 2026-11-11 11:17, age 33 d)
- **267** — D:\works\AGrav\20_Проекты\ТКП\267\iteration-log.md (modified 2026-11-13 18:51, age 30.7 d)
- **RecorderLnx** — D:\works\OburecGH\Lazarus\RecorderLnx\iteration-log.md (modified 2026-11-06 15:29, age 37.9 d)
- **MemoryDB** — D:\works\AGrav\20_Проекты\MemoryDB\cach\notes_last_state.md (modified 2026-11-02 14:12, age 41.9 d)
- **Python_Excel** — D:\works\AGrav\00_Система\Инструменты\Python_Excel\cach\plan.md (modified 2026-10-28 11:41, age 47 d)
- **Win** — D:\works\OburecGH\installer\RecorderLnx\Win\iteration-log.md (modified 2026-10-22 12:39, age 53 d)
- **RecorderHostAgent** — D:\works\OburecGH\Lazarus\RecorderHostAgent\iteration-log.md (modified 2026-10-22 12:53, age 53 d)
- **496** — D:\works\AGrav\20_Проекты\ТКП\496\iteration-log.md (modified 2026-11-13 18:51, age 30.7 d)
- **514** — D:\works\AGrav\20_Проекты\ТКП\514\iteration-log.md (modified 2026-10-19 16:33, age 55.8 d)
- **OburecGH** — D:\works\OburecGH\cach\notes_last_state.md (modified 2026-10-16 21:33, age 58.6 d)
- **plgControlCyclogram** — D:\works\OburecGH\recorder\plgControlCyclogram\iteration-log.md (modified 2026-10-15 15:07, age 59.9 d)
- **linux** — D:\works\OburecGH\installer\RecorderLnx\linux\iteration-log.md (modified 2026-10-09 20:23, age 65.7 d)
- **DriverContractsV2** — D:\works\OburecGH\Lazarus\Tests\RecorderTests\DriverContractsV2\iteration-log.md (modified 2026-10-07 15:21, age 67.9 d)
- **plgCalibratorPascal** — D:\works\OburecGH\recorder\plgCalibratorPascal\cach\notes_last_state.md (modified 2026-10-07 16:58, age 67.8 d)
- **3d** — D:\works\OburecGH\3d\cach\notes_last_state.md (modified 2026-10-01 17:53, age 73.8 d)
- **linux** — D:\works\OburecGH\installer\RecorderLnx\firebird\linux\iteration-log.md (modified 2026-09-11 18:06, age 93.8 d)
- **Настройка WOL** — D:\works\OburecGH\installer\RecorderLnx\Настройка WOL\iteration-log.md (modified 2026-09-11 17:35, age 93.8 d)
- **калькулятор** — D:\works\clients\тензо\инфа по тензо\калькулятор\iteration-log.md (modified 2026-07-31 11:01, age 136.1 d)

### stale-layer (2)

- **Глобальный_индекс_работ.md** — newest journal entry 2026-12-14 is newer than 2026-11-13
- **История_изменений.md** — newest journal entry 2026-12-14 is newer than 2026-11-13

### unreferenced-project (5)

- **SignalStudio-release-bfd808e7dc2b** — D:\works\OburecGH\Lazarus\SignalStudio-release-bfd808e7dc2b\iteration-log.md
- **SignalStudio-release-1fd23f929c28** — D:\works\OburecGH\Lazarus\SignalStudio-release-1fd23f929c28\iteration-log.md
- **SignalStudio-release-5d3305c4b822** — D:\works\OburecGH\Lazarus\SignalStudio-release-5d3305c4b822\iteration-log.md
- **SignalStudio-release-ee7a0ebecacf** — D:\works\OburecGH\Lazarus\SignalStudio-release-ee7a0ebecacf\iteration-log.md
- **portable-20261125** — D:\works\OburecGH\installer\SignalStudio\portable-20261125\iteration-log.md

## Связи отчёта с источниками

- [Глобальный индекс](../../../00_%D0%A1%D0%B8%D1%81%D1%82%D0%B5%D0%BC%D0%B0/%D0%93%D0%BB%D0%BE%D0%B1%D0%B0%D0%BB%D1%8C%D0%BD%D1%8B%D0%B9_%D0%B8%D0%BD%D0%B4%D0%B5%D0%BA%D1%81_%D1%80%D0%B0%D0%B1%D0%BE%D1%82.md)
- [История AGrav](../../../90_%D0%90%D1%80%D1%85%D0%B8%D0%B2/%D0%98%D1%81%D1%82%D0%BE%D1%80%D0%B8%D1%8F_%D0%B8%D0%B7%D0%BC%D0%B5%D0%BD%D0%B5%D0%BD%D0%B8%D0%B9.md)
