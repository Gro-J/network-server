# Pydantic 실무 과제 (과제 1~5 + 도전 과제)
# 실행: uvicorn main:app --reload  (homework 폴더에서)
from typing import Optional

from fastapi import FastAPI, HTTPException, Request
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

app = FastAPI()
templates = Jinja2Templates(directory="templates")


# ---------------------------------------------------------------
# 과제 1. 메모 등록
# ---------------------------------------------------------------
class Memo(BaseModel):
    title: str
    content: str
    is_important: Optional[bool] = None


@app.post("/memos/")
def create_memo(memo: Memo):
    return {"memo": memo.model_dump()}


# ---------------------------------------------------------------
# 과제 2. 회원가입 (password는 응답에서 제외)
# ---------------------------------------------------------------
class UserSignup(BaseModel):
    username: str
    email: str
    password: str
    age: int
    marketing_agree: bool = False


@app.post("/users/signup")
def signup(user: UserSignup):
    return {
        "message": f"{user.username}님, 가입을 환영합니다!",
        "user": {
            "username": user.username,
            "email": user.email,
            "age": user.age,
            "marketing_agree": user.marketing_agree,
        },
    }


# ---------------------------------------------------------------
# 과제 3. 주문 금액 계산
# ---------------------------------------------------------------
class Order(BaseModel):
    product_name: str
    price: float
    quantity: int
    coupon_code: Optional[str] = None


@app.post("/orders/")
def create_order(order: Order):
    total_price = order.price * order.quantity
    discount = total_price * 0.1 if order.coupon_code == "WELCOME10" else 0
    return {
        "product_name": order.product_name,
        "quantity": order.quantity,
        "total_price": total_price,
        "discount": discount,
        "final_price": total_price - discount,
    }


# ---------------------------------------------------------------
# 과제 4. 메모 수정 (경로 매개변수 + 바디)
# ---------------------------------------------------------------
class MemoUpdate(BaseModel):
    title: str
    content: str
    is_important: Optional[bool] = None


@app.put("/memos/{memo_id}")
def update_memo(memo_id: int, memo: MemoUpdate):
    return {"memo_id": memo_id, "updated_memo": memo.model_dump()}


# ---------------------------------------------------------------
# 과제 5. To-Do 관리
# ---------------------------------------------------------------
class Todo(BaseModel):
    task: str
    priority: int = 3
    done: bool = False


todo_db: list[dict] = []


@app.post("/todos/")
def create_todo(todo: Todo):
    todo_db.append(todo.model_dump())
    return {"todo_id": len(todo_db) - 1, "todo": todo_db[-1]}


@app.get("/todos/")
def list_todos(skip: int = 0, limit: int = 10):
    return {"total": len(todo_db), "todos": todo_db[skip : skip + limit]}


# 도전 과제: HTML 화면. "/todos/{todo_id}"보다 먼저 정의해야
# "page"가 todo_id(int)로 해석되어 422가 나는 것을 막을 수 있다.
@app.get("/todos/page")
def todos_page(request: Request):
    return templates.TemplateResponse(
        request, "todos.html", {"todos": list(enumerate(todo_db))}
    )


@app.get("/todos/{todo_id}")
def get_todo(todo_id: int):
    if 0 <= todo_id < len(todo_db):
        return {"todo_id": todo_id, "todo": todo_db[todo_id]}
    return {"error": f"{todo_id}번 할 일이 없습니다."}


# 도전 과제: 수정 / 삭제 (없는 번호는 404)
@app.put("/todos/{todo_id}")
def update_todo(todo_id: int, todo: Todo):
    if not 0 <= todo_id < len(todo_db):
        raise HTTPException(status_code=404, detail=f"{todo_id}번 할 일이 없습니다.")
    todo_db[todo_id] = todo.model_dump()
    return {"todo_id": todo_id, "todo": todo_db[todo_id]}


@app.delete("/todos/{todo_id}")
def delete_todo(todo_id: int):
    if not 0 <= todo_id < len(todo_db):
        raise HTTPException(status_code=404, detail=f"{todo_id}번 할 일이 없습니다.")
    # 주의: 리스트 인덱스가 id이므로 삭제하면 뒤 항목들의 번호가 하나씩 당겨진다.
    deleted = todo_db.pop(todo_id)
    return {"message": f"{todo_id}번 할 일을 삭제했습니다.", "deleted": deleted}
