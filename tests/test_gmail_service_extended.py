"""Extended Gmail service tests."""

import base64

from services.gmail_service import GmailService


class TestGmailServiceExtended:
    def test_user_email_default(self, temp_dirs):
        service = GmailService()
        assert service.user_email == "demo@mailgenius.ai"

    def test_disconnect_clears_demo_state(self, temp_dirs):
        service = GmailService()
        service.enable_demo_mode()
        assert service.is_connected is True
        service.disconnect()
        assert service.is_connected is False

    def test_fetch_inbox_demo(self, temp_dirs):
        service = GmailService()
        service.enable_demo_mode()
        messages = service.fetch_inbox(max_results=5)
        assert len(messages) >= 1
        assert messages[0].subject

    def test_dict_to_message(self, temp_dirs):
        service = GmailService()
        body_text = base64.urlsafe_b64encode(b"Hello body").decode()
        parsed = service._dict_to_message({
            "id": "m1",
            "thread_id": "t1",
            "subject": "Sub",
            "sender": "a@b.com",
            "body": base64.urlsafe_b64decode(body_text).decode(),
        })
        assert "Hello body" in parsed.body
