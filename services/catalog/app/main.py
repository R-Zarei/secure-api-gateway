from fastapi import FastAPI, HTTPException
from .items import items


app = FastAPI(
    title="Catalog Service",
    description="API for accessing catalog items",
    version="1.0.0"
)

@app.get("/health")
def health_check():
    return {"status": "OK"}


@app.get("/items")
def get_items():
    return list(items.values())

@app.get("/items/{item_id}")
def get_item(item_id: int):
    item = items.get(item_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Item not found")
    return item
