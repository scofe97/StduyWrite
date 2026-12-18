# 사실 출처: Spring Framework 6.1.4 ResponseBodyEmitterReturnValueHandler·ServletServerHttpResponse·SseEmitter + Q7 SSE 검증
# 타입 스펙: type-sequence
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W = 920
LANE_W = 176
NAMES = [
    ("클라이언트", "curl · Browser"),
    ("Spring MVC", "EmitterHandler"),
    ("응답 래퍼", "ServletResponse"),
    ("이벤트 스레드", "Emitter Map"),
]
LANES_Y = 96
STRIDE = 48

# 레인 중심 x (4px 격자, 232px 등간격)
CX = [112 + 232 * i for i in range(len(NAMES))]
C0, MVC, RESP, EVT = CX

# 세로 배치 (4px 격자)
Y0 = LANES_Y + 72             # GET /progress
Y1 = Y0 + STRIDE              # extendResponse()

FRAME_Y = Y1 + 36
G1 = FRAME_Y + 32             # [초기 send() 없음]
A0 = G1 + 36                  # 응답 래퍼: 헤더 미커밋
A1 = A0 + 32                  # 클라이언트: 헤더 타임아웃 (시간순 아래)
DIV = A1 + 32
G2 = DIV + 28                 # [첫 send()·완료 트리거]
B = [G2 + 36 + STRIDE * i for i in range(5)]  # send, 200, event:progress, complete, emitter 제거
FRAME_B = B[-1] + 32

BOTTOM = FRAME_B + 16
LEGEND_Y = BOTTOM + 16
H = LEGEND_Y + 44

d = D(
    W, H,
    "SEQUENCE · SSE HEADER FLUSH",
    "SseEmitter 초기 헤더 미플러시와 플러시 시점",
    "SseEmitter 반환 직후 헤더가 미커밋 상태로 대기하는 경로와 첫 send() 또는 완료 트리거에서 HTTP 200과 스트림이 플러시되는 경로 대비",
    "SseEmitter를 반환만 하면 헤더가 메모리에 머물고, 첫 send() 또는 완료 시점에 HTTP 200과 스트림이 내려간다",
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

# 1. 레인 머리 (focal: 응답 래퍼 한 곳)
for i, (nm, sub) in enumerate(NAMES):
    x = CX[i]
    if i == 2:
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

# 3. ALT 프레임 (4개 레인 포괄)
FX0, FX1 = 36, 884
d.o.append(
    f'<rect x="{FX0}" y="{FRAME_Y}" width="{FX1 - FX0}" height="{FRAME_B - FRAME_Y}" '
    f'rx="4" fill="rgba(245,245,243,0.03)" stroke="{RULE}" stroke-width="1"/>'
)
d.o.append(
    f'<rect x="{FX0}" y="{FRAME_Y}" width="44" height="18" '
    f'rx="2" fill="{PAPER}" stroke="{RULE}" stroke-width="1"/>'
)
d.t(FX0 + 22, FRAME_Y + 13, "ALT", 10, MUTED, MONO, "middle", 600)
d.t(FX0 + 12, G1, "[초기 send() 없음]", 13, MUTED, KR, "start")
d.line(FX0 + 8, DIV, FX1 - 8, DIV, RULE, 1.0, "4 3")
d.t(FX0 + 12, G2, "[첫 send() · 완료 트리거]", 13, MUTED, KR, "start")


# 4. 활성 막대 (칩과 겹치지 않게 구간 배치)
def bar(x, y0, y1):
    d.o.append(
        f'<rect x="{x - 4}" y="{y0}" width="8" height="{y1 - y0}" '
        f'fill="{PAPER2}" stroke="{MUTED}" stroke-width="0.8"/>'
    )


bar(MVC, Y0 - 8, Y1 + 8)         # 컨트롤러·핸들러 초기 처리
bar(RESP, Y1 - 8, Y1 + 8)        # extendResponse() 헤더 보관
bar(RESP, B[0] - 8, B[2] + 8)    # flushBuffer() 및 헤더·이벤트 송신
bar(EVT, B[0] - 8, B[3] + 8)     # send() 및 complete 호출


# 5. 메시지·칩 헬퍼
def call(a, b, label, y, sub=None, c=MUTED, mk="ar", dash=None, end_pad=8):
    x1, x2 = CX[a], CX[b]
    s = 1 if x2 > x1 else -1
    d.path(f"M {x1 + 6 * s} {y} L {x2 - end_pad * s} {y}", c, 1.5, m=mk, dash=dash)
    # 3 -> 1 호출은 RESP(2)와 EVT(3) 사이 빈 구간에 배치해 생명선 충돌 회피
    mx = (CX[2] + CX[3]) / 2 if (a == 3 and b == 1) else (x1 + x2) / 2
    l_kr = any("가" <= ch <= "힣" for ch in label)
    d.t(mx, y - 8, label, 13 if l_kr else 12, INK if c == MUTED else c, KR if l_kr else MONO, "middle", 600)
    if sub:
        s_kr = any("가" <= ch <= "힣" for ch in sub)
        d.t(mx, y + 16, sub, 13 if s_kr else 11, MUTED, KR if s_kr else MONO)


def ret(a, b, y, label, sub, c, mk):
    x1, x2 = CX[a], CX[b]
    s = 1 if x2 > x1 else -1
    d.path(f"M {x1 + 6 * s} {y} L {x2 - 8 * s} {y}", c, 1.5, m=mk, dash="6 4")
    # 2 -> 0 반환은 C0(0)와 MVC(1) 사이 빈 구간에 배치해 MVC 생명선 충돌 회피
    mx = (CX[0] + CX[1]) / 2 if (a == 2 and b == 0) else (x1 + x2) / 2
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


# 6. 공통 초기 처리
call(0, 1, "GET /progress", Y0, "SseEmitter 반환")
call(1, 2, "extendResponse()", Y1, "메모리 헤더 보관", WARN, "warn")

# 7. ALT 영역 1: 초기 send() 없음 (미커밋 상태 유지 후 클라이언트 타임아웃)
state_chip(2, A0, "헤더 미커밋", WARN)
state_chip(0, A1, "헤더 타임아웃", BAD)

# 8. ALT 영역 2: 첫 send() 또는 완료 트리거
call(3, 2, "send(progress)", B[0], "flushBuffer()", INFO, "info")
ret(2, 0, B[1], "HTTP 200", "text/event-stream", OK, "ok")
ret(2, 0, B[2], "event:progress", "chunked 전송", OK, "ok")
call(3, 1, "complete()·오류", B[3], "ASYNC 디스패치", INFO, "open-info", dash="5 4", end_pad=2)
state_chip(3, B[4], "emitter 제거", OK)

d.legend(LEGEND_Y, [
    ("커밋 지점", ACC),
    ("미커밋 대기", WARN),
    ("타임아웃", BAD),
    ("플러시·디스패치", INFO),
    ("응답·정리", OK),
])

out = Path(__file__).parent.parent / "01-01.sse-initial-header-flush.svg"
d.save(str(out))
print(f"생성 완료: {out} ({W}x{H})")
