import json
import uuid
from datetime import datetime
from typing import List, Dict, Any, Optional
from qdrant_client import QdrantClient
from qdrant_client.models import Distance, VectorParams, PointStruct, Filter, FieldCondition, MatchValue, MatchAny

from src.config import (DB_PATH, COLLECTION_NAME, NOTES_COLLECTION_NAME,
                        SOURCE_COLLECTION_NAME, RECORDS_DIR)
from src.embeddings import LocalEmbedder

class MemoryDatabase:
    """Интерфейс к локальному хранилищу Qdrant Client в режиме offline-файла."""
    
    def __init__(self):
        self.client = QdrantClient(path=DB_PATH)
        try:
            self.embedder = LocalEmbedder()
            self._ensure_collection()
            self._ensure_notes_collection()
            self._ensure_source_collection()
            self._sync_with_disk()
        except BaseException:
            self.client.close()
            raise
        
    def _sync_with_disk(self):
        """
        Синхронизирует локальную базу данных Qdrant с текстовыми JSON-файлами в RECORDS_DIR.
        Файлы на диске являются первоисточником.
        """
        import glob
        from pathlib import Path
        
        # 1. Читаем все JSON файлы из RECORDS_DIR
        local_records = {}
        json_files = glob.glob(str(RECORDS_DIR / "*.json"))
        for file_path in json_files:
            try:
                with open(file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if "id" in data and "fact" in data:
                        local_records[data["id"]] = data
            except Exception as e:
                import sys
                print(f"Ошибка чтения файла {file_path}: {e}", file=sys.stderr)
                
        # 2. Получаем все существующие точки из Qdrant
        qdrant_records = {}
        try:
            points, _ = self.client.scroll(
                collection_name=COLLECTION_NAME,
                limit=10000,
                with_payload=True,
                with_vectors=False
            )
            for pt in points:
                qdrant_records[pt.id] = pt.payload
        except Exception as e:
            import sys
            print(f"Ошибка при получении данных из Qdrant: {e}", file=sys.stderr)

        # 3. Синхронизируем: удаляем то, чего нет на диске
        ids_to_delete = []
        for qid in qdrant_records:
            if qid not in local_records:
                ids_to_delete.append(qid)
                
        if ids_to_delete:
            try:
                self.client.delete(
                    collection_name=COLLECTION_NAME,
                    points_selector=ids_to_delete
                )
                print(f"Удалено устаревших записей из Qdrant: {len(ids_to_delete)}")
            except Exception as e:
                import sys
                print(f"Ошибка при удалении записей из Qdrant: {e}", file=sys.stderr)

        # 4. Синхронизируем: добавляем или обновляем то, что изменилось/появилось
        points_to_upsert = []
        for lid, lrec in local_records.items():
            need_upsert = False
            if lid not in qdrant_records:
                need_upsert = True
            else:
                qrec = qdrant_records[lid]
                if (lrec.get("fact") != qrec.get("fact") or 
                    lrec.get("tags") != qrec.get("tags") or 
                    lrec.get("project_context") != qrec.get("project_context") or
                    lrec.get("source_file") != qrec.get("source_file")):
                    need_upsert = True
                    
            if need_upsert:
                try:
                    vector = self.embedder.get_embedding(lrec["fact"])
                    payload = {
                        "id": lid,
                        "fact": lrec["fact"],
                        "tags": lrec.get("tags", []),
                        "project_context": lrec.get("project_context", "global"),
                        "source_file": lrec.get("source_file"),
                        "created_at": lrec.get("created_at", datetime.utcnow().isoformat())
                    }
                    points_to_upsert.append(
                        PointStruct(
                            id=lid,
                            vector=vector,
                            payload=payload
                        )
                    )
                except Exception as e:
                    import sys
                    print(f"Ошибка подготовки вектора для ID {lid}: {e}", file=sys.stderr)

        if points_to_upsert:
            try:
                self.client.upsert(
                    collection_name=COLLECTION_NAME,
                    points=points_to_upsert
                )
                print(f"Синхронизировано/обновлено записей в Qdrant: {len(points_to_upsert)}")
            except Exception as e:
                import sys
                print(f"Ошибка пакетной вставки в Qdrant: {e}", file=sys.stderr)

        
    def _ensure_collection(self):
        """Проверяет существование коллекции и создает ее при необходимости."""
        if not self.client.collection_exists(COLLECTION_NAME):
            vector_size = self.embedder.get_vector_size()
            self.client.create_collection(
                collection_name=COLLECTION_NAME,
                vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
            )
            
    def _ensure_notes_collection(self):
        """Проверяет существование коллекции для заметок и создает ее при необходимости."""
        if not self.client.collection_exists(NOTES_COLLECTION_NAME):
            vector_size = self.embedder.get_vector_size()
            self.client.create_collection(
                collection_name=NOTES_COLLECTION_NAME,
                vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
            )

    def _ensure_source_collection(self):
        """Create the collection used for read-only source-code chunks."""
        if not self.client.collection_exists(SOURCE_COLLECTION_NAME):
            vector_size = self.embedder.get_vector_size()
            self.client.create_collection(
                collection_name=SOURCE_COLLECTION_NAME,
                vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE),
            )
            
    def save_fact(
        self, 
        fact: str, 
        tags: List[str], 
        project_context: Optional[str] = None, 
        source_file: Optional[str] = None
    ) -> str:
        """
        Сохраняет факт в базу данных, генерируя эмбеддинг и присваивая UUID.
        
        Возвращает строковый ID сохраненной записи.
        """
        fact_id = str(uuid.uuid4())
        vector = self.embedder.get_embedding(fact)
        
        payload = {
            "id": fact_id,
            "fact": fact,
            "tags": tags,
            "project_context": project_context or "global",
            "source_file": source_file,
            "created_at": datetime.utcnow().isoformat()
        }
        
        # Запись на диск
        file_path = RECORDS_DIR / f"{fact_id}.json"
        with open(file_path, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
            
        self.client.upsert(
            collection_name=COLLECTION_NAME,
            points=[
                PointStruct(
                    id=fact_id,
                    vector=vector,
                    payload=payload
                )
            ]
        )
        return fact_id
        
    def search_facts(
        self, 
        query: str, 
        limit: int = 5, 
        tags: Optional[List[str]] = None, 
        project_context: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Выполняет семантический поиск похожих фактов.
        
        Поддерживает фильтрацию по тегам и проектному контексту.
        """
        vector = self.embedder.get_embedding(query)
        
        # Построение фильтра
        must_conditions = []
        
        if project_context:
            must_conditions.append(
                FieldCondition(key="project_context", match=MatchValue(value=project_context))
            )
            
        if tags:
            must_conditions.append(
                FieldCondition(key="tags", match=MatchAny(any=tags))
            )
            
        query_filter = Filter(must=must_conditions) if must_conditions else None
        
        results = self.client.query_points(
            collection_name=COLLECTION_NAME,
            query=vector,
            query_filter=query_filter,
            limit=limit,
            with_payload=True
        ).points
        
        output = []
        for res in results:
            output.append({
                "id": res.id,
                "score": float(res.score),
                "fact": res.payload.get("fact"),
                "tags": res.payload.get("tags", []),
                "project_context": res.payload.get("project_context"),
                "created_at": res.payload.get("created_at")
            })
        return output
        
    def delete_fact(self, fact_id: str) -> bool:
        """Удаляет факт из базы данных по его ID."""
        file_path = RECORDS_DIR / f"{fact_id}.json"
        file_deleted = False
        try:
            if file_path.exists():
                file_path.unlink()
                file_deleted = True
        except Exception as e:
            import sys
            print(f"Ошибка при удалении файла {file_path}: {e}", file=sys.stderr)

        try:
            self.client.delete(
                collection_name=COLLECTION_NAME,
                points_selector=[fact_id]
            )
            return True
        except Exception:
            return file_deleted
            
    def list_facts(self, limit: int = 50) -> List[Dict[str, Any]]:
        """Возвращает список последних сохраненных фактов."""
        records, _ = self.client.scroll(
            collection_name=COLLECTION_NAME,
            limit=limit,
            with_payload=True,
            with_vectors=False
        )
        
        output = []
        for rec in records:
            output.append({
                "id": rec.id,
                "fact": rec.payload.get("fact"),
                "tags": rec.payload.get("tags", []),
                "project_context": rec.payload.get("project_context"),
                "created_at": rec.payload.get("created_at")
            })
            
        # Сортировка по дате создания (новые сверху)
        output.sort(key=lambda x: x.get("created_at", ""), reverse=True)
        return output

    def delete_note_chunks(self, memory_id: str) -> bool:
        """Удаляет все чанки заметки по ее memory_id."""
        try:
            self.client.delete(
                collection_name=NOTES_COLLECTION_NAME,
                points_selector=Filter(
                    must=[
                        FieldCondition(
                            key="memory_id",
                            match=MatchValue(value=memory_id)
                        )
                    ]
                )
            )
            return True
        except Exception as e:
            import sys
            print(f"Ошибка при удалении чанков для memory_id {memory_id}: {e}", file=sys.stderr)
            return False

    def save_note_chunks(self, memory_id: str, file_path: str, content_hash: str,
                         chunks: List[Dict[str, Any]]) -> bool:
        """Prepare every vector before changing the old index; report any incomplete write."""
        import sys
        points = []
        try:
            for idx, chunk in enumerate(chunks):
                text = chunk.get("text", "")
                if not text.strip():
                    continue
                point_id = str(uuid.uuid5(uuid.UUID(memory_id), f"chunk_{idx}"))
                points.append(PointStruct(
                    id=point_id, vector=self.embedder.get_embedding(text),
                    payload={"memory_id": memory_id, "file_path": file_path,
                             "heading": chunk.get("heading", ""), "content": text,
                             "hash": content_hash, "last_indexed": datetime.utcnow().isoformat(),
                             "project_context": chunk.get("project_context", "global")}))
            # Upsert new/stable IDs first. Only afterwards delete surplus old chunks.
            if points:
                self.client.upsert(collection_name=NOTES_COLLECTION_NAME, points=points, wait=True)
                old_ids = self.get_note_index_state(memory_id).get(memory_id, {}).get("ids", set())
                surplus = sorted(old_ids - {str(p.id) for p in points})
                if surplus:
                    self.client.delete(collection_name=NOTES_COLLECTION_NAME, points_selector=surplus, wait=True)
            elif not self.delete_note_chunks(memory_id):
                return False
            return True
        except Exception as exc:
            print(f"Note index write failed for {memory_id}: {exc}", file=sys.stderr)
            return False

    def get_note_index_state(self, memory_id=None):
        """Actual chunk identities, paths and hashes. A failed scroll is not an empty index."""
        result = {}
        offset = None
        query_filter = Filter(must=[FieldCondition(key="memory_id", match=MatchValue(value=memory_id))]) if memory_id else None
        while True:
            points, offset = self.client.scroll(
                collection_name=NOTES_COLLECTION_NAME, scroll_filter=query_filter,
                limit=1000, with_payload=["memory_id", "file_path", "hash"],
                with_vectors=False, offset=offset)
            for point in points:
                payload = point.payload or {}
                mid = payload.get("memory_id")
                if mid:
                    state = result.setdefault(mid, {"paths": set(), "hashes": set(), "ids": set()})
                    state["paths"].add(payload.get("file_path"))
                    state["hashes"].add(payload.get("hash"))
                    state["ids"].add(str(point.id))
            if offset is None:
                return result

    def search_notes(
        self,
        query: str,
        limit: int = 5,
        project_context: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """Выполняет семантический поиск по чанкам заметок."""
        try:
            vector = self.embedder.get_embedding(query)
        except Exception as e:
            import sys
            print(f"Ошибка получения эмбеддинга для поискового запроса: {e}", file=sys.stderr)
            return []
        
        must_conditions = []
        if project_context:
            must_conditions.append(
                FieldCondition(key="project_context", match=MatchValue(value=project_context))
            )
            
        query_filter = Filter(must=must_conditions) if must_conditions else None
        
        try:
            results = self.client.query_points(
                collection_name=NOTES_COLLECTION_NAME,
                query=vector,
                query_filter=query_filter,
                limit=limit,
                with_payload=True
            ).points
            
            output = []
            for res in results:
                output.append({
                    "id": res.id,
                    "score": float(res.score),
                    "memory_id": res.payload.get("memory_id"),
                    "file_path": res.payload.get("file_path"),
                    "heading": res.payload.get("heading"),
                    "content": res.payload.get("content"),
                    "project_context": res.payload.get("project_context"),
                    "last_indexed": res.payload.get("last_indexed")
                })
            return output
        except Exception as e:
            import sys
            print(f"Ошибка при поиске по заметкам в Qdrant: {e}", file=sys.stderr)
            return []

    def get_all_indexed_memory_ids(self) -> Dict[str, str]:
        """Возвращает словарь {memory_id: file_path} для всех проиндексированных заметок."""
        memory_ids = {}
        try:
            offset = None
            while True:
                points, offset = self.client.scroll(
                    collection_name=NOTES_COLLECTION_NAME,
                    limit=1000,
                    with_payload=True,
                    with_vectors=False,
                    offset=offset
                )
                for pt in points:
                    mid = pt.payload.get("memory_id")
                    fp = pt.payload.get("file_path")
                    if mid:
                        memory_ids[mid] = fp
                if offset is None:
                    break
        except Exception as e:
            import sys
            print(f"Ошибка получения списка memory_id из Qdrant: {e}", file=sys.stderr)
        return memory_ids

    def delete_source_chunks(self, source_id: str) -> bool:
        """Delete every indexed chunk belonging to one source file."""
        try:
            self.client.delete(
                collection_name=SOURCE_COLLECTION_NAME,
                points_selector=Filter(must=[FieldCondition(
                    key="source_id", match=MatchValue(value=source_id)
                )])
            )
            return True
        except Exception as exc:
            import sys
            print(f"Source chunk deletion failed for {source_id}: {exc}", file=sys.stderr)
            return False

    def save_source_chunks(self, source_id: str, file_path: str,
                           content_hash: str, chunks: List[Dict[str, Any]],
                           project_context: str, source_kind: str) -> bool:
        """Replace indexed chunks for a read-only source file."""
        self.delete_source_chunks(source_id)
        prepared = []
        for idx, chunk in enumerate(chunks):
            content = chunk.get("text", "").strip()
            if not content:
                continue
            semantic_text = (f"File: {file_path}\nSymbol: {chunk.get('symbol', '')}\n"
                             f"Lines: {chunk.get('line_start')}-{chunk.get('line_end')}\n"
                             f"{content}")
            prepared.append((idx, chunk, content, semantic_text))

        if not prepared:
            return True

        vectors = self.embedder.get_embeddings(
            [item[3] for item in prepared])
        points = []
        for (idx, chunk, content, _semantic_text), vector in zip(prepared, vectors):
            point_id = str(uuid.uuid5(uuid.UUID(source_id), f"chunk_{idx}"))
            points.append(PointStruct(
                id=point_id,
                vector=vector,
                payload={
                    "source_id": source_id,
                    "file_path": file_path,
                    "symbol": chunk.get("symbol", ""),
                    "line_start": chunk.get("line_start", 1),
                    "line_end": chunk.get("line_end", 1),
                    "content": content,
                    "hash": content_hash,
                    "project_context": project_context,
                    "source_kind": source_kind,
                    "last_indexed": datetime.utcnow().isoformat(),
                }
            ))
        if points:
            self.client.upsert(collection_name=SOURCE_COLLECTION_NAME, points=points)
        return True

    def search_source_code(self, query: str, limit: int = 8,
                           project_context: Optional[str] = None,
                           source_kind: Optional[str] = None) -> List[Dict[str, Any]]:
        """Semantic search over indexed source-code chunks."""
        conditions = []
        if project_context:
            conditions.append(FieldCondition(
                key="project_context", match=MatchValue(value=project_context)))
        if source_kind:
            conditions.append(FieldCondition(
                key="source_kind", match=MatchValue(value=source_kind)))
        result = self.client.query_points(
            collection_name=SOURCE_COLLECTION_NAME,
            query=self.embedder.get_embedding(query),
            query_filter=Filter(must=conditions) if conditions else None,
            limit=limit, with_payload=True).points
        return [{
            "id": item.id,
            "score": float(item.score),
            "file_path": item.payload.get("file_path"),
            "symbol": item.payload.get("symbol"),
            "line_start": item.payload.get("line_start"),
            "line_end": item.payload.get("line_end"),
            "content": item.payload.get("content"),
            "project_context": item.payload.get("project_context"),
            "source_kind": item.payload.get("source_kind"),
        } for item in result]

    def get_all_indexed_source_ids(self, source_kind: Optional[str] = None) -> Dict[str, str]:
        """Return source ids and paths currently present in the source collection."""
        result = {}
        offset = None
        query_filter = None
        if source_kind:
            query_filter = Filter(must=[FieldCondition(
                key="source_kind", match=MatchValue(value=source_kind))])
        while True:
            points, offset = self.client.scroll(
                collection_name=SOURCE_COLLECTION_NAME,
                scroll_filter=query_filter, limit=1000, with_payload=True,
                with_vectors=False, offset=offset)
            for item in points:
                source_id = item.payload.get("source_id")
                if source_id:
                    result[source_id] = item.payload.get("file_path")
            if offset is None:
                break
        return result

    def source_hash(self, source_id: str) -> Optional[str]:
        """Return the stored content hash for one indexed source file."""
        points, _ = self.client.scroll(
            collection_name=SOURCE_COLLECTION_NAME,
            scroll_filter=Filter(must=[FieldCondition(
                key="source_id", match=MatchValue(value=source_id))]),
            limit=1, with_payload=True, with_vectors=False)
        return points[0].payload.get("hash") if points else None
