import os
from hmac import compare_digest

import pymysql
from flask import Flask, redirect, render_template_string, request, session, url_for
from werkzeug.security import check_password_hash


app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY")


class Database:
    def get_user(self, username):
        with pymysql.connect(
            host=os.environ.get("MYSQL_HOST", "127.0.0.1"),
            port=int(os.environ.get("MYSQL_PORT", "3306")),
            user=os.environ.get("MYSQL_USER", "flask_user"),
            password=os.environ.get("MYSQL_PASSWORD", ""),
            database="flask_auth",
            charset="utf8mb4",
            cursorclass=pymysql.cursors.DictCursor,
        ) as connection:
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT id, user_name, user_password FROM users WHERE user_name = %s",
                    (username,),
                )
                return cursor.fetchone()


db = Database()

LOGIN_FORM = """
<!doctype html>
<html lang="ru">
<head><meta charset="utf-8"><title>Вход</title></head>
<body>
<h1>Вход</h1>
{% if error %}<p role="alert">{{ error }}</p>{% endif %}
<form method="post">
    <p><label>Имя <input name="username" maxlength="64" required></label></p>
    <p><label>Пароль <input name="password" type="password" required></label></p>
    <button>Войти</button>
</form>
</body>
</html>
"""


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "GET":
        return render_template_string(LOGIN_FORM)

    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")
    if not username or not password:
        return render_template_string(LOGIN_FORM, error="Введите имя и пароль."), 400

    try:
        user = db.get_user(username)
    except pymysql.MySQLError:
        app.logger.exception("Ошибка запроса к MySQL")
        return render_template_string(LOGIN_FORM, error="База данных недоступна."), 503

    if user is None or not password_matches(user["user_password"], password):
        return render_template_string(LOGIN_FORM, error="Неверное имя или пароль."), 401

    session.clear()
    session["username"] = user["user_name"]
    return redirect(url_for("index"))


def password_matches(saved_password, password):
    if saved_password.startswith(("scrypt:", "pbkdf2:")):
        return check_password_hash(saved_password, password)
    return compare_digest(saved_password.encode("utf-8"), password.encode("utf-8"))


@app.get("/")
def index():
    username = session.get("username")
    if username is None:
        return redirect(url_for("login"))
    return render_template_string("<h1>Привет, {{ username }}!</h1>", username=username)


if __name__ == "__main__":
    app.run()
