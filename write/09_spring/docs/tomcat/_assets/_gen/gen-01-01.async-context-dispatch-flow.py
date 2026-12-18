# 사실 출처: Jakarta Servlet 6.0 §2.3.3.3·§9.7 + Spring Framework 6.1.4 WebAsyncManager·DispatcherServlet + Tomcat 10.1.63 AsyncContextImpl
# 타입 스펙: type-sequence
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W = 960
LANE_W = 160
NAMES = [
    ("클라이언트", "HTTP/1.1"),
    ("Worker #1", "exec-1"),
    ("비동기 스레드", "WebAsyncManager"),
    ("Worker #2", "exec-2 · ASYNC"),
    ("필터·서블릿", "DispatcherServlet"),
]
LANES_Y = 96
STRIDE = 48

# 레인 중심 x (4px 격자, 188px 등간격)
CX = [104 + 188 * i for i in range(len(NAMES))]
C0, W1, BG, W2, DS = CX

# 세로 배치 (4px 격자)
Y = [LANES_Y + 72 + STRIDE * i for i in range(9)]
BOTTOM = Y[-1] + 32
LEGEND_Y = BOTTOM + 16
H = LEGEND_Y + 44

d = D(
    W, H,
    "SEQUENCE · ASYNC CONTEXT DISPATCH",
    "Servlet AsyncContext 반납과 재디스패치",
    "startAsync()로 Worker #1을 풀에 반납하고 AsyncContext.dispatch()로 Worker #2가 DispatcherType.ASYNC로 재진입하는 흐름",
    "startAsync()가 Worker #1을 즉시 반납하고, 백그라운드 작업 뒤 dispatch()가 Worker #2로 재진입해 응답을 마친다",
)

# 비동기 fire-and-forget 용 열린 화살촉 마커 추가
open_marker = (
    f'<marker id="open-info" viewBox="0 0 8 8" refX="7" refY="4" '
    f'markerWidth="7" markerHeight="7" orient="auto">'
    f'<polyline points="1 1, 7 4, 1 7" fill="none" stroke="{INFO}" stroke-width="1.4"/>'
    f'</marker>'
)
idx_defs_end = d.o.index("</defs>")
d.o.insert(idx_defs_end, open_marker)

# 1. 레인 머리 (focal: Worker #2 한 곳)
for i, (nm, sub) in enumerate(NAMES):
    x = CX[i]
    if i == 3:
        d.o.append(
            f'<rect x="{x - LANE_W / 2}" y="{LANES_Y}" width="{LANE_W}" height="44" '
            f'rx="6" fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>'
        )
    else:
        d.box(x - LANE_W / 2, LANES_Y, LANE_W, 44, PAPER2, RULE, 1.0)
    d.t(x, LANES_Y + 19, nm, 13, INK, KR, "middle", 600)
    d.t(x, LANES_Y + 36, sub, 11, MUTED, MONO)

# 2. 생명선
for x in CX:
    d.line(x, LANES_Y + 48, x, BOTTOM, RULE, 1.0, "3 6")


# 3. 활성 막대 (w=8, 칩과 겹치지 않게 구간 분리)
def bar(x, y0, y1):
    d.o.append(
        f'<rect x="{x - 4}" y="{y0}" width="8" height="{y1 - y0}" '
        f'fill="{PAPER2}" stroke="{MUTED}" stroke-width="0.8"/>'
    )


bar(W1, Y[0] - 8, Y[1] + 8)      # 초기 REQUEST 처리
bar(BG, Y[1] - 8, Y[4] + 8)      # 백그라운드 작업
bar(W2, Y[4] - 8, Y[7] + 8)      # ASYNC 재진입 처리
bar(DS, Y[5] - 8, Y[6] + 8)      # 필터·DispatcherServlet 실행


