---
memory_id: febddaf4-b09b-4b2a-ae32-1ff4ebf4912e
hash: 460ca5669c6f8edd61856f158bd16bff
last_indexed: '2026-10-13T13:06:51.920602'
---
# RecorderLnx

RecorderLnx — проект нативного Windows/Linux-приложения на Lazarus/FPC для сбора, отображения, записи и обработки данных от различных измерительных систем.

Проект создаётся как системная переработка идей Windows Recorder без прямой зависимости от COM и неподконтрольных бинарных компонентов. Базовый источник анализа существующего функционала: `D:\works\OburecGH\recorder\SharedRUnits\interfaces`.

**Документы перенесены в папку проекта чтоб не вести паралельно 2 сущности!!!**
"d:\works\OburecGH\Lazarus\RecorderLnx\Docs\Из AGrav\.." 

## PXI MX-248

Каноническая документация драйвера, карта исходного Recorder и контракт
Windows x86 DevAPI bridge находятся в
`D:\works\OburecGH\Lazarus\RecorderLnx\Device\PXI\MX248\Docs\README.md`.
Подробности намеренно не дублируются в AGrav. Текущий статус: typed core и
installer contract готовы; production bridge/runtime и аппаратная приёмка ещё
не завершены.
