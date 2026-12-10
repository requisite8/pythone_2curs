from fastapi import FastAPI, status
from pydantic import BaseModel


app = FastAPI(title="Первое приложение на FastAPI")


class Item(BaseModel):
    name: str
    price: float


@app.get("/", summary="Проверить работу API")
def read_root():
    return {"message": "Привет, FastAPI!"}


@app.post("/items/", status_code=status.HTTP_201_CREATED, summary="Принять данные товара")
def create_item(item: Item) -> Item:
    return item