# 4. 메시지·칩 헬퍼
def call(a, b, label, y, sub=None, c=MUTED, mk="ar", dash=None):
    x1, x2 = CX[a], CX[b]
    s = 1 if x2 > x1 else -1
    d.path(f"M {x1 + 6 * s} {y} L {x2 - 8 * s} {y}", c, 1.5, m=mk, dash=dash)
    mx = (x1 + x2) / 2
    l_kr = any("가" <= ch <= "힣" for ch in label)
    d.t(mx, y - 8, label, 13 if l_kr else 12, INK if c == MUTED else c, KR if l_kr else MONO, "middle", 600)
    if sub:
        s_kr = any("가" <= ch <= "힣" for ch in sub)
        d.t(mx, y + 16, sub, 13 if s_kr else 11, MUTED, KR if s_kr else MONO)


def ret(a, b, y, label, sub, c, mk):
    x1, x2 = CX[a], CX[b]
    s = 1 if x2 > x1 else -1
    d.path(f"M {x1 + 6 * s} {y} L {x2 - 8 * s} {y}", c, 1.5, m=mk, dash="6 4")
    # 3 -> 0 반환은 중간 생명선(W1, BG) 사이 빈 구간에 라벨 배치
    mx = (CX[1] + CX[2]) / 2 if (a == 3 and b == 0) else (x1 + x2) / 2
    l_kr = any("가" <= ch <= "힣" for ch in label)
    d.t(mx, y - 8, label, 13 if l_kr else 12, c, KR if l_kr else MONO, "middle", 600)
    if sub:
        s_kr = any("가" <= ch <= "힣" for ch in sub)
        d.t(mx, y + 16, sub, 13 if s_kr else 11, MUTED, KR if s_kr else MONO)


def state_chip(lane_idx, y, txt, c):
    x = CX[lane_idx]
    kr = any("가" <= ch <= "힣" for ch in txt)
    sz = 13 if kr else 12
    tw = sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in txt)
    w = int((tw + 20 + 3) // 4 * 4)
    d.o.append(
        f'<rect x="{x - w / 2}" y="{y - 12}" width="{w}" height="24" '
        f'rx="4" fill="{PAPER}" stroke="{c}" stroke-width="1.1"/>'
    )
    d.t(x, y + 4, txt, sz, c, KR if kr else MONO, "middle", 600)


# 5. 시퀀스 전개
call(0, 1, "GET /api/stream", Y[0], "REQUEST")
call(1, 2, "startAsync()", Y[1], "AsyncContext", INFO, "info")
state_chip(1, Y[2], "스레드 풀 반납", WARN)

# 비동기 스레드 자기 호출 (결과 저장)
d.path(
    f"M {BG + 6} {Y[3] - 8} L {BG + 42} {Y[3] - 8} L {BG + 42} {Y[3] + 8} L {BG + 8} {Y[3] + 8}",
    INFO, 1.4, m="info",
)
d.t(BG + 50, Y[3] - 2, "setResult()", 12, INFO, MONO, "start", 600)
d.t(BG + 50, Y[3] + 14, "결과 저장", 13, MUTED, KR, "start")

# 비동기 스레드 -> Worker #2 (ASYNC 디스패치 예약)
call(2, 3, "dispatch()", Y[4], "ASYNC 예약", INFO, "open-info", dash="5 4")

# Worker #2 -> 필터·DispatcherServlet 재진입
call(3, 4, "doFilter()", Y[5], "ASYNC 재진입", ACC, "acc")
ret(4, 3, Y[6], "저장 결과 처리", None, MUTED, "ar")

# Worker #2 -> 클라이언트 최종 응답 및 반납
ret(3, 0, Y[7], "HTTP 200 OK", "응답 완료", OK, "ok")
state_chip(3, Y[8], "스레드 풀 반납", WARN)

d.legend(LEGEND_Y, [
    ("비동기 전환", INFO),
    ("스레드 반납", WARN),
    ("ASYNC 재진입", ACC),
    ("응답 완료", OK),
])

out = Path(__file__).parent.parent / "01-01.async-context-dispatch-flow.svg"
d.save(str(out))
print(f"생성 완료: {out} ({W}x{H})")
