"""Tests for vector store service."""

from unittest.mock import MagicMock, patch

from services.vector_store_service import VectorStoreService


class TestVectorStoreService:
    def test_index_and_search(self, temp_dirs):
        service = VectorStoreService()
        mock_collection = MagicMock()
        mock_collection.count.return_value = 2
        mock_collection.query.return_value = {
            "ids": [["1"]],
            "metadatas": [[{"subject": "Invoice March", "sender": "billing@co.com", "category": "Invoices"}]],
            "distances": [[0.1]],
            "documents": [["Subject: Invoice March\nFrom: billing@co.com\nPayment due"]],
        }

        with patch.object(service, "_ensure_client"):
            service._collection = mock_collection
            count = service.index_batch([
                {"id": "1", "subject": "Invoice March", "sender": "billing@co.com",
                 "body": "Payment due", "category": "Invoices"},
                {"id": "2", "subject": "Team Meeting", "sender": "boss@co.com",
                 "body": "Meeting at 3pm", "category": "Meetings"},
            ])
            assert count == 2
            results = service.semantic_search("invoices payment", n_results=1)
            assert len(results) == 1
            assert results[0]["subject"] == "Invoice March"

    def test_empty_search(self, temp_dirs):
        service = VectorStoreService()
        with patch.object(service, "_ensure_client"):
            service._collection = MagicMock()
            service._collection.count.return_value = 0
            assert service.semantic_search("anything") == []

    def test_index_single_email(self, temp_dirs):
        service = VectorStoreService()
        mock_collection = MagicMock()
        with patch.object(service, "_ensure_client"):
            service._collection = mock_collection
            service.index_email("e1", "Subject", "sender@test.com", "Body text")
            mock_collection.upsert.assert_called_once()
