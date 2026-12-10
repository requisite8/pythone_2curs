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
    post_tags = {post["id"]: [] for post in posts}
    for tag in db.execute(
        "SELECT post_id, name FROM post_tags JOIN tags ON tags.id = tag_id ORDER BY name"
    ):
        if tag["post_id"] in post_tags:
            post_tags[tag["post_id"]].append(tag["name"])
    return render_template(
        "blog/index.html", posts=posts, post_tags=post_tags, q=query, sort=sort, username=username
    )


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
    db = get_db()
    tags = db.execute("SELECT id, name FROM tags ORDER BY name").fetchall()
    selected_tags = set()
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        body = request.form.get("body", "")
        selected_tags = set(request.form.getlist("tag_ids"))
        tag_ids = {tag["id"] for tag in tags if str(tag["id"]) in selected_tags}
        if not title:
            flash("Введите заголовок.")
        elif len(tag_ids) != len(selected_tags):
            flash("Выберите теги из списка.")
        else:
            if post is None:
                post_id = db.execute(
                    "INSERT INTO post (title, body, author_id) VALUES (?, ?, ?)",
                    (title, body, g.user["id"]),
                ).lastrowid
            else:
                post_id = post["id"]
                db.execute(
                    "UPDATE post SET title = ?, body = ? WHERE id = ?",
                    (title, body, post_id),
                )
                db.execute("DELETE FROM post_tags WHERE post_id = ?", (post_id,))
            db.executemany(
                "INSERT INTO post_tags (post_id, tag_id) VALUES (?, ?)",
                [(post_id, tag_id) for tag_id in tag_ids],
            )
            db.commit()
            return redirect(url_for("blog.index"))
    elif post is not None:
        selected_tags = {
            str(tag["tag_id"]) for tag in db.execute(
                "SELECT tag_id FROM post_tags WHERE post_id = ?", (post["id"],)
            )
        }

    return render_template("blog/form.html", post=post, tags=tags, selected_tags=selected_tags)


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
