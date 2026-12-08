# =====================================================================
#  [쓰레드 06] Queue — 생산자 · 소비자 패턴  (학생용)
# =====================================================================
#  📌 주문 접수(생산자 1명)가 큐에 넣고, 요리사(소비자 3명)가 꺼내서 처리
#
#  📚 작업 순서 : TODO 1 → 4
#  ▶ 실행 : python 06_queue_producer_consumer.py
#  ✅ 완성 기준 : 주문 9개 처리 · 약 0.9초 · 요리사 3명이 3개씩 나눠 처리
# =====================================================================
import queue
import threading
import time

orders: queue.Queue = queue.Queue()     # 내부에 Lock이 있어 여러 쓰레드가 안전하게 사용
done_log = []
log_lock = threading.Lock()


def cook() -> None:
    """소비자"""
    name = threading.current_thread().name
    while True:
        # TODO 1:
        #   ① order = orders.get()          ← 비어 있으면 들어올 때까지 기다림
        #   ② order가 None이면 (종료 신호) orders.task_done() 후 break
        #   ③ time.sleep(0.3)               ← 요리 시간
        #   ④ with log_lock: done_log.append((order, name))
        #   ⑤ print(f"  🍳 {name}: {order} 완료")
        #   ⑥ orders.task_done()            ← "하나 처리 끝" 알림 (빠뜨리면 join이 영원히 대기!)
        order = orders.get()
        if order is None:
            orders.task_done()
            break
        time.sleep(0.3)
        with log_lock:
            done_log.append((order, name))
        print(f"  🍳 {name}: {order} 완료")
        orders.task_done()


def take_orders() -> None:
    """생산자"""
    # TODO 2: "주문1" ~ "주문9" 를 orders.put() 으로 넣고 접수 메시지 출력
    for i in range(1, 10):
        orders.put(f"주문{i}")
        print(f"  📝 주문{i} 접수")


start = time.perf_counter()
# TODO 3: 요리사 쓰레드 3개 생성 (name="요리사1"~"요리사3") 후 start
chefs = [threading.Thread(target=cook, name=f"요리사{i}") for i in range(1, 4)]
for chef in chefs:
    chef.start()

take_orders()
# TODO 4:
#   ① orders.join()                       ← 넣은 주문이 모두 task_done 될 때까지 대기
#   ② 요리사 수만큼 orders.put(None)       ← 종료 신호
#   ③ 모든 요리사 join()
orders.join()
for _ in chefs:
    orders.put(None)
for chef in chefs:
    chef.join()

print(f"\n  처리한 주문 {len(done_log)}개  ⏱ {time.perf_counter() - start:.2f}초")


# ---------------------------------------------------------------------
# 🤔 생각해 보기
#   1) ⑥ task_done()을 빠뜨리면 어떻게 될까?
#   2) 종료 신호(None)를 요리사 수보다 적게 넣으면?
#   3) FastAPI의 쓰레드 풀도 내부적으로 "일을 넣고 → 일꾼이 꺼내 가는" 구조다.
#      ThreadPoolExecutor와 이 예제의 공통점은?
#
# 💡 답변
#   1) task_done()을 빠뜨리면?
#      Queue는 put() 할 때마다 "미완료 작업 수"를 +1, task_done() 할 때마다 -1 한다.
#      task_done()을 호출하지 않으면 이 카운터가 0이 되지 않아서
#      메인의 orders.join()이 영원히 대기한다 (프로그램이 끝나지 않고 멈춤, 데드락과 유사).
#      요리사들은 모든 주문을 처리했어도 메인이 종료 신호(None)를 보내는 단계까지 못 가므로
#      요리사 쓰레드도 get()에서 계속 블로킹된다.
#
#   2) 종료 신호(None)를 요리사 수보다 적게 넣으면?
#      None 하나는 요리사 한 명만 종료시킨다 (꺼내 간 쓰레드가 break 하므로).
#      예: 요리사 3명인데 None을 2개만 넣으면 2명만 종료되고,
#      남은 1명은 빈 큐에서 orders.get()으로 영원히 대기한다.
#      → 마지막 chef.join()에서 메인이 멈추고, 프로그램이 종료되지 않는다.
#      (그래서 "요리사 수만큼" None을 넣어야 한다.)
#
#   3) ThreadPoolExecutor와 공통점
#      - 둘 다 "생산자 → 작업 큐 → 소비자(워커 쓰레드)" 구조다.
#        submit()은 큐에 put() 하는 것이고, 워커 쓰레드는 큐에서 get() 해서 실행한다.
#      - 쓰레드를 미리 정해진 수만큼만 만들어 재사용한다 (요청마다 새로 만들지 않음).
#        작업이 워커 수보다 많으면 큐에서 순서대로 기다린다.
#      - 내부 큐가 Lock으로 보호되어 여러 쓰레드가 안전하게 꺼내 간다.
#      - 종료할 때 워커에게 종료 신호를 보내고 join 하는 흐름(shutdown)도 같다.
#      즉 ThreadPoolExecutor는 이 예제의 Queue + 요리사 쓰레드 + None 종료 신호를
#      표준 라이브러리가 대신 관리해 주는 것이다.
# ---------------------------------------------------------------------
