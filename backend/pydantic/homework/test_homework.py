from fastapi.testclient import TestClient
from main import app, todo_db

c = TestClient(app)

def show(r): print(r.status_code, r.json() if "json" in r.headers["content-type"] else "(html)")

show(c.post("/memos/", json={"title": "장보기", "content": "우유, 계란 사기", "is_important": True}))
show(c.post("/memos/", json={"title": "회의록", "content": "주간 회의 정리"}))
show(c.post("/memos/", json={"content": "제목 없음"}))
show(c.post("/users/signup", json={"username": "hong", "email": "hong@example.com", "password": "pass1234", "age": 25}))
show(c.post("/users/signup", json={"username": "kim", "email": "k@e.com", "password": "pw", "age": "스물"}))
show(c.post("/orders/", json={"product_name": "키보드", "price": 30000, "quantity": 2}))
show(c.post("/orders/", json={"product_name": "키보드", "price": 30000, "quantity": 2, "coupon_code": "WELCOME10"}))
show(c.post("/orders/", json={"product_name": "마우스", "price": 15000, "quantity": 1.5}))
m = {"title": "장보기(수정)", "content": "우유, 계란, 빵 사기", "is_important": False}
show(c.put("/memos/1", json=m))
show(c.put("/memos/abc", json=m))
todo_db.clear()
for t in [{"task": "FastAPI 복습", "priority": 1}, {"task": "과제 제출"}, {"task": "운동하기", "priority": 5, "done": True}]:
    show(c.post("/todos/", json=t))
show(c.get("/todos/"))
show(c.get("/todos/?skip=1&limit=1"))
show(c.get("/todos/0"))
show(c.get("/todos/99"))
print("--- 도전 과제")
show(c.put("/todos/1", json={"task": "과제 제출 완료", "done": True}))
show(c.put("/todos/99", json={"task": "x"}))
r = c.get("/todos/page"); print(r.status_code, "과제 제출 완료" in r.text, "FastAPI 복습" in r.text)
show(c.delete("/todos/0"))
show(c.delete("/todos/99"))
show(c.get("/todos/"))
