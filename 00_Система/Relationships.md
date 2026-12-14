---
memory_id: fd37c996-cdf3-459a-abb4-1dd98d94834e
hash: ba3be27476ff7c0a784073b33fef835e
last_indexed: '2026-10-13T13:02:59.880889'
---
# Граф Знаний и Связей (Relationships)

Данный файл служит "картой памяти" репозитория AGrav, отслеживая зависимости между проектами, устройствами и методологиями.

## Легенда
- **Depends On** (-->): Компонент требует наличия другого для работы.
- **Implements** (--|>): Реализация абстрактной методики.
- **References** (-.-): Информационная связь.

## Карта Проектов и Систем

```mermaid
graph TD
    subgraph "10_Работа / Оборудование"
        StaticHydroHall["анализ_статзала_гидронагружатели.md"]
        SensorsCalc["Расчеты тензодатчиков.md"]
        ControlValveBook["Control_Valve_Handbook_RU.md"]
    end

    subgraph "10_Работа / Окружение"
        WorkRouting["Windows_маршрутизация_две_сети.md"]
        WorkProxy["Настройка_Proxy.md"]
    end

    subgraph "10_Работа / Программирование"
        RLM["Recursive_Language_Models.md"]
        LearnFixes["learn-from-fixes/SKILL.md"]
        RuntimeProg["runtime-programming/SKILL.md"]
        ErrorInvestigation["error-investigation/SKILL.md"]
        DeviceLifecycle["device-lifecycle-programming/SKILL.md"]
    end

    subgraph "00_Система"
        MainIndex["Оглавление.md"]
        Skills["Скиллы_ИИ.md"]
        RelMap["Relationships.md"]
        CodeStd["Код_Стандарты.md"]
        LocTool["Локализация_dxgettext.md"]
    end

    subgraph "15_Дом / Сети"
        Infrastructure["20_Инфраструктура_и_Серверы"]
        Devices["30_Устройства_и_Клиенты"]
        NodeTemp["Шаблон_Настройки_Узла.md"]
        Hiplet["Hiplet_138.124.85.38.md"]
        BypassWiki["40_Энциклопедия_Обхода"]
    end

    subgraph "20_Проекты"
        SQLSensors["SQLSensorsDB"]
        Bridge["Future API Bridge"]
        OglChart["OpenGLChartLazarus"]
        RecorderLnx["RecorderLnx"]
        RecorderMdb["RecorderLnx Mdb context"]
        RecorderSqlDb["RecorderLnx SQLdb"]
        RecorderMx248["RecorderLnx PXI MX-248 bridge"]
        OneCut["OneCut / Один разрез"]
        LlmWorkplace["Рабочее место с LLM-агентами"]
        LegacyRecorder["Windows Recorder interfaces"]
        LegacyCChart["Delphi cChart"]
        LazarusFPC["Lazarus/FPC"]
    end

    %% Связи
    RelMap -.-> MainIndex
    Skills -.-> RelMap
    Skills --> CodeStd
    Skills -.-> RLM
    Skills -.-> LearnFixes
    Skills -.-> RuntimeProg
    Skills -.-> ErrorInvestigation
    Skills -.-> DeviceLifecycle
    StaticHydroHall -.-> SensorsCalc
    StaticHydroHall -.-> ControlValveBook
    WorkRouting -.-> WorkProxy
    
    Infrastructure --> NodeTemp
    NodeTemp -.-> Hiplet
    
    SQLSensors -.-> Bridge
    Bridge -.-> Infrastructure
    OglChart -.-> LegacyCChart
    OglChart --> LazarusFPC
    RecorderLnx --> LazarusFPC
    RecorderLnx -.-> LegacyRecorder
    RecorderMdb --> RecorderSqlDb
    RecorderLnx --> RecorderMdb
    RecorderLnx --> RecorderMx248
    RecorderMx248 --> LegacyRecorder
    RecorderMdb -.-> LegacyRecorder
    OneCut -.-> CodeStd
    LlmWorkplace -.-> Skills
    LlmWorkplace -.-> CodeStd
    OglChart --> CodeStd
    
    BypassWiki -.-> Devices
    BypassWiki -.-> Infrastructure
```

