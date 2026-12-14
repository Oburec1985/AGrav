import logging
import json
import os
from pathlib import Path
import sys
import threading
import time
from functools import wraps
from typing import List, Optional, Dict, Any
from mcp.server.fastmcp import FastMCP

from src.database import MemoryDatabase
from src.config import DATA_DIR

# Настройка логирования в stderr (чтобы не нарушать JSON-RPC протокол в stdout)
logging.basicConfig(
    level=logging.INFO,
    format="[%(asctime)s] %(levelname)s: %(message)s",
    stream=sys.stderr
)
logger = logging.getLogger("mcp_memory_db")

# Создаем экземпляр MCP-сервера
mcp = FastMCP("MemoryDB")

# Each request owns Qdrant only for its duration. Multiple MCP processes
# wait for the local storage lock instead of failing during server startup.
_request_state = threading.local()
_request_lock = threading.RLock()
_owner_file = DATA_DIR / "memorydb_owner.json"

class _DatabaseProxy:
    def __getattr__(self, name):
        return getattr(_request_state.database, name)

db = _DatabaseProxy()

def with_database(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        with _request_lock:
            deadline = time.monotonic() + 300
            while True:
                try:
                    database = MemoryDatabase()
                    break
                except RuntimeError as exc:
                    if 'already accessed by another instance' not in str(exc):
                        raise
                    if time.monotonic() >= deadline:
                        try:
                            owner = _owner_file.read_text(encoding='utf-8')
                        except OSError:
                            owner = 'unknown (possibly an older server)'
                        raise RuntimeError(f'MemoryDB is busy; owner: {owner}') from exc
                    time.sleep(0.25)
            _request_state.database = database
            try:
                _owner_file.write_text(json.dumps({"pid": os.getpid(), "parent_pid": os.getppid(),
                    "agent": os.getenv("MEMORYDB_AGENT", "unknown"), "operation": fn.__name__},
                    ensure_ascii=False), encoding="utf-8")
                return fn(*args, **kwargs)
            finally:
                try:
                    _owner_file.unlink(missing_ok=True)
                finally:
                    del _request_state.database
                    database.client.close()
    return wrapped

@mcp.tool()
def memorydb_status() -> dict:
    """Report the current database owner and operation without opening Qdrant."""
    try:
        return {"busy": True, "owner": json.loads(_owner_file.read_text(encoding="utf-8"))}
    except (OSError, ValueError):
        return {"busy": None, "note": "No owner reported; older servers do not report ownership."}

@mcp.tool()
@with_database
def save_memory_fact(
    fact: str, 
    tags: List[str], 
    project_context: Optional[str] = None, 
    source_file: Optional[str] = None
) -> str:
    """
    Сохранить важный факт, решение или правило разработки в долговременную семантическую память.
    
    :param fact: Текст факта или решения (например, "Lazarus LCL captions в cp1251 требуют кодирования в UTF-8").
    :param tags: Список меток для фильтрации (например, ["delphi", "encoding", "lazarus"]).
    :param project_context: Имя проекта, к которому относится факт (например, "RecorderLnx", "ALF", "SQLSensorsDB").
    :param source_file: Относительный путь к файлу-источнику (например, "20_Проекты/OglChart/architecture.md").
    :return: Идентификатор сохраненной записи (UUID).
    """
    try:
        fact_id = db.save_fact(fact, tags, project_context, source_file)
        logger.info(f"Saved fact {fact_id} successfully.")
        return f"Факт сохранен с ID: {fact_id}"
    except Exception as e:
        logger.error(f"Error saving fact: {e}")
        return f"Ошибка при сохранении факта: {str(e)}"

@mcp.tool()
@with_database
def search_memory_facts(
    query: str, 
    limit: int = 5, 
    tags: Optional[List[str]] = None, 
    project_context: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Семантический (смысловой) поиск по сохраненным фактам памяти.
    
    Выполняет косинусный поиск сходства векторов и возвращает наиболее релевантные результаты.
    
    :param query: Запрос на естественном языке (например, "проблема с кодировкой кириллицы").
    :param limit: Максимальное количество возвращаемых результатов (по умолчанию 5).
    :param tags: Фильтр по тегам (например, ["encoding"]). Будут возвращены только факты, содержащие эти теги.
    :param project_context: Фильтр по контексту проекта (например, "RecorderLnx").
    :return: Список найденных фактов с оценкой релевантности (score).
    """
    try:
        logger.info(f"Searching facts for query: '{query}'")
        results = db.search_facts(query, limit, tags, project_context)
        return results
    except Exception as e:
        logger.error(f"Error searching facts: {e}")
        return [{"error": f"Ошибка при поиске: {str(e)}"}]

@mcp.tool()
@with_database
def delete_memory_fact(fact_id: str) -> str:
    """
    Удалить факт из памяти по его идентификатору UUID.
    
    :param fact_id: Строковый идентификатор UUID удаляемой записи.
    :return: Статус удаления.
    """
    try:
        success = db.delete_fact(fact_id)
        if success:
            logger.info(f"Deleted fact {fact_id} successfully.")
            return f"Факт {fact_id} успешно удален."
        else:
            return f"Факт {fact_id} не найден или не может быть удален."
    except Exception as e:
        logger.error(f"Error deleting fact {fact_id}: {e}")
        return f"Ошибка при удалении факта: {str(e)}"

@mcp.tool()
@with_database
def list_memory_facts(limit: int = 50) -> List[Dict[str, Any]]:
    """
    Вывести список последних сохраненных фактов, упорядоченных по времени создания (новые сверху).
    
    :param limit: Количество выводимых фактов (по умолчанию 50).
    :return: Список фактов с метаданными.
    """
    try:
        return db.list_facts(limit)
    except Exception as e:
        logger.error(f"Error listing facts: {e}")
        return [{"error": f"Ошибка при выводе списка: {str(e)}"}]

@mcp.tool()
@with_database
def sync_vault_notes(dry_run: bool = False) -> str:
    """
    Синхронизировать базу знаний AGrav с векторной БД Qdrant.
    Сканирует все заметки (.md), выявляет изменения по хэшам,
    разбивает на чанки и переиндексирует измененные.
    
    :param dry_run: Если True, выполнится только оценка изменений без записи в БД.
    :return: Отчет о результатах синхронизации.
    """
    try:
        from src.vault_indexer import VaultIndexer
        indexer = VaultIndexer(db)
        res = indexer.sync(dry_run=dry_run)
        status = "[Dry Run] " if dry_run else ""
        return (f"Синхронизация {status}" + ("частично завершена. " if res["errors"] or res["cleanup_skipped"] else "завершена. ") +
                f"Создано новых индексов: {res['created']}, "
                f"Обновлено: {res['updated']}, "
                f"Пропущено: {res['skipped']}, "
                f"Удалено устаревших: {res['deleted']}, ошибки: {res['errors']}, очистка пропущена: {res['cleanup_skipped']}")
    except Exception as e:
        logger.error(f"Error syncing vault notes: {e}")
        return f"Ошибка при синхронизации: {str(e)}"

@mcp.tool()
@with_database
def search_vault_notes(
    query: str,
    limit: int = 5,
    project_context: Optional[str] = None
) -> List[Dict[str, Any]]:
    """
    Семантический (смысловой) поиск по тексту заметок всей базы знаний AGrav.
    Использует Qdrant для нахождения наиболее релевантных чанков (абзацев/разделов) заметок.
    
    :param query: Поисковый запрос на естественном языке (например, "настройка DPI роутера").
    :param limit: Количество результатов (по умолчанию 5).
    :param project_context: Фильтр по контексту проекта (например, "RecorderLnx" или "15_Дом").
    :return: Список найденных чанков с текстом, путями к файлам и оценками релевантности (score).
    """
    try:
        logger.info(f"Searching vault notes for query: '{query}'")
        results = db.search_notes(query, limit, project_context)
        return results
    except Exception as e:
        logger.error(f"Error searching vault notes: {e}")
        return [{"error": f"Ошибка при поиске по заметкам: {str(e)}"}]

@mcp.tool()
@with_database
def sync_original_recorder_sources(dry_run: bool = False) -> str:
    """Index configured read-only source directories of original Recorder."""
    try:
        from src.source_indexer import SourceIndexer
        stats = SourceIndexer(db).sync_original_recorder(dry_run=dry_run)
        return f"Original Recorder source sync completed: {stats}"
    except Exception as e:
        logger.error(f"Original Recorder source sync failed: {e}")
        return f"Original Recorder source sync failed: {e}"


@mcp.tool()
@with_database
def search_original_recorder_sources(
    query: str,
    limit: int = 8
) -> List[Dict[str, Any]]:
    """Semantic search over read-only original Recorder source chunks."""
    try:
        return db.search_source_code(
            query=query,
            limit=limit,
            project_context="original-recorder",
            source_kind="original-recorder")
    except Exception as e:
        logger.error(f"Original Recorder semantic search failed: {e}")
        return [{"error": str(e)}]


@mcp.tool()
@with_database
def get_related_project_facts(project_context: str, seed_ids: Optional[List[str]] = None,
                              tags: Optional[List[str]] = None, limit: int = 10) -> Dict[str, Any]:
    """Return a bounded same-project neighborhood linked by shared fact tags.

    Use seed UUIDs from semantic search or pass topic tags. With neither, return
    recent project facts. Tags represent metadata links, not proven relations.
    """
    from src.config import RECORDS_DIR
    from src.memory_graph import related_facts
    return related_facts(RECORDS_DIR, project_context, seed_ids, tags, limit)


if __name__ == "__main__":
    # Запускаем MCP сервер с использованием stdio транспорта (обмен по stdin/stdout)
    mcp.run(transport='stdio')
