"""Tests unitarios para el cliente HTTP resiliente compartido (core/http_client.py)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core.http_client import DEFAULT_USER_AGENT, create_http_session, get_http_session


class TestHttpClient(unittest.TestCase):
    def test_create_http_session_configures_retry_and_adapters(self):
        session = create_http_session(retries=3, backoff_factor=0.5)
        try:
            self.assertEqual(session.headers.get("User-Agent"), DEFAULT_USER_AGENT)
            for scheme in ("https://", "http://"):
                adapter = session.get_adapter(scheme)
                self.assertEqual(adapter._pool_maxsize, 20)
                retry = adapter.max_retries
                self.assertEqual(retry.total, 3)
                for code in (429, 500, 502, 503, 504):
                    self.assertIn(code, retry.status_forcelist)
        finally:
            session.close()

    def test_get_http_session_returns_singleton(self):
        s1 = get_http_session()
        s2 = get_http_session()
        self.assertIs(s1, s2)


if __name__ == "__main__":
    unittest.main()
