from io import BytesIO
from pathlib import Path
from uuid import uuid4

import redis
from fastapi import FastAPI, File, HTTPException, Request, UploadFile, status
from fastapi.responses import HTMLResponse, Response
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from PIL import Image, UnidentifiedImageError
from pydantic import BaseModel, Field
from redis.backoff import NoBackoff
from redis.retry import Retry


BASE_DIR = Path(__file__).resolve().parent
UPLOAD_DIR = BASE_DIR / "uploads"
MAX_FILE_SIZE = 5 * 1024 * 1024

app = FastAPI(title="FastAPI CRUD")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=BASE_DIR / "templates")
redis_client = redis.Redis(
    host="127.0.0.1",
    port=6379,
    socket_connect_timeout=1,
    socket_timeout=1,
    retry=Retry(NoBackoff(), 0),
)


class Item(BaseModel):
    name: str = Field(min_length=1)
    price: float = Field(ge=0)


class SavedItem(Item):
    id: int


class User(BaseModel):
    name: str
    items: list[Item]


items: dict[int, SavedItem] = {}
next_id = 1


@app.get("/")
async def read_root():
    return {"message": "Привет, FastAPI!"}


@app.get("/items/")
async def list_items() -> list[SavedItem]:
    return list(items.values())


@app.post("/items/", status_code=status.HTTP_201_CREATED)
async def create_item(item: Item) -> SavedItem:
    global next_id
    saved = SavedItem(id=next_id, **item.model_dump())
    items[next_id] = saved
    next_id += 1
    return saved


@app.get("/items/{item_id}")
async def get_item(item_id: int) -> SavedItem:
    if item_id not in items:
        raise HTTPException(status_code=404, detail="Товар не найден.")
    return items[item_id]


@app.put("/items/{item_id}")
async def update_item(item_id: int, item: Item) -> SavedItem:
    if item_id not in items:
        raise HTTPException(status_code=404, detail="Товар не найден.")
    saved = SavedItem(id=item_id, **item.model_dump())
    items[item_id] = saved
    return saved


@app.delete("/items/{item_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_item(item_id: int) -> Response:
    if items.pop(item_id, None) is None:
        raise HTTPException(status_code=404, detail="Товар не найден.")
    return Response(status_code=204)


def catalog_context():
    try:
        redis_connected = redis_client.ping()
    except redis.RedisError:
        redis_connected = False

    return {
        "user": User(name="Студент", items=list(items.values())),
        "redis_connected": redis_connected,
    }


@app.get("/catalog", response_class=HTMLResponse)
def catalog(request: Request):
    return templates.TemplateResponse(request, "index.html", catalog_context())


@app.post("/upload", response_class=HTMLResponse)
def upload_image(request: Request, image: UploadFile = File(...)):
    data = image.file.read(MAX_FILE_SIZE + 1)
    context = catalog_context()
    if len(data) > MAX_FILE_SIZE:
        context["error"] = "Размер файла должен быть до 5 МБ."
        return templates.TemplateResponse(request, "index.html", context, status_code=413)

    try:
        with Image.open(BytesIO(data), formats=["PNG", "JPEG"]) as picture:
            extension = ".png" if picture.format == "PNG" else ".jpg"
            picture.verify()
    except (UnidentifiedImageError, OSError, SyntaxError, Image.DecompressionBombError):
        context["error"] = "Выберите изображение PNG или JPG."
        return templates.TemplateResponse(request, "index.html", context, status_code=415)

    UPLOAD_DIR.mkdir(exist_ok=True)
    name = uuid4().hex + extension
    (UPLOAD_DIR / name).write_bytes(data)
    context["saved"] = name
    return templates.TemplateResponse(request, "index.html", context, status_code=201)
