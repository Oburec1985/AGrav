import fs from "node:fs/promises";
import path from "node:path";
import { pathToFileURL } from "node:url";
import { Presentation, PresentationFile } from "@oai/artifact-tool";

const workspaceDir = "D:/works/AGrav/20_Проекты/Настройка_рабочего_места_LLM_агентов";
const buildDir = path.join(workspaceDir, ".build");
const outputDir = path.join(workspaceDir, "output");
const skillDir = "C:/Users/User/.codex/plugins/cache/openai-primary-runtime/presentations/26.905.11957/skills/presentations";
const pythonExecutable = "C:/Users/User/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/python.exe";
const finalPath = path.join(outputDir, "LLM_workplace_Agrav_draft_v2.pptx");

await fs.mkdir(buildDir, { recursive: true });
await fs.mkdir(outputDir, { recursive: true });

const { resolvePresentationFont, finalizePresentation } = await import(
  pathToFileURL(path.join(skillDir, "container_tools/artifact_tool_utils.mjs")).href,
);
const font = resolvePresentationFont({ preferredFonts: ["Aptos", "Arial"] });
const deck = Presentation.create({ slideSize: { width: 1280, height: 720 } });

const C = {
  ink: "#172033",
  muted: "#667085",
  paper: "#F7F6F2",
  white: "#FFFFFF",
  blue: "#3568D4",
  cyan: "#39A9B8",
  coral: "#E46F51",
  gold: "#D39B33",
  paleBlue: "#E8EEF9",
  paleCyan: "#E5F3F4",
  paleCoral: "#F8E9E4",
  line: "#CBD2DD",
};

function rect(slide, x, y, w, h, fill, radius = 0) {
  return slide.shapes.add({
    geometry: radius ? "roundRect" : "rect",
    position: { left: x, top: y, width: w, height: h },
    fill,
    line: { fill: "none", width: 0 },
  });
}

function txt(slide, text, x, y, w, h, size, color = C.ink, bold = false, align = "left") {
  const box = slide.shapes.add({
    geometry: "textbox",
    position: { left: x, top: y, width: w, height: h },
    fill: "none",
    line: { fill: "none", width: 0 },
  });
  box.text = text;
  box.text.style = { typeface: font, fontSize: size, color, bold, autoFit: "shrinkText", textAlign: align, verticalAlignment: "middle" };
  return box;
}

function base(title, number) {
  const slide = deck.slides.add();
  slide.background.fill = C.paper;
  rect(slide, 0, 0, 18, 720, C.blue);
  txt(slide, title, 62, 38, 1080, 64, 34, C.ink, true);
  txt(slide, String(number).padStart(2, "0"), 1160, 48, 60, 34, 16, C.muted, true, "right");
  return slide;
}

function label(slide, text, x, y, w, fill, color = C.ink) {
  rect(slide, x, y, w, 48, fill, 14);
  txt(slide, text, x + 12, y + 3, w - 24, 42, 19, color, true, "center");
}

// 1
{
  const s = deck.slides.add();
  s.background.fill = C.ink;
  rect(s, 0, 0, 20, 720, C.coral);
  txt(s, "Рабочее место разработчика\nс LLM-агентами", 78, 124, 710, 170, 48, C.white, true);
  txt(s, "Как организовать системный промт, skills и внешнюю память без повторов", 82, 318, 650, 82, 24, "#CDD5E3");
  rect(s, 860, 126, 250, 250, C.blue, 26);
  rect(s, 920, 186, 250, 250, C.cyan, 26);
  rect(s, 980, 246, 190, 190, C.coral, 26);
  txt(s, "PROMPT", 876, 202, 150, 38, 18, C.white, true, "center");
  txt(s, "SKILL", 940, 262, 140, 38, 18, C.white, true, "center");
  txt(s, "PROJECT", 992, 328, 166, 38, 18, C.white, true, "center");
  txt(s, "AGrav · ревизия 2026", 82, 642, 330, 30, 15, "#9EABC0");
}

