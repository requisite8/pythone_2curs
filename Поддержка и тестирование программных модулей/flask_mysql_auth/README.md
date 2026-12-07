# Flask + MySQL. Авторизация

Выполните `schema.sql` в MySQL. Для работы приложения нужен пользователь MySQL с правом `SELECT` на `flask_auth.users`.

Из папки проекта в PowerShell выполните команды.

```powershell
python -m pip install -r requirements.txt
$env:MYSQL_USER = "flask_user"
$env:MYSQL_PASSWORD = "<пароль пользователя MySQL>"
$env:FLASK_SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"
python user.py
```

Откройте http://127.0.0.1:5000/login. Учебная запись из задания — `Vladimir Putin`, пароль `123456789`. После успешного входа откроется главная страница с приветствием. Если данные неверны или MySQL недоступен, форма покажет ошибку.

Учебная запись повторяет пример из задания. Приложение также умеет проверять хеши Werkzeug, которые следует использовать для реальных аккаунтов.
