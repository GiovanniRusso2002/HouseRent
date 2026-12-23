import importlib
import os
import sys

import pytest

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, REPO_ROOT)


@pytest.fixture
def load_app(monkeypatch):
    """Import app.py from scratch with a controlled SECRET_KEY environment variable."""
    # The DAO modules open 'db/affitti.db' with a relative path.
    monkeypatch.chdir(REPO_ROOT)

    def _load(secret_key=None):
        if secret_key is None:
            monkeypatch.delenv('SECRET_KEY', raising=False)
        else:
            monkeypatch.setenv('SECRET_KEY', secret_key)
        sys.modules.pop('app', None)
        module = importlib.import_module('app')
        module.app.config['TESTING'] = True
        return module.app

    yield _load
    sys.modules.pop('app', None)
