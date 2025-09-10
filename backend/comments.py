# backend/comments.py
from flask import Blueprint, request, jsonify
from backend.db import db

bp = Blueprint("api", __name__, url_prefix="/api")

@bp.route("/tasks", methods=["GET"])
def list_tasks():
    from backend.models import Task
    tasks = Task.query.order_by(Task.created_at.desc()).all()
    return jsonify([t.to_dict() for t in tasks]), 200

@bp.route("/tasks", methods=["POST"])
def create_task():
    from backend.models import Task
    data = request.get_json() or {}
    title = (data.get("title") or "").strip()
    if not title:
        return jsonify({"error": "title is required"}), 400
    t = Task(title=title, description=data.get("description"))
    db.session.add(t)
    db.session.commit()
    return jsonify(t.to_dict()), 201

@bp.route("/tasks/<int:task_id>", methods=["GET"])
def get_task(task_id):
    from backend.models import Task
    t = Task.query.get_or_404(task_id)
    return jsonify(t.to_dict()), 200

@bp.route("/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    from backend.models import Task
    t = Task.query.get_or_404(task_id)
    data = request.get_json() or {}
    if "title" in data:
        title = (data.get("title") or "").strip()
        if not title:
            return jsonify({"error": "title is required"}), 400
        t.title = title
    if "description" in data:
        t.description = data.get("description")
    db.session.commit()
    return jsonify(t.to_dict()), 200

@bp.route("/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    from backend.models import Task
    t = Task.query.get_or_404(task_id)
    db.session.delete(t)
    db.session.commit()
    return "", 204

@bp.route("/tasks/<int:task_id>/comments", methods=["GET"])
def list_comments(task_id):
    from backend.models import Task, Comment
    Task.query.get_or_404(task_id)
    comments = Comment.query.filter_by(task_id=task_id).order_by(Comment.created_at.asc()).all()
    return jsonify([c.to_dict() for c in comments]), 200

@bp.route("/tasks/<int:task_id>/comments", methods=["POST"])
def create_comment(task_id):
    from backend.models import Task, Comment
    Task.query.get_or_404(task_id)
    data = request.get_json() or {}
    content = (data.get("content") or "").strip()
    if not content:
        return jsonify({"error": "content is required"}), 400
    c = Comment(task_id=task_id, content=content, author=data.get("author"))
    db.session.add(c)
    db.session.commit()
    return jsonify(c.to_dict()), 201

@bp.route("/comments/<int:comment_id>", methods=["GET"])
def get_comment(comment_id):
    from backend.models import Comment
    c = Comment.query.get_or_404(comment_id)
    return jsonify(c.to_dict()), 200

@bp.route("/comments/<int:comment_id>", methods=["PUT"])
def update_comment(comment_id):
    from backend.models import Comment
    c = Comment.query.get_or_404(comment_id)
    data = request.get_json() or {}
    if "content" in data:
        content = (data.get("content") or "").strip()
        if not content:
            return jsonify({"error": "content is required"}), 400
        c.content = content
    if "author" in data:
        c.author = data.get("author")
    db.session.commit()
    return jsonify(c.to_dict()), 200

@bp.route("/comments/<int:comment_id>", methods=["DELETE"])
def delete_comment(comment_id):
    from backend.models import Comment
    c = Comment.query.get_or_404(comment_id)
    db.session.delete(c)
    db.session.commit()
    return "", 204
