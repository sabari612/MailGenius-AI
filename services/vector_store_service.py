"""ChromaDB vector store for semantic email search."""

from typing import Any, Optional

from utils.config import BASE_DIR


class VectorStoreService:
    """Semantic email search using ChromaDB."""

    COLLECTION_NAME = "email_index"

    def __init__(self) -> None:
        self._client = None
        self._collection = None
        self._persist_dir = str(BASE_DIR / "data" / "chroma")

    def _ensure_client(self) -> None:
        if self._client is None:
            import chromadb
            self._client = chromadb.PersistentClient(path=self._persist_dir)
            self._collection = self._client.get_or_create_collection(
                name=self.COLLECTION_NAME,
                metadata={"hnsw:space": "cosine"},
            )

    def index_email(
        self,
        email_id: str,
        subject: str,
        sender: str,
        body: str,
        metadata: Optional[dict[str, Any]] = None,
    ) -> None:
        """Index an email for semantic search."""
        self._ensure_client()
        document = f"Subject: {subject}\nFrom: {sender}\n{body}"
        meta = metadata or {}
        meta.update({"subject": subject, "sender": sender})
        self._collection.upsert(
            ids=[email_id],
            documents=[document],
            metadatas=[meta],
        )

    def index_batch(self, emails: list[dict[str, Any]]) -> int:
        """Index multiple emails at once."""
        self._ensure_client()
        if not emails:
            return 0
        ids, docs, metas = [], [], []
        for email in emails:
            ids.append(email["id"])
            docs.append(f"Subject: {email.get('subject', '')}\nFrom: {email.get('sender', '')}\n{email.get('body', '')}")
            metas.append({
                "subject": email.get("subject", ""),
                "sender": email.get("sender", ""),
                "category": email.get("category", ""),
            })
        self._collection.upsert(ids=ids, documents=docs, metadatas=metas)
        return len(ids)

    def semantic_search(self, query: str, n_results: int = 10) -> list[dict[str, Any]]:
        """Search emails by natural language query."""
        self._ensure_client()
        if self._collection.count() == 0:
            return []
        results = self._collection.query(query_texts=[query], n_results=min(n_results, self._collection.count()))
        matches = []
        if results and results.get("ids"):
            for idx, email_id in enumerate(results["ids"][0]):
                meta = results["metadatas"][0][idx] if results.get("metadatas") else {}
                distance = results["distances"][0][idx] if results.get("distances") else 0
                matches.append({
                    "id": email_id,
                    "subject": meta.get("subject", ""),
                    "sender": meta.get("sender", ""),
                    "category": meta.get("category", ""),
                    "relevance": round(1 - distance, 3),
                    "document": results["documents"][0][idx] if results.get("documents") else "",
                })
        return matches

    def count(self) -> int:
        """Return number of indexed emails."""
        self._ensure_client()
        return self._collection.count()
