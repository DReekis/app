# backend/app.py
from flask import Flask
from backend.db import db

def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=False)
    app.config.update({
        "SQLALCHEMY_DATABASE_URI": "sqlite:///dev.db",
        "SQLALCHEMY_TRACK_MODIFICATIONS": False,
    })
    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    # import blueprint after db init to avoid cycles
    from backend.comments import bp as api_bp
    app.register_blueprint(api_bp)

    @app.route("/")
    def root():
        return {"ok": True}

    return app

if __name__ == "__main__":
    app = create_app()
    with app.app_context():
        import backend.models
        db.create_all()
    app.run(debug=True, port=5000)
