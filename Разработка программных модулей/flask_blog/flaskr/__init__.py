import os
from pathlib import Path

from flask import Flask

from . import auth, blog, db


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("FLASK_SECRET_KEY", "local-dev-key"),
        DATABASE=Path(app.instance_path) / "flaskr.sqlite",
    )
    if test_config is not None:
        app.config.update(test_config)

    Path(app.instance_path).mkdir(exist_ok=True)
    db.init_app(app)
    app.register_blueprint(auth.bp)
    app.register_blueprint(blog.bp)
    app.add_url_rule("/", endpoint="index")
    return app