## Реестр Зависимостей (Log)

| Откуда                        | Куда                       | Тип связи        | Описание                                                                                                                          |
| :---------------------------- | :------------------------- | :--------------- | :-------------------------------------------------------------------------------------------------------------------------------- |
| `Скиллы_ИИ.md`                | профильные skills          | Routes To        | Маршрутизатор выбирает основной skill по риску задачи и не пересказывает его правила.                                             |
| `20_Инфраструктура_и_Серверы` | `Шаблон_Настройки_Узла.md` | Implements       | Вся инфраструктура теперь строится по единому шаблону.                                                                            |
| `SQLSensorsDB`                | `15_Дом/Инфраструктура`    | Potential Bridge | Планируемая связь для передачи данных с домашних датчиков в БД.                                                                   |
| `OpenGLChartLazarus`          | `Delphi cChart`            | References       | Новый Lazarus/FPC-компонент проектируется по мотивам существующего Delphi-компонента из `sharedUtils/компоненты/chart_dpk/chart`. |
| `OpenGLChartLazarus`          | `Lazarus/FPC`              | Depends On       | Целевая среда разработки и компиляции кроссплатформенного компонента.                                                             |
| `40_Энциклопедия_Обхода`      | `15_Дом/Сети`              | Knowledge Source | Синтезированный справочник по методам обхода DPI.                                                                                 |
| `RecorderLnx` | `Lazarus/FPC` / `Windows Recorder interfaces` | Depends On / References | Новый Linux Recorder на Lazarus/FPC проектируется на основе функционального анализа интерфейсов Windows Recorder без прямого переноса COM-зависимости. |
| `RecorderLnx Mdb context` | `RecorderLnx SQLdb` / `Windows Recorder MBaseControl` | Depends On / References | Контекст изделия и испытания реализован отдельным модулем `Mdb` поверх общей SQLdb; в очередь записи передаются неизменяемые UUID изделия и испытания. |
| `RecorderLnx PXI MX-248 bridge` | `Windows Recorder DevAPI/MICPXI/mx224v14` | Depends On / Wraps | Win64 RecorderLnx использует отдельный x86 bridge; vendor handles и DLL не входят в процесс RecorderLnx. Канонический контракт: `Device/PXI/MX248/Docs/README.md`. |
| `OneCut / Один разрез` | `20_Проекты/Игры/OneCut` | Knowledge Project | Концепт ПК-игры про самурайские дуэли: смертельные повреждения, концентрация вместо здоровья, броня как фактор исхода удара и жестовая реакция игрока. |
| `Локализация_dxgettext.md`    | `Разработка_Delphi`        | References       | Инструмент для локализации проектов на Delphi.                                                                                    |
| `анализ_статзала_гидронагружатели.md` | `Расчеты тензодатчиков.md` / `Control_Valve_Handbook_RU.md` | References | Рабочий анализ статзала опирается на измерение силы, гидроклапаны и датчики. |
| `Recursive_Language_Models.md` | `Скиллы_ИИ.md`            | References       | Архитектурная методология ИИ-агентов для интерактивной работы со сверхдлинным контекстом. |
| `learn-from-fixes/SKILL.md` | `Скиллы_ИИ.md` | Implements | Превращает подтверждённые исправления в системные или проектные правила предотвращения регрессий. |
| `Рабочее место с LLM-агентами` | `Скиллы_ИИ.md` / `Код_Стандарты.md` | References | Ревизия границ инструкций и заготовка презентации по агентной среде разработки. |

---
*Документ обновляется ИИ при каждом значимом изменении архитектуры или добавлении новых узлов.*

## Связанные материалы

