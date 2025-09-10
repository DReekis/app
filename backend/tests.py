# backend/tests.py
import pytest
from backend.app import create_app, db
from backend.models import Task, Comment

@pytest.fixture
def app():
    cfg = {
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "SQLALCHEMY_TRACK_MODIFICATIONS": False,
    }
    app = create_app(test_config=cfg)
    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()

@pytest.fixture
def client(app):
    return app.test_client()

def create_task_via_model():
    t = Task(title="t1", description="d1")
    db.session.add(t)
    db.session.commit()
    return t

def test_comment_crud_flow(client, app):
    with app.app_context():
        task = create_task_via_model()

    # create comment
    r = client.post(f"/api/tasks/{task.id}/comments", json={"content": "hello", "author": "me"})
    assert r.status_code == 201
    created = r.get_json()
    assert created["content"] == "hello"
    cid = created["id"]

    # list comments
    r = client.get(f"/api/tasks/{task.id}/comments")
    assert r.status_code == 200
    arr = r.get_json()
    assert any(c["id"] == cid for c in arr)

    # get comment
    r = client.get(f"/api/comments/{cid}")
    assert r.status_code == 200

    # update comment
    r = client.put(f"/api/comments/{cid}", json={"content": "updated"})
    assert r.status_code == 200
    assert r.get_json()["content"] == "updated"

    # delete comment
    r = client.delete(f"/api/comments/{cid}")
    assert r.status_code == 204

    # ensure gone
    r = client.get(f"/api/comments/{cid}")
    assert r.status_code == 404

def test_create_comment_requires_content(client, app):
    with app.app_context():
        task = create_task_via_model()
    r = client.post(f"/api/tasks/{task.id}/comments", json={"content": ""})
    assert r.status_code == 400
