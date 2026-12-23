import os

from conftest import REPO_ROOT

OLD_HARDCODED_KEY = 'Secret key di Affitti Bari'

LOCATORE = {'mail_utente': 'adam97@gmail.com', 'password': 'adam97'}
CLIENTE = {'mail_utente': 'alice94@gmail.com', 'password': 'alice94'}


def login(client, credentials):
    return client.post('/login', data=credentials, follow_redirects=True)


# --- SECRET_KEY configuration ---

def test_secret_key_read_from_environment(load_app):
    app = load_app('chiave-di-test')
    assert app.config['SECRET_KEY'] == 'chiave-di-test'
    assert app.secret_key == 'chiave-di-test'


def test_secret_key_random_fallback_when_missing(load_app):
    app = load_app()
    key = app.config['SECRET_KEY']
    assert isinstance(key, bytes)
    assert len(key) == 24
    assert key != OLD_HARDCODED_KEY


def test_secret_key_random_fallback_when_empty(load_app):
    app = load_app('')
    key = app.config['SECRET_KEY']
    assert isinstance(key, bytes) and len(key) == 24


def test_fallback_key_differs_between_startups(load_app):
    first = load_app().config['SECRET_KEY']
    second = load_app().config['SECRET_KEY']
    assert first != second


def test_hardcoded_key_removed_from_source():
    with open(os.path.join(REPO_ROOT, 'app.py'), encoding='utf-8') as f:
        assert OLD_HARDCODED_KEY not in f.read()


# --- Regression: pages, login and session still work ---

def test_home_page_loads(load_app):
    client = load_app('chiave-di-test').test_client()
    response = client.get('/')
    assert response.status_code == 200


def test_signup_page_loads(load_app):
    client = load_app('chiave-di-test').test_client()
    assert client.get('/iscriviti').status_code == 200


def test_login_with_valid_credentials(load_app):
    client = load_app('chiave-di-test').test_client()
    response = login(client, LOCATORE)
    assert response.status_code == 200
    assert 'Bentornato' in response.get_data(as_text=True)
    assert client.get('/profilo').status_code == 200


def test_login_with_fallback_key(load_app):
    client = load_app().test_client()
    login(client, CLIENTE)
    assert client.get('/profilo').status_code == 200


def test_login_with_invalid_credentials(load_app):
    client = load_app('chiave-di-test').test_client()
    response = login(client, {'mail_utente': LOCATORE['mail_utente'], 'password': 'sbagliata'})
    assert 'Credenziali non valide' in response.get_data(as_text=True)
    assert client.get('/profilo').status_code == 401


def test_protected_page_requires_login(load_app):
    client = load_app('chiave-di-test').test_client()
    assert client.get('/profilo').status_code == 401


def test_logout(load_app):
    client = load_app('chiave-di-test').test_client()
    login(client, LOCATORE)
    assert client.get('/logout').status_code == 302
    assert client.get('/profilo').status_code == 401


def test_session_survives_with_same_key(load_app):
    app = load_app('chiave-di-test')
    client = app.test_client()
    login(client, LOCATORE)
    # Simulate a restart that keeps the same SECRET_KEY: cookies stay valid.
    app.secret_key = 'chiave-di-test'
    assert client.get('/profilo').status_code == 200


def test_session_invalidated_when_key_changes(load_app):
    app = load_app('chiave-di-test')
    client = app.test_client()
    login(client, LOCATORE)
    # Cookies signed with the old key must be rejected after a key change.
    app.secret_key = 'altra-chiave'
    assert client.get('/profilo').status_code == 401
