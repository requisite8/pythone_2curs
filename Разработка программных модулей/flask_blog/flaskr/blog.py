from flask import Blueprint, abort, flash, g, redirect, render_template, request, url_for

from .auth import login_required
from .db import get_db


bp = Blueprint("blog", __name__)


def show_posts(username=None):
    query = request.args.get("q", "").strip()
    sort = request.args.get("sort", "new")
    direction = "ASC" if sort == "old" else "DESC"
    db = get_db()
    author_id = None
    if username is not None:
        author = db.execute(
            "SELECT id FROM user WHERE username = ?", (username,)
        ).fetchone()
        if author is None:
            abort(404)
        author_id = author["id"]

    pattern = query.replace("!", "!!").replace("%", "!%").replace("_", "!_")
    posts = db.execute(
        f"""
        SELECT p.*, u.username,
               (SELECT COUNT(*) FROM likes WHERE post_id = p.id) AS like_count,
               EXISTS(
                   SELECT 1 FROM likes WHERE post_id = p.id AND user_id = ?
               ) AS liked
        FROM post AS p
        JOIN user AS u ON u.id = p.author_id
        WHERE p.title LIKE ? ESCAPE '!' AND (? IS NULL OR p.author_id = ?)
        ORDER BY p.created {direction}, p.id {direction}
        """,
        (g.user["id"] if g.user else None, f"%{pattern}%", author_id, author_id),
    ).fetchall()
    return render_template("blog/index.html", posts=posts, q=query, sort=sort, username=username)


@bp.get("/")
def index():
    return show_posts()


@bp.get("/user/<path:username>")
def user(username):
    return show_posts(username)


def get_post(id, check_author=True):
    post = get_db().execute("SELECT * FROM post WHERE id = ?", (id,)).fetchone()
    if post is None:
        abort(404)
    if check_author and post["author_id"] != g.user["id"]:
        abort(403)
    return post


@bp.route("/create", methods=["GET", "POST"])
@login_required
def create():
    return save_post()


@bp.route("/<int:id>/update", methods=["GET", "POST"])
@login_required
def update(id):
    return save_post(get_post(id))


def save_post(post=None):
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        body = request.form.get("body", "")
        tags = request.form.get("tags", "")
        if not title:
            flash("Введите заголовок.")
        else:
            db = get_db()
            if post is None:
                db.execute(
                    "INSERT INTO post (title, body, tags, author_id) VALUES (?, ?, ?, ?)",
                    (title, body, tags, g.user["id"]),
                )
            else:
                db.execute(
                    "UPDATE post SET title = ?, body = ?, tags = ? WHERE id = ?",
                    (title, body, tags, post["id"]),
                )
            db.commit()
            return redirect(url_for("blog.index"))

    return render_template("blog/form.html", post=post)


@bp.post("/like/<int:id>")
@login_required
def like(id):
    get_post(id, check_author=False)
    db = get_db()
    db.execute(
        "INSERT OR IGNORE INTO likes (post_id, user_id) VALUES (?, ?)",
        (id, g.user["id"]),
    )
    db.commit()
    return redirect(url_for("blog.index"))


@bp.post("/<int:id>/delete")
@bp.post("/delete/<int:id>")
@login_required
def delete(id):
    get_post(id)
    db = get_db()
    db.execute("DELETE FROM post WHERE id = ?", (id,))
    db.commit()
    return redirect(url_for("blog.index"))
