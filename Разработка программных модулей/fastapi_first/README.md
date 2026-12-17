# FastAPI CRUD

Учебное приложение с товарами. Маршруты написаны по примеру CRUD из GeeksforGeeks. Форма загрузки работает через шаблон Jinja2, а оформление подключено из папки `static`.

## Запуск

```powershell
python -m pip install -r requirements.txt
python -m uvicorn main:app
```

## Как проверить

1. Откройте [Swagger UI](http://127.0.0.1:8000/docs). Создайте товар через `POST /items/` с телом `{"name":"Книга","price":350}` и запомните его `id`.
2. Вызовите `GET /items/` и `GET /items/{item_id}`. Измените товар через `PUT /items/{item_id}` с новым телом, затем удалите его через `DELETE /items/{item_id}`. После удаления запрос по этому ID вернёт 404.
3. Откройте [каталог](http://127.0.0.1:8000/catalog), выберите PNG или JPG до 5 МБ и нажмите «Загрузить». После загрузки страница покажет имя сохранённого файла. Файл появится в папке `uploads/`.

Товары хранятся в памяти и сбрасываются после перезапуска. Загруженные изображения сохраняются на диске.

[Пример CRUD на GeeksforGeeks](https://www.geeksforgeeks.org/python/creating-first-rest-api-with-fastapi/)
