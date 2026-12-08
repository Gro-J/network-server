# FastAPI 백엔드 학습 포트폴리오

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.162-009688?logo=fastapi&logoColor=white)
![SQLAlchemy](https://img.shields.io/badge/SQLAlchemy-2.0-D71F00)
![MySQL](https://img.shields.io/badge/MySQL-8-4479A1?logo=mysql&logoColor=white)
![JWT](https://img.shields.io/badge/Auth-JWT%20%7C%20Session-000000)
![pytest](https://img.shields.io/badge/test-pytest-0A9EDC?logo=pytest&logoColor=white)

> 현대 부트캠프(2026.11 ~ 12) 동안 **FastAPI 기반 백엔드**를 단계별로 학습하고 구현한 기록입니다.
> 요청 한 줄이 라우팅 → 검증 → DB → 응답으로 이어지는 흐름을 직접 만들고, 인증·동시성·비동기까지 확장했습니다.

> 같은 기간에 진행한 소켓 기반 네트워크 실습은 [`../network_programming`](../network_programming), 메모 앱 프로젝트는 [`../fastapi_memo`](../fastapi_memo)에 있습니다.

---

## 1. 한눈에 보기

| 영역 | 학습·구현 내용 | 위치 |
|---|---|---|
| **FastAPI 기초** | 서버 기동, Path/Query 파라미터 라우팅, Jinja2 템플릿 렌더링 | `AIservice-fastapi_basic/step_start`, `step_routing`, `routing/` |
| **데이터 검증** | Pydantic 모델, 필드 검증, 정규식, Postman 검증, pytest 과제 | `AIservice-fastapi_basic/step_pydantic`, `pydantic/` |
| **MySQL 직접 연동** | PyMySQL로 회원 관리 CRUD (v1 단일 파일 → v2 계층 구조) | `fastapi/step_user_mysql` |
| **ORM** | SQLAlchemy 모델, `create_all`, `Depends(get_db)` 세션 주입, sessionmaker | `AIservice-fastapi_basic/step_orm_basic` |
| **재고 관리 시스템** | 상품 CRUD + 입출고 + 재고 상태 표시, JSON API와 HTML 화면 겸용 | `fastapi/stock` |
| **인증/인가** | 해싱, Basic Auth, JWT, Refresh Token 회전·재사용 감지, 세션 쿠키 | `AIservice-fastapi_basic/step_auth` |
| **동시성** | Thread, Lock(경쟁 상태), GIL, ThreadPoolExecutor, Queue, 코루틴 | `AIservice-fastapi_basic/step_thread` |
| **비동기 처리** | `async def`, 동기/비동기 성능 비교, 외부 API(httpx) 호출 | `AIservice-fastapi_basic/step_async` |
| **마이 메모 앱 (LAB 0~5)** | 라우팅 → DB CRUD → 회원가입·로그인(세션) → 내 메모만 보기 → fetch 화면 → 예외 처리까지 **6단계 메모 앱 완성** (36 커밋, STEP당 1커밋) | [`../fastapi_memo`](../fastapi_memo) |
| **API 테스트** | pytest + TestClient 자동 테스트, Postman 컬렉션 | 각 단계의 `test_*.py`, `postman/` |

---

## 2. 학습 로드맵

```
라우팅/템플릿 → Pydantic 검증 → MySQL(PyMySQL) → ORM(SQLAlchemy)
        → 재고관리 앱 → 인증(JWT·세션) → 쓰레드/동시성 → 비동기(async)
```

> 이와 별개로 **마이 메모 앱(LAB 0~5)** 을 단계별로 완성했습니다. → [2-6](#2-6-마이-메모-앱-lab-05--fastapi_memo)

### 2-1. 라우팅 · Pydantic
- Path/Query 파라미터, Jinja2 `TemplateResponse`로 HTML 응답 구현
- Pydantic 모델로 입력 검증 (`Memo`, `UserSignup`, `Order`, `Todo`)
- Todo CRUD(`POST/GET/PUT/DELETE`)와 페이지네이션(`skip`, `limit`) 구현 후 **pytest로 검증** (`pydantic/homework`)

### 2-2. 회원 관리 (MySQL) — v1 → v2 리팩터링
- **v1**: 한 파일에서 PyMySQL로 회원가입·목록·상세·비밀번호 수정·탈퇴 구현
- **v2**: 실무형 계층 구조로 분리

  ```
  app/
  ├─ config.py        # 환경변수(.env) 설정
  ├─ database.py      # DB 연결
  ├─ schemas.py       # Pydantic 스키마
  ├─ crud.py          # SQL 접근 계층
  ├─ services.py      # 업무 로직
  ├─ security.py      # 비밀번호 해싱
  └─ routers/         # api_users.py (JSON API) · pages.py (HTML 화면)
  ```
- DB 접속 정보를 코드에서 **`.env` 환경변수로 분리** (v1/v2/stock/orm 전체 적용, `.env`는 Git에서 제외)

### 2-3. 재고 관리 (`fastapi/stock`)
- 상품 등록·조회(검색)·가격 수정·입고·출고·삭제
- 재고 부족 시 출고 차단, 상품 코드 **정규식 검증**, 원화 포맷·재고 상태 표시용 **Jinja2 필터**
- 업무 로직을 함수로 분리해 **JSON API(Postman)와 HTML 화면이 공유**
- `lifespan`으로 서버 시작 시 테이블 자동 생성, `test_product.py`로 API·페이지 테스트

### 2-4. 인증·인가 (`step_auth`)
| 단계 | 내용 |
|---|---|
| 01 | 인코딩 vs 해싱, bcrypt 비밀번호 해싱 |
| 02 | HTTP Basic 인증 |
| 03~04 | JWT 구조 이해·검증, JWT 기반 로그인 API, 권한(role)별 인가 |
| 05 | **Refresh Token 회전(rotation) + 재사용 탈취 감지(token family 폐기)**, 로그아웃 |
| 05~06 | 세션 쿠키 인증 (itsdangerous 서명) |
| 07 | 종합: 로그인한 사용자의 메모 앱 |

- Postman 컬렉션에 **13단계 자동 시나리오**(정상 로그인 → 재발급 → 재사용 감지 → 변조 토큰 거부 → 로그아웃 후 재사용 등)를 구성해 검증

### 2-5. 쓰레드 · 비동기
- 쓰레드 기본, 인자 전달·결과 수집, **경쟁 상태와 Lock**, **GIL(CPU vs I/O) 비교**, `ThreadPoolExecutor`, `Queue` 생산자-소비자
- FastAPI `def` vs `async def` 엔드포인트 동작 차이 확인 (`07_fastapi_threadpool`)
- **종합 과제 — 한정 수량 주문 처리**: 재고 15개에 주문 20건을 5개 워커로 처리, Lock 사용 시 `성공 15 / 품절 5 / 재고 0`, 미사용 시 재고가 음수가 되는 것을 비교
- 비동기: 코루틴 기초, `async` 엔드포인트, 동기·비동기 벤치마크, httpx 외부 API 호출, 헬스체크 실습(+pytest)

### 2-6. 마이 메모 앱 (LAB 0~5) — `fastapi_memo`

빈 FastAPI 서버에서 시작해 **DB 저장 → 회원가입·로그인 → 사용자별 메모 → 웹 화면 → 예외 처리**까지 하나의 앱을 6단계로 키웠습니다. 각 LAB의 `TODO`를 채우고 `check_lab.py` 자동 점검을 **전 단계 통과**했으며, STEP 하나당 커밋 하나로 기록했습니다.

| LAB | 주제 | 구현한 것 | 점검 |
|:-:|---|---|:-:|
| 0 | FastAPI 시작 | `GET /about`(JSON), `GET /`(Jinja2), `/hello/{name}?age=`(경로·쿼리 매개변수) | 3/3 |
| 1 | DB 연결·CRUD | `Memo` 모델, Pydantic 스키마, `get_db` 세션 의존성, 생성·조회·수정·삭제(없으면 404) | 7/7 |
| 2 | 회원가입·로그인 | `SessionMiddleware`, bcrypt 해시·검증, `User` 모델, `/signup` `/login`(실패 401) `/logout` `/me` | 6/6 |
| 3 | 내 메모만 보기 | `memo.user_id` 외래 키·relationship, `get_current_user` 의존성, 소유자 조건으로 수정·삭제 제한(남의 메모 404) | 6/6 |
| 4 | 화면 붙이기 | JavaScript `fetch`로 로그인·가입·메모 추가·수정·삭제·로그아웃 호출, 헤더에 사용자 이름 표시 | 3/3 |
| 5 | 예외 처리 | 중복 가입 400, `commit` 실패 시 rollback + 500, 로그인 실패 메시지, 비로그인 303 리다이렉트, 응답 상태 코드별 화면 처리 | 5/5 |

- **설계 포인트**: 로그인 확인을 `get_current_user` 의존성 하나로 묶어 중복 제거, 비밀번호는 해시로만 저장, 로그인 실패 시 아이디/비밀번호 오류를 구분해 알려 주지 않음(보안)
- **DB 설정**: `.env`의 `DATABASE_URL`을 `python-dotenv`로 읽어 MySQL에 저장하고, `.env`가 없으면 SQLite로 동작 (접속 정보는 Git에 올리지 않음)
- **최종 스키마**: `users` 1 : N `memo` (`memo.user_id` → `users.id`)
- 상세 설명·실행 결과 화면: [`../fastapi_memo/README.md`](../fastapi_memo/README.md)

---

## 3. 폴더 구조

```
backend/
├─ README.md
├─ requirements.txt                 # 전체 공용 의존성
├─ AIservice-fastapi_basic/         # 단계별 학습 코드 (수업 저장소 기반)
│  ├─ step_start/                   #  FastAPI 시작
│  ├─ step_routing/                 #  라우팅
│  ├─ step_pydantic/                #  Pydantic 검증
│  ├─ step_orm_basic/               #  SQLAlchemy ORM (01~05) + sql/setup.sql
│  ├─ step_user_mysql/              #  회원관리 + Postman 컬렉션 + schema.sql
│  ├─ step_auth/                    #  인증/인가 (01~07), 수업교안(HTML)
│  ├─ step_thread/                  #  쓰레드·코루틴 (01~08, 10)
│  ├─ step_async/                   #  비동기 (01~05) + pytest
│  └─ product_v1/                   #  재고관리 v1 (학생용/강사용)
├─ fastapi/                         # 직접 구현·정리한 앱
│  ├─ main.py
│  ├─ step_user_mysql/              #  회원관리 v1(단일), v2(app/ 계층 구조)
│  ├─ stock/                        #  재고관리 앱 + test_product.py
│  └─ templates/                    #  Jinja2 템플릿
├─ pydantic/                        # Pydantic 실습 + homework(pytest)
├─ routing/                         # 라우팅 실습
└─ lab/student/                     # 메모 앱 LAB (정답본 + *_template 원본)
```

---

## 4. 실행 방법

```bash
# 1) 가상환경 · 의존성
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

# 2) (DB 사용 단계) .env 작성 — 예시는 .env.example 참고
cp fastapi/stock/.env.example fastapi/stock/.env   # 접속 정보 수정

# 3) 서버 실행 (예: 재고 관리)
cd fastapi/stock && uvicorn main:app --reload
#   → http://127.0.0.1:8000/docs  (Swagger UI)

# 4) 테스트
pytest                                # 단계 폴더에서 실행
```

---

## 5. 배운 점 · 트러블슈팅

- **환경변수 분리**: 코드에 DB 비밀번호를 두지 않고 `.env` + `.gitignore`로 관리, 저장소에는 `.env.example`만 공개 (메모 앱 LAB 1~5도 `python-dotenv`로 `DATABASE_URL`을 읽도록 통일)
- **세션 인증 설계**: 로그인 확인 로직을 `get_current_user` 의존성으로 분리하고, 수정·삭제는 `Memo.user_id == 나` 조건으로 조회해 타인 메모의 존재 여부도 숨김(404)
- **예외 처리**: 중복 가입(400), 저장 실패 시 `rollback` 후 500, 화면에서는 `fetch`가 오류 응답에도 `catch`로 가지 않는다는 점을 알고 `response.status`로 분기
- **Refresh Token 회전**: 한 번 쓴 토큰의 재사용을 감지하면 같은 family 전체를 폐기하도록 구현. 이 과정에서 `jti` 키 오타, `revoke_family`의 `reason` 키 오타 같은 **버그를 테스트로 찾아 수정**
- **회원 관리**: 상세 조회·탈퇴 처리의 오류와 응답 메시지를 수정하고 v2에서 계층 분리로 책임 분리
- **동시성**: Lock 유무에 따른 결과 차이를 직접 실행해 확인하며 임계 구역을 최소화하는 방법 고민
- **구조화**: 평면 구조의 코드를 `fastapi/` 아래로 정리하는 리팩터링 경험

---

## 6. 참고

- 수업 자료(`step_*` 교안, 템플릿)는 강사 저장소 [`thatzcool/AIservice-fastapi_basic`](https://github.com/thatzcool/AIservice-fastapi_basic)을 기반으로 하며, 각 단계의 `TODO`를 채워 구현했습니다.
- 메모 앱(LAB 0~5) 프로젝트 코드와 실행 결과 화면은 [`../fastapi_memo`](../fastapi_memo)를 참고하세요. 템플릿은 강사 저장소 [`thatzcool/fastapi_memo`](https://github.com/thatzcool/fastapi_memo)를 기반으로 합니다.
