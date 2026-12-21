"""TarkovScope - Cliente HTTP resiliente compartido (pooling + reintentos)."""
import threading
from typing import Any

import requests
from requests.adapters import HTTPAdapter
from urllib3.util import Retry

from core.config import APP_VERSION

DEFAULT_USER_AGENT = (
    f"TTC-TacticalTarkovCompanion/{APP_VERSION} (Windows NT 10.0; Win64; x64)"
)
_DEFAULT_TIMEOUT = 12.0
_SESSION_LOCK = threading.Lock()
_SHARED_SESSION: requests.Session | None = None


def create_http_session(
    retries: int = 3,
    backoff_factor: float = 0.5,
) -> requests.Session:
    """Crea una sesión HTTP con pooling de conexiones y reintentos automáticos."""
    session = requests.Session()
    retry_strategy = Retry(
        total=retries,
        connect=retries,
        read=retries,
        backoff_factor=backoff_factor,
        status_forcelist=(429, 500, 502, 503, 504),
        allowed_methods=frozenset({"GET", "POST", "HEAD"}),
        raise_on_status=False,
    )
    adapter = HTTPAdapter(
        max_retries=retry_strategy,
        pool_connections=10,
        pool_maxsize=20,
    )
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    session.headers.update({"User-Agent": DEFAULT_USER_AGENT})
    return session


def get_http_session() -> requests.Session:
    """Devuelve la sesión HTTP singleton thread-safe de la aplicación."""
    global _SHARED_SESSION
    if _SHARED_SESSION is None:
        with _SESSION_LOCK:
            if _SHARED_SESSION is None:
                _SHARED_SESSION = create_http_session()
    return _SHARED_SESSION


def http_get(url: str, **kwargs: Any) -> requests.Response:
    """Ejecuta GET usando la sesión compartida con timeout por defecto."""
    kwargs.setdefault("timeout", _DEFAULT_TIMEOUT)
    return get_http_session().get(url, **kwargs)


def http_post(url: str, **kwargs: Any) -> requests.Response:
    """Ejecuta POST usando la sesión compartida con timeout por defecto."""
    kwargs.setdefault("timeout", _DEFAULT_TIMEOUT)
    return get_http_session().post(url, **kwargs)
