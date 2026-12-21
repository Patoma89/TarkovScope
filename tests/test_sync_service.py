"""
Pruebas unitarias de core/sync_service.py con red simulada (sin tráfico real).
"""
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from core.database import insert_ammunition_batch
from core.sync_service import SyncService


class _Resp:
    def __init__(self, status=200, payload=None):
        self.status_code = status
        self._payload = payload if payload is not None else {}

    def json(self):
        return self._payload


class TestSyncService(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.NamedTemporaryFile(suffix=".db", delete=False)
        tmp.close()
        self.db = tmp.name
        self.events = []

    def tearDown(self):
        for suffix in ("", "-wal", "-shm"):
            try:
                os.remove(self.db + suffix)
            except OSError:
                pass

    def _cb(self, pct, msg):
        self.events.append((pct, msg))

    def _mock_session(self, get_kwargs=None, post_kwargs=None):
        sess = mock.MagicMock()
        sess.get = mock.MagicMock(**(get_kwargs or {}))
        sess.post = mock.MagicMock(**(post_kwargs or {}))
        return sess

    @mock.patch("core.sync_service.refresh_route_dataset", return_value=False)
    @mock.patch("core.sync_service.get_datastore")
    @mock.patch("core.sync_service.prebake_all_assets")
    @mock.patch("core.sync_service.get_http_session")
    def test_offline_with_empty_db_reports_failure(self, mock_sess, _prebake, _ds, _routes):
        mock_sess.return_value = self._mock_session(
            get_kwargs={"side_effect": ConnectionError("sin red")},
            post_kwargs={"side_effect": ConnectionError("sin red")},
        )
        service = SyncService(self.db)
        with mock.patch("core.sync_service.is_db_populated", return_value=False):
            ok = service.sync_all(self._cb)
        self.assertFalse(ok)
        self.assertEqual(self.events[-1][0], 0)
        self.assertIn("Error de conexión", self.events[-1][1])

    @mock.patch("core.sync_service.refresh_route_dataset", return_value=False)
    @mock.patch("core.sync_service.get_datastore")
    @mock.patch("core.sync_service.prebake_all_assets")
    @mock.patch("core.sync_service.get_http_session")
    def test_offline_with_populated_db_falls_back_to_local(self, mock_sess, _prebake, ds, _routes):
        mock_sess.return_value = self._mock_session(
            get_kwargs={"side_effect": ConnectionError("sin red")},
            post_kwargs={"side_effect": ConnectionError("sin red")},
        )
        service = SyncService(self.db)
        with mock.patch("core.sync_service.is_db_populated", return_value=True):
            ok = service.sync_all(self._cb)
        self.assertTrue(ok)
        self.assertEqual(self.events[-1][0], 100)
        self.assertIn("sin conexión", self.events[-1][1])
        ds.return_value.refresh.assert_called()

    @mock.patch("core.sync_service.refresh_route_dataset", return_value=False)
    @mock.patch("core.sync_service.get_datastore")
    @mock.patch("core.sync_service.prebake_all_assets")
    @mock.patch("core.sync_service.get_http_session")
    def test_http_errors_use_seeded_fallback_and_complete(self, mock_sess, prebake, ds, _routes):
        mock_sess.return_value = self._mock_session(
            get_kwargs={"return_value": _Resp(404)},
            post_kwargs={"return_value": _Resp(500)},
        )
        service = SyncService(self.db)
        ok = service.sync_all(self._cb)
        self.assertTrue(ok)
        percentages = [p for p, _ in self.events]
        self.assertEqual(percentages, sorted(percentages), "el progreso debe ser monótono")
        self.assertEqual(percentages[-1], 100)
        prebake.assert_called_once()
        ds.return_value.refresh.assert_called()

    @mock.patch("core.sync_service.refresh_route_dataset", return_value=False)
    @mock.patch("core.sync_service.get_datastore")
    @mock.patch("core.sync_service.prebake_all_assets")
    @mock.patch("core.sync_service.get_http_session")
    def test_callback_is_optional(self, mock_sess, _prebake, _ds, _routes):
        mock_sess.return_value = self._mock_session(
            get_kwargs={"return_value": _Resp(404)},
            post_kwargs={"return_value": _Resp(500)},
        )
        self.assertTrue(SyncService(self.db).sync_all())


if __name__ == "__main__":
    unittest.main()
