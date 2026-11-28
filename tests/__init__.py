"""Testes sem banco de dados. Se o conector MySQL não estiver instalado,
usa um substituto só para os imports funcionarem."""
import sys
from unittest import mock

try:
    import mysql.connector  # noqa: F401
except ImportError:
    sys.modules["mysql"] = mock.MagicMock()
    sys.modules["mysql.connector"] = mock.MagicMock(Error=Exception)
