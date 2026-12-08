# Python TCP 네트워크 프로그래밍 포트폴리오

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Dependencies](https://img.shields.io/badge/dependencies-none%20(stdlib%20only)-2ea44f)
![Protocol](https://img.shields.io/badge/TCP%20%7C%20UDP-socket-1f5fbf)

> `requests.get()` 한 줄 뒤에서 일어나는 일(DNS → TCP 연결 → 요청 → 응답 → 종료)을
> **표준 라이브러리 `socket`만으로** 직접 구현하며 배운 네트워크 프로그래밍 기록입니다.
> 외부 패키지 설치 없이 `socket`, `threading`, `struct`, `subprocess`만 사용합니다.

> FastAPI 백엔드 학습은 [`../backend`](../backend)에 있습니다.

---

## 1. 한눈에 보기

| 교시 | 주제 | 구현한 것 |
|---|---|---|
| LAB 1 | 소켓 기초 | 소켓으로 직접 HTTP 요청 전송(`raw_http_client`), 내 IP·임시 포트 확인(`my_network_info`) |
| LAB 2 | Echo 서버/클라이언트 | `socket → bind → listen → accept → recv/send → close` 흐름, 리스닝/연결 소켓 구분, `netstat` 확인 |
| LAB 3 | 프로토콜 설계 | TCP 스트림에 **메시지 경계가 없음**을 확인하고 줄바꿈(`\n`) 프로토콜로 해결, 명령어 서버/클라이언트 |
| LAB 4 | 멀티 클라이언트 | blocking 한계를 **스레드**로 해결, 연결 종료(`b''`/RST)·timeout·Lock 처리, 부하 테스트 |
| LAB 5 | 채팅 서버 | broadcast 채팅 서버, 송·수신 스레드를 분리한 클라이언트 |
| LAB 6 | 점검 도구·UDP | `connect_ex` 포트 점검기(OPEN/CLOSED/FILTERED), DNS→PING→PORT 아침 점검 스크립트, UDP Echo |
| 과제 1 | 헬스체크 | `socket`만으로 사내 웹서버 목록의 **UP/WARN/DOWN** 판정과 응답 시간 표 출력 |
| 과제 2 | 재고 조회 서버 | 줄 단위 프로토콜(`STOCK/IN/OUT/LIST/QUIT`)을 구현한 TCP 재고 서버·클라이언트 + 자동 채점 |

---

## 2. 핵심 학습 내용

- **TCP 스트림 이해**: `send` 한 번 = `recv` 한 번이 아님 → 버퍼링(`LineReader`)으로 줄 단위 메시지 복원
- **서버 구조**: 리스닝 소켓과 연결 소켓의 차이, `bind`/`listen`/`accept`, 포트 재사용
- **동시성**: 스레드 기반 멀티 클라이언트, 공유 자원 보호(Lock)
- **오류 처리**: 연결 거부, DNS 실패, timeout, 상대방 종료(`b''`)와 RST 구분
- **프로토콜 설계**: 요청/응답 형식 정의, `OK`/`ERR` 응답 규약, 입력 검증(대소문자 무시, 수량 1 이상 정수)
- **운영 관점 도구**: 포트 상태 판별, 장애 원인을 DNS → 연결 → 응답 단계로 나눠 진단
- **TCP vs UDP**: 같은 Echo를 두 방식으로 구현해 연결 유무 차이 비교

### 대표 구현 — 물류센터 재고 조회 서버 (`task/task2`)

```
요청                  응답
STOCK A100            OK A100 USB케이블 30
IN A100 20            OK A100 30 -> 50
OUT B200 99           ERR 재고 부족: B200 현재 8, 요청 99
LIST                  OK A100=45, B200=8, C300=0
QUIT                  OK BYE
```
- 상품 코드 대소문자 무시, 재고 5개 이하 시 `(재고 부족 경고)` 부가
- `test_stock.py`로 프로토콜 동작을 자동 검증

### 대표 구현 — 아침 헬스체크 (`task/task1`)

| 판정 | 기준 |
|---|---|
| UP | 상태 코드 200~399 |
| WARN | 상태 코드 400~599 (서버는 응답함) |
| DOWN | DNS 실패 · 연결 거부 · 시간 초과 |

---

## 3. 폴더 구조

```
network_programming/
├─ README.md
├─ lab/student/
│  ├─ lab1_socket_basics/     # raw_http_client.py, my_network_info.py
│  ├─ lab2_echo/              # echo_server.py, echo_client.py
│  ├─ lab3_protocol/          # protocol.py, command_server/client.py, stream_demo.py
│  ├─ lab4_multi_client/      # threaded_echo_server.py, load_test.py
│  ├─ lab5_chat/              # chat_server.py, chat_client.py, protocol.py
│  └─ lab6_tools/             # port_checker.py, morning_check.py, udp_echo_server/client.py
└─ task/
   ├─ task1/health_check.py   # 웹서버 헬스체크
   └─ task2/                  # stock_server.py, stock_client.py, protocol.py, test_stock.py
```
각 LAB 폴더의 `LAB.md`에 목표와 진행 방법이 정리되어 있습니다.

---

## 4. 실행 방법

```bash
# Echo 서버 (LAB 2) — 터미널 A / B
python lab/student/lab2_echo/echo_server.py
python lab/student/lab2_echo/echo_client.py

# 헬스체크 (과제 1) — 테스트용 웹서버를 먼저 띄움
python -m http.server 8080
python task/task1/health_check.py

# 재고 서버 (과제 2)
python task/task2/stock_server.py       # 터미널 A
python task/task2/stock_client.py       # 터미널 B (직접 입력)
python task/task2/test_stock.py         # 자동 채점
```
Python 3.10+ 만 있으면 되고 별도 설치는 필요 없습니다.

---

## 5. 참고

- 실습 템플릿은 강사 저장소 [`thatzcool/network_programming`](https://github.com/thatzcool/network_programming)을 기반으로 하며, 각 실습의 `TODO`를 직접 채워 구현했습니다.
