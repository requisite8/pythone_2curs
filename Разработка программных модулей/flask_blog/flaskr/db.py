import sqlite3

import click
from flask import current_app, g
from flask.cli import with_appcontext


def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")
    return g.db


def close_db(error=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()


@click.command("init-db")
@with_appcontext
def init_db():
    db = get_db()
    with current_app.open_resource("schema.sql") as schema:
        db.executescript(schema.read().decode("utf-8"))

    columns = db.execute("PRAGMA table_info(post)").fetchall()
    if any(column["name"] == "tags" for column in columns):
        with db:
            db.execute("BEGIN IMMEDIATE")
            columns = db.execute("PRAGMA table_info(post)").fetchall()
            if any(column["name"] == "tags" for column in columns):
                for post in db.execute("SELECT id, tags FROM post").fetchall():
                    for name in (post["tags"] or "").split(","):
                        name = name.strip()
                        if name:
                            db.execute("INSERT OR IGNORE INTO tags (name) VALUES (?)", (name,))
                            db.execute(
                                "INSERT OR IGNORE INTO post_tags (post_id, tag_id)"
                                " SELECT ?, id FROM tags WHERE name = ?",
                                (post["id"], name),
                            )
                db.execute("ALTER TABLE post DROP COLUMN tags")

    db.commit()
    click.echo("База готова.")


def init_app(app):
    app.teardown_appcontext(close_db)
    app.cli.add_command(init_db)