// 2
{
  const s = base("Четыре слоя инструкций", 2);
  const layers = [
    ["Системный промт", "Как агент работает всегда", C.paleCoral, C.coral],
    ["Маршрутизатор", "Где искать нужный способ работы", C.paleBlue, C.blue],
    ["Профильный skill", "Как выполнить определённый тип задачи", C.paleCyan, C.cyan],
    ["Правила проекта", "Что важно именно для продукта", "#F4ECD8", C.gold],
  ];
  layers.forEach((v, i) => {
    const x = 88 + i * 286;
    rect(s, x, 170, 238, 340, v[2], 20);
    rect(s, x, 170, 238, 10, v[3], 5);
    txt(s, v[0], x + 20, 216, 198, 58, 21, C.ink, true, "center");
    txt(s, v[1], x + 24, 302, 190, 92, 19, C.muted, false, "center");
    txt(s, String(i + 1), x + 80, 426, 78, 50, 32, v[3], true, "center");
  });
  txt(s, "Каждый слой отвечает на свой вопрос", 230, 566, 820, 48, 26, C.ink, true, "center");
}

// 3
{
  const s = base("Как размножается одно правило", 3);
  txt(s, "Пример до ревизии", 78, 126, 330, 40, 20, C.coral, true);
  rect(s, 80, 188, 250, 88, C.coral, 14);
  txt(s, "Не выделять память\nв RunTime", 98, 196, 214, 70, 23, C.white, true, "center");
  const docs = ["Скиллы_ИИ.md", "Код_Стандарты.md", "runtime-programming", "чеклисты и индексы"];
  docs.forEach((d, i) => {
    const y = 154 + i * 108;
    rect(s, 578, y, 460, 72, i === 2 ? C.paleCyan : C.white, 12);
    rect(s, 578, y, 9, 72, i === 2 ? C.cyan : C.line, 4);
    txt(s, d, 610, y + 8, 390, 56, 21, C.ink, i === 2);
    txt(s, "······", 390, y + 16, 140, 38, 24, C.line, true, "center");
  });
  txt(s, "Копии расходятся, и агенту приходится угадывать главный источник", 168, 610, 940, 52, 24, C.ink, true, "center");
}

// 4
{
  const s = base("Один источник каждого правила", 4);
  const items = [
    ["clear-code", "понятность и ответственность", C.blue],
    ["runtime-programming", "hot path, alloc, CPU, задержки", C.cyan],
    ["device-lifecycle", "сессия прибора и протокол", C.gold],
    ["error-investigation", "гипотезы, логи и evidence", C.coral],
  ];
  items.forEach((v, i) => {
    const y = 142 + i * 112;
    rect(s, 90, y, 370, 78, C.white, 13);
    rect(s, 90, y, 10, 78, v[2], 5);
    txt(s, v[0], 122, y + 7, 310, 30, 21, C.ink, true);
    txt(s, v[1], 122, y + 39, 310, 26, 16, C.muted);
  });
  rect(s, 610, 175, 530, 330, C.ink, 22);
  txt(s, "Полное правило", 680, 226, 390, 52, 30, C.white, true, "center");
  txt(s, "хранится у одного владельца", 680, 286, 390, 42, 22, "#CDD5E3", false, "center");
  rect(s, 742, 365, 266, 64, C.blue, 14);
  txt(s, "ссылки вместо пересказа", 757, 372, 236, 50, 20, C.white, true, "center");
  txt(s, "Совместное применение skills остаётся нормальным: области дополняют друг друга", 154, 616, 970, 42, 22, C.ink, true, "center");
}

// 5
{
  const s = base("Маршрутизация по риску задачи", 5);
  const rows = [
    ["Длинная функция, смешанные обязанности", "clear-code", C.blue],
    ["CPU, задержки, alloc, repaint", "runtime-programming", C.cyan],
    ["Connect, Configure, Start, Reset", "device-lifecycle", C.gold],
    ["Ошибка, гипотезы, временный лог", "error-investigation", C.coral],
    ["Много файлов и длинный контекст", "rlm-search", "#7A62B8"],
  ];
  rows.forEach((v, i) => {
    const y = 132 + i * 92;
    txt(s, v[0], 82, y, 510, 58, 20, C.ink, i === 0);
    txt(s, "—", 598, y, 44, 58, 24, C.line, true, "center");
    label(s, v[1], 666, y + 5, 390, v[2], C.white);
  });
  rect(s, 1080, 132, 8, 416, C.line, 4);
  txt(s, "Один основной skill\nпо главному риску", 1089, 224, 142, 150, 20, C.muted, true, "center");
  txt(s, "Дополнительный skill подключается только для независимого аспекта", 226, 622, 830, 38, 21, C.ink, true, "center");
}

