import fs from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';
import {FileBlob, PresentationFile} from '@oai/artifact-tool';
const root = path.resolve(import.meta.dirname, '..');
const build = path.join(root, '.build-v3');
const skill = 'C:/Users/User/.codex/plugins/cache/openai-primary-runtime/presentations/26.1011.11113/skills/presentations';
await fs.mkdir(build,{recursive:true});
const deck = await PresentationFile.importPptx(await FileBlob.load(path.join(root,'output/LLM_workplace_Agrav_draft_v2.pptx')));
const font = 'Arial';
function text(s,t,x,y,w,h,size=26,color='#172033',bold=false){
 const b=s.shapes.add({geometry:'textbox',position:{left:x,top:y,width:w,height:h},fill:'none',line:{fill:'none',width:0}});
 b.text=t;b.text.style={typeface:font,fontSize:size,color,bold,verticalAlignment:'middle'};return b;
}
function slide(title,rows,note){
 const s=deck.slides.add();s.background.fill='#F7F6F2';
 s.shapes.add({geometry:'rect',position:{left:0,top:0,width:18,height:720},fill:'#3568D4',line:{fill:'none',width:0}});
 text(s,title,62,38,1080,64,34,'#172033',true);
 text(s,String(deck.slides.items.length).padStart(2,'0'),1160,48,60,34,16,'#667085');
 rows.forEach((r,i)=>{const y=145+i*110;text(s,r[0],78,y,310,70,25,'#3568D4',true);text(s,r[1],410,y,785,82,25);});
 s.speakerNotes.text=note;return s;
}
slide('MemoryDB: память между чатами',[
 ['Факты и решения','Агент сохраняет подтверждённые правила и ищет их по смыслу.'],
 ['Заметки и исходники','Индекс Markdown и read-only кода помогает найти нужный файл.'],
 ['Локальный MCP','Python-сервер, Qdrant и embeddings работают на вашем ПК.'],
 ['Проверка источника','Результат поиска содержит путь и строки. Агент открывает первоисточник.']
],'Источник: приложения комплекта, memorydb/src/main.py, database.py, vault_indexer.py. Первый запуск скачивает модель embeddings. Личные данные исходного рабочего места в архив не входят.');
slide('RLM: работа с длинным контекстом',[
 ['1. Вопрос','Разбить исследование на узкие проверяемые подзадачи.'],
 ['2. Поиск','Найти область через MemoryDB, затем проверить символы через rg.'],
 ['3. Доказательство','Прочитать нужные строки, записать факты и отвергнутые гипотезы.'],
 ['4. Новый цикл','Уточнить вопрос, продолжить поиск и сверить результат с целью.']
],'Источник: skills/rlm-search/SKILL.md. Здесь RLM обозначает рабочий цикл управления контекстом. Skill использует инструменты доступного харнесса; отдельная RLM-модель не требуется.');
slide('Команда Погонялы',[
 ['Погоняла','Проверяет исходную цель и требует доказательства готовности.'],
 ['Тыжпрограммист','Проверяет код, архитектуру, тесты и обработку ошибок.'],
 ['МамкинДизайнер','Проверяет целостность интерфейса, layout и масштабирование.'],
 ['ЛениваяЖопа','Ищет повторяемую ручную работу и проверяет установку и эксплуатацию.']
],'Источник: skills/dreamteam/SKILL.md и pogonyala/SKILL.md. Основной агент интегрирует исправления. Аудиторы работают read-only. Для настоящей параллельной команды харнесс должен поддерживать субагентов. Вызов: «Используй dreamteam, доведи задачу до проверенного результата».');
slide('Архив рабочего места',[
 ['24 skills','RLM, MemoryDB, lifecycle, runtime, команда и проектные правила.'],
 ['MemoryDB','Исходники сервера, зависимости, установка и MCP smoke-test.'],
 ['Шаблоны','AGENTS.md и конфигурация MCP с путями целевого компьютера.'],
 ['Инструкции','Пошаговая установка и Промт_установка для другого LLM-харнесса.']
],'Архив: output/llm-workplace-kit.zip. Обязательные приложения: Codex или иной LLM-харнесс, Python, PowerShell. Подписка/учётная запись, private repositories и личный vault настраиваются отдельно.');
slide('Установка на другом ПК: шаги 1–3',[
 ['1. Подготовка','Установить LLM-харнесс, Python и PowerShell. Выбрать папку рабочего места.'],
 ['2. Распаковка','Распаковать llm-workplace-kit.zip. Открыть README и Промт_установка.'],
 ['3. Установка','Запустить scripts/install.ps1 с InstallRoot и путём каталога skills.'],
 ['Другой харнесс','Передать Промт_установка агенту. Он адаптирует skills и MCP к своей среде.']
],'Подробные параметры и команды находятся в Пошаговая_установка.md. TargetCodexHome предназначен для Codex. Для других харнессов промт требует обнаружить их документированный формат навыков и MCP, а не писать Codex-конфиг вслепую.');
slide('Установка на другом ПК: шаги 4–6',[
 ['4. Подключение MCP','Применить созданный конфиг local_memory_db и перезапустить харнесс.'],
 ['5. Полный тест','Проверить initialize, список инструментов, запись и поиск тестового факта.'],
 ['6. Проверка агента','Открыть проект, найти установленный skill и выполнить пробную задачу.'],
 ['Повторная установка','Повторить install и verify. Существующая память должна сохраниться.']
],'Проверка MCP выполняется в отдельной тестовой базе. Реальный запуск харнесса проверяется после его перезапуска. Инструкция перечисляет диагностические действия и критерии готовности.');
for(let i=0;i<deck.slides.items.length;i++){
 const png=await deck.export({slide:deck.slides.items[i],format:'png',scale:1});
 await fs.writeFile(path.join(build,`slide-${i+1}.png`),new Uint8Array(await png.arrayBuffer()));
}
const candidate=path.join(build,'candidate.pptx');await(await PresentationFile.exportPptx(deck)).save(candidate);
const {finalizePresentation}=await import(pathToFileURL(path.join(skill,'container_tools/artifact_tool_utils.mjs')).href);
await finalizePresentation({workspaceDir:root,candidatePath:candidate,finalPath:path.join(root,'output/LLM_workplace_Agrav_v3.pptx'),explicitTotalSlideCount:13,pythonExecutable:'C:/Users/User/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe',integrityValidatorPath:path.join(skill,'container_tools/inspect_presentation_package_integrity.py'),layoutValidatorPath:path.join(skill,'container_tools/inspect_presentation_layout_geometry.py'),layoutArgs:['--expected-slide-size-emu','12192000,6858000','--validate-heading-fit'],verifyArtifactToolImport:true,receiptPath:path.join(build,'validation.json')});
