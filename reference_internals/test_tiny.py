# test_tiny.py
from tiny_fastapi import TinyFastAPI
from pydantic import BaseModel
import uvicorn

app = TinyFastAPI()

# --- User Code ---
class Item(BaseModel):
    name: str
    price: float

@app.post("/items/")
async def create_item(item: Item):
    return {"message": f"Created item {item.name} at ${item.price}"}

@app.get("/")
async def home():
    return {"message": "Hello from TinyFastAPI"}

if __name__ == "__main__":
    print("Running TinyFastAPI on http://127.0.0.1:8007")
    # We need to expose the Starlette app
    starlette_app = app.as_app()
    uvicorn.run(starlette_app, host="127.0.0.1", port=8007)
