---
memory_id: 14c7d450-23d5-475a-9951-880906d7a6b3
hash: fe74b9da0782c7f4aa1042d39d81f9a8
last_indexed: '2026-10-19T13:29:23.167815'
---
# Проверка через MCP-инструменты самого харнесса DSH (сессия 2026-10-13)

Все вызовы выполнены инструментами `mcp__local_memory_db__*` внутри рабочей сессии
DSH, без отдельного Python-клиента.

1. list_memory_facts(limit=5) -> пустая память новой базы.
2. save_memory_fact(fact=..., tags=[workplace,dsh,memorydb,installation],
   project_context=LLMWorkplace, source_file=00_Система/Инструменты/Рабочее_место_LLM.md)
   -> "Факт сохранен с ID: ec4fda29-7a49-4b45-a062-662045b1a704"
3. search_memory_facts(query="где установлено рабочее место LLM и каталог навыков", limit=3)
   -> возвращён тот же факт, score=0.5464
4. list_memory_facts(limit=5) -> факт присутствует
5. sync_vault_notes(dry_run=true)  -> "Создано новых индексов: 556, Обновлено: 8, Пропущено: 1017, Удалено устаревших: 0"
6. sync_vault_notes(dry_run=false) -> индексация реального vault D:\works\AGrav выполнена
7. search_vault_notes(query="маршрутизатор навыков AGrav", limit=3) -> 3 результата,
   лучший: file_path="00_Система/Оглавление.md", heading="🏁 Точки входа (Bootstrap)", score=0.6215
8. delete_memory_fact(fact_id=ec4fda29-...) -> "Факт ... успешно удален."
9. list_memory_facts(limit=5) -> память снова пуста, тестовый факт отсутствует.

Строк возвращено note-поиском нет: инструмент возвращает путь заметки и заголовок
раздела, а точные строки проверяются открытием файла по этому пути. Строки
(line_start/line_end) возвращает только поиск по исходникам Recorder.