// 6
{
  const s = base("Память результата", 6);
  rect(s, 86, 156, 236, 344, C.ink, 20);
  txt(s, "Задача\nи работа агента", 120, 244, 168, 110, 29, C.white, true, "center");
  const targets = [
    ["skill", "повторяемый метод", C.blue],
    ["errors/", "факты и гипотезы", C.coral],
    ["документация", "принятое решение", C.cyan],
    ["журнал", "что сделано", C.gold],
    ["Relationships", "устойчивые связи", "#7A62B8"],
  ];
  targets.forEach((v, i) => {
    const x = 388 + (i % 2) * 360;
    const y = 132 + Math.floor(i / 2) * 154;
    rect(s, x, y, 310, 112, C.white, 15);
    rect(s, x, y, 10, 112, v[2], 5);
    txt(s, v[0], x + 30, y + 14, 250, 38, 22, C.ink, true);
    txt(s, v[1], x + 30, y + 57, 250, 34, 17, C.muted);
  });
  txt(s, "Инструкция, доказательство и история имеют разные сроки жизни", 212, 622, 860, 42, 23, C.ink, true, "center");
}

// 7
{
  const s = base("Минимальная конфигурация рабочего места", 7);
  const items = [
    ["Репозиторий проекта", 72, 150],
    ["AGrav как внешняя память", 958, 150],
    ["Короткий bootstrap", 72, 292],
    ["Каталог узких skills", 958, 292],
    ["Поиск, сборка и проверки", 72, 434],
    ["Один журнал итераций", 958, 434],
  ];
  items.forEach((v, i) => {
    rect(s, v[1], v[2], 250, 76, i % 2 ? C.paleBlue : C.white, 14);
    txt(s, v[0], v[1] + 16, v[2] + 8, 218, 60, 18, C.ink, true, "center");
  });
  rect(s, 500, 258, 280, 130, C.blue, 24);
  txt(s, "LLM-агент", 535, 278, 210, 42, 28, C.white, true, "center");
  txt(s, "работает по ссылкам,\nа не по копиям правил", 535, 326, 210, 48, 18, "#E4EAFA", false, "center");
  txt(s, "Нужное правило легко найти, оно записано один раз и применяется в понятном контексте", 140, 634, 1000, 42, 22, C.ink, true, "center");
}

const candidatePath = path.join(buildDir, "candidate.pptx");
await (await PresentationFile.exportPptx(deck)).save(candidatePath);

for (let i = 0; i < deck.slides.items.length; i++) {
  const slide = deck.slides.items[i];
  const preview = await deck.export({ slide, format: "png", scale: 1 });
  await fs.writeFile(path.join(buildDir, `slide-${i + 1}.png`), new Uint8Array(await preview.arrayBuffer()));
}

await finalizePresentation({
  workspaceDir,
  candidatePath,
  finalPath,
  explicitTotalSlideCount: 7,
  requiredNativeTableOwnerSlides: [],
  requiredNativeChartOwnerSlides: [],
  fontPolicy: { basis: "design", families: [font] },
  pythonExecutable,
  integrityValidatorPath: path.join(skillDir, "container_tools/inspect_presentation_package_integrity.py"),
  layoutValidatorPath: path.join(skillDir, "container_tools/inspect_presentation_layout_geometry.py"),
  layoutArgs: ["--expected-slide-size-emu", "12192000,6858000", "--validate-heading-fit"],
  verifyArtifactToolImport: true,
  receiptPath: path.join(buildDir, "validation-v2.json"),
});

console.log(finalPath);