- [Системное оглавление](%D0%9E%D0%B3%D0%BB%D0%B0%D0%B2%D0%BB%D0%B5%D0%BD%D0%B8%D0%B5.md)
- [Физическая иерархия каталогов (отдельный граф)](../%D0%9D%D0%B0%D0%B2%D0%B8%D0%B3%D0%B0%D1%86%D0%B8%D1%8F_%D0%BA%D0%B0%D1%82%D0%B0%D0%BB%D0%BE%D0%B3%D0%BE%D0%B2/AGrav%20%E2%80%94%20%D0%BA%D0%B0%D1%82%D0%B0%D0%BB%D0%BE%D0%B3.md)
- [Маршрутизатор навыков](%D0%A1%D0%BA%D0%B8%D0%BB%D0%BB%D1%8B_%D0%98%D0%98.md)
- [Стандарты кода](%D0%9A%D0%BE%D0%B4_%D0%A1%D1%82%D0%B0%D0%BD%D0%B4%D0%B0%D1%80%D1%82%D1%8B.md)
- [Рабочее место LLM](%D0%98%D0%BD%D1%81%D1%82%D1%80%D1%83%D0%BC%D0%B5%D0%BD%D1%82%D1%8B/%D0%A0%D0%B0%D0%B1%D0%BE%D1%87%D0%B5%D0%B5_%D0%BC%D0%B5%D1%81%D1%82%D0%BE_LLM.md)
- [MemoryDB — архитектура](../20_%D0%9F%D1%80%D0%BE%D0%B5%D0%BA%D1%82%D1%8B/MemoryDB/docs/architecture.md)
- [Индексатор заметок](%D0%98%D0%BD%D1%81%D1%82%D1%80%D1%83%D0%BC%D0%B5%D0%BD%D1%82%D1%8B/%D0%98%D0%BD%D0%B4%D0%B5%D0%BA%D1%81%D0%B0%D1%82%D0%BE%D1%80_%D0%91%D0%97.md)
- [Проект настройки рабочего места](../20_%D0%9F%D1%80%D0%BE%D0%B5%D0%BA%D1%82%D1%8B/%D0%9D%D0%B0%D1%81%D1%82%D1%80%D0%BE%D0%B9%D0%BA%D0%B0_%D1%80%D0%B0%D0%B1%D0%BE%D1%87%D0%B5%D0%B3%D0%BE_%D0%BC%D0%B5%D1%81%D1%82%D0%B0_LLM_%D0%B0%D0%B3%D0%B5%D0%BD%D1%82%D0%BE%D0%B2/README.md)
- [SQLSensorsDB](../20_%D0%9F%D1%80%D0%BE%D0%B5%D0%BA%D1%82%D1%8B/SQLSensorsDB/Summary.md)
- [OpenGLChartLazarus](../20_%D0%9F%D1%80%D0%BE%D0%B5%D0%BA%D1%82%D1%8B/%D0%A0%D0%B0%D0%B7%D1%80%D0%B0%D0%B1%D0%BE%D1%82%D0%BA%D0%B0_Delphi/OpenGLChartLazarus/Summary.md)
- [RecorderLnx](../20_%D0%9F%D1%80%D0%BE%D0%B5%D0%BA%D1%82%D1%8B/%D0%A0%D0%B0%D0%B7%D1%80%D0%B0%D0%B1%D0%BE%D1%82%D0%BA%D0%B0_Delphi/Lazarus/RecorderLnx/Summary.md)
- [OneCut](../20_%D0%9F%D1%80%D0%BE%D0%B5%D0%BA%D1%82%D1%8B/%D0%98%D0%B3%D1%80%D1%8B/OneCut/Summary.md)
- [RLM](../10_%D0%A0%D0%B0%D0%B1%D0%BE%D1%82%D0%B0/%D0%9F%D1%80%D0%BE%D0%B3%D1%80%D0%B0%D0%BC%D0%BC%D0%B8%D1%80%D0%BE%D0%B2%D0%B0%D0%BD%D0%B8%D0%B5/%D0%9C%D0%B5%D1%82%D0%BE%D0%B4%D0%BE%D0%BB%D0%BE%D0%B3%D0%B8%D0%B8/Recursive_Language_Models.md)

