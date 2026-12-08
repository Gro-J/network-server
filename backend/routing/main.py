from fastapi import FastAPI

app = FastAPI()

# 기본 엔드포인트
@app.get("/")
def read_root():
    return {"message": "Hello, FastAPI"}

# 경로 파라미터
@app.get("/users/{user_id}/items/{item_name}")
def read_item(user_id,item_name):
    return {"user_id": user_id, "item_id": item_name}

# 쿼리 파라미터
@app.get("/items/")
def read_items(skip = 0, limit = 10):
    return {"skip": skip, "limit": limit}