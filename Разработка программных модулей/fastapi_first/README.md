# Первое приложение на FastAPI

`GET /` возвращает приветствие, а `POST /items/` принимает название и цену товара в JSON и возвращает полученные данные со статусом 201.

## Запуск

```powershell
python -m pip install -r requirements.txt
python -m uvicorn main:app
```

Откройте [Swagger UI](http://127.0.0.1:8000/docs). Для проверки POST нажмите **Try it out**, введите `{"name": "Книга", "price": 350}` и нажмите **Execute**.

![Страница Swagger UI с маршрутами GET и POST](openapi.png)

[Руководство FastAPI](https://fastapi.tiangolo.com/tutorial/first-steps/)