## Измерительные модули и датчики

- [MR-114.md](../10_%D0%A0%D0%B0%D0%B1%D0%BE%D1%82%D0%B0/%D0%9E%D0%B1%D0%BE%D1%80%D1%83%D0%B4%D0%BE%D0%B2%D0%B0%D0%BD%D0%B8%D0%B5/%D0%98%D0%B7%D0%BC%D0%B5%D1%80%D0%B8%D1%82%D0%B5%D0%BB%D1%8C%D0%BD%D0%BE%D0%B5/Mera/MR-114.md)
- [MS-340.md](../10_%D0%A0%D0%B0%D0%B1%D0%BE%D1%82%D0%B0/%D0%9E%D0%B1%D0%BE%D1%80%D1%83%D0%B4%D0%BE%D0%B2%D0%B0%D0%BD%D0%B8%D0%B5/%D0%98%D0%B7%D0%BC%D0%B5%D1%80%D0%B8%D1%82%D0%B5%D0%BB%D1%8C%D0%BD%D0%BE%D0%B5/Mera/MS-340.md)
- [Полужёсткий диск AF01.md](../10_%D0%A0%D0%B0%D0%B1%D0%BE%D1%82%D0%B0/%D0%9E%D0%B1%D0%BE%D1%80%D1%83%D0%B4%D0%BE%D0%B2%D0%B0%D0%BD%D0%B8%D0%B5/%D0%94%D0%B0%D1%82%D1%87%D0%B8%D0%BA%D0%B8/GlobalTest/Notes/%D0%B4%D0%B0%D1%82%D1%87%D0%B8%D0%BA%D0%B8/GlobalTest_Sensors/%D0%9F%D0%BE%D0%BB%D1%83%D0%B6%D1%91%D1%81%D1%82%D0%BA%D0%B8%D0%B9%20%D0%B4%D0%B8%D1%81%D0%BA/%D0%9F%D0%BE%D0%BB%D1%83%D0%B6%D1%91%D1%81%D1%82%D0%BA%D0%B8%D0%B9%20%D0%B4%D0%B8%D1%81%D0%BA%20AF01.md)
- [Неполная карточка AV02-03-0-04.md](../10_%D0%A0%D0%B0%D0%B1%D0%BE%D1%82%D0%B0/%D0%9E%D0%B1%D0%BE%D1%80%D1%83%D0%B4%D0%BE%D0%B2%D0%B0%D0%BD%D0%B8%D0%B5/%D0%94%D0%B0%D1%82%D1%87%D0%B8%D0%BA%D0%B8/GlobalTest/Notes/%D0%B4%D0%B0%D1%82%D1%87%D0%B8%D0%BA%D0%B8/GlobalTest_Sensors/%D0%9F%D1%80%D0%B5%D0%BE%D0%B1%D1%80%D0%B0%D0%B7%D0%BE%D0%B2%D0%B0%D1%82%D0%B5%D0%BB%D1%8C%20%D0%B2%D0%B8%D0%B1%D1%80%D0%BE%D1%81%D0%BA%D0%BE%D1%80%D0%BE%D1%81%D1%82%D0%B8/%D0%A1%20%D1%82%D0%BE%D0%BA%D0%BE%D0%B2%D1%8B%D0%BC%20%D0%B2%D1%8B%D1%85%D0%BE%D0%B4%D0%BE%D0%BC/%D0%9D%D0%B5%D0%BF%D0%BE%D0%BB%D0%BD%D0%B0%D1%8F%20%D0%BA%D0%B0%D1%80%D1%82%D0%BE%D1%87%D0%BA%D0%B0%20AV02-03-0-04.md)
