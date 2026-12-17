from conftest import register


def test_health(client):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json() == {"success": True, "data": {"status": "ok", "app": "ThinkBot", "version": "1.0.0"}}


def test_register_success_and_password_not_stored_in_plain_text(client):
    from app.database import SessionLocal
    from app.models import User
    r = client.post("/api/auth/register", json={"name": "Asha", "email": "Asha@Example.com", "password": "secret123"})
    assert r.status_code == 201
    data = r.json()["data"]
    assert data["user"]["email"] == "asha@example.com"  # normalised
    assert "password" not in str(data["user"])
    with SessionLocal() as db:
        user = db.query(User).one()
        assert "secret123" not in user.password_hash
        assert user.password_hash.startswith("pbkdf2_sha256$")


def test_duplicate_registration(client):
    register(client)
    r = client.post("/api/auth/register", json={"name": "Other", "email": "ASHA@example.com", "password": "secret123"})
    assert r.status_code == 409
    assert r.json()["error"]["code"] == "email_taken"


def test_registration_validation(client):
    bad = [
        {"name": "A", "email": "a@b.com", "password": "secret123"},
        {"name": "Asha", "email": "not-an-email", "password": "secret123"},
        {"name": "Asha", "email": "a@b.com", "password": "short1"},
        {"name": "Asha", "email": "a@b.com", "password": "onlyletters"},
        {"name": "Asha", "email": "a@b.com", "password": "12345678"},
    ]
    for body in bad:
        r = client.post("/api/auth/register", json=body)
        assert r.status_code == 422, body
        assert r.json()["success"] is False


def test_login_and_me(client):
    register(client)
    r = client.post("/api/auth/login", json={"email": "asha@example.com", "password": "secret123"})
    assert r.status_code == 200
    token = r.json()["data"]["token"]
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["data"]["user"]["name"] == "Asha Kumar"


def test_invalid_credentials(client):
    register(client)
    wrong_pw = client.post("/api/auth/login", json={"email": "asha@example.com", "password": "wrongpass1"})
    no_user = client.post("/api/auth/login", json={"email": "nobody@example.com", "password": "secret123"})
    assert wrong_pw.status_code == no_user.status_code == 401
    assert wrong_pw.json()["error"]["message"] == no_user.json()["error"]["message"]


def test_login_lockout_after_repeated_failures(client):
    register(client)
    for _ in range(5):
        assert client.post("/api/auth/login", json={"email": "asha@example.com", "password": "bad-pass-1"}).status_code == 401
    r = client.post("/api/auth/login", json={"email": "asha@example.com", "password": "secret123"})
    assert r.status_code == 429


def test_protected_routes_need_a_token(client):
    for path in ["/api/auth/me", "/api/dashboard", "/api/progress", "/api/aptitude/categories",
                 "/api/lessons/languages", "/api/debug/exercises", "/api/mock-tests"]:
        r = client.get(path)
        assert r.status_code == 401, path
        assert r.json()["error"]["code"] == "not_authenticated"
    bad = client.get("/api/dashboard", headers={"Authorization": "Bearer nonsense"})
    assert bad.status_code == 401


def test_logout_invalidates_token(client, auth):
    assert client.get("/api/auth/me", headers=auth).status_code == 200
    assert client.post("/api/auth/logout", headers=auth).status_code == 200
    assert client.get("/api/auth/me", headers=auth).status_code == 401


def test_expired_session_is_rejected(client, auth):
    from datetime import timedelta
    from app.database import SessionLocal
    from app.models import AuthSession, utcnow
    with SessionLocal() as db:
        s = db.query(AuthSession).one()
        s.expires_at = utcnow() - timedelta(minutes=1)
        db.commit()
    r = client.get("/api/auth/me", headers=auth)
    assert r.status_code == 401
    assert r.json()["error"]["code"] == "session_expired"
