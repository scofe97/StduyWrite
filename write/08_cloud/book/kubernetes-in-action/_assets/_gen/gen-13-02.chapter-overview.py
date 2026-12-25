# 13-02 전체 개요 — HTTP 요청이 HTTPRoute를 거쳐 백엔드에 닿기까지의 네 단계와 실패 분기
# 타입 스펙: type-flowchart
# 본문 흐름: 리스너·호스트 결합(1절) -> 속성 매칭·우선순위(3절) -> 필터·타임아웃·재시도(4절, focal) -> 가중 분배·백엔드(2절)
# 모든 좌표는 4의 배수, viewBox 920 으로 본문 폭 한글 가독성을 확보했다.
import sys; sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 920, 512
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 13-02",
    "HTTPRoute 요청 처리 흐름과 실패 분기",
    "HTTP 요청이 Gateway 리스너 결합, 속성 매칭과 우선순위, 필터와 타임아웃·재시도, 가중 백엔드 분배를 거쳐 "
    "응답되거나 404·3xx·500·503으로 분기하는 전체 흐름도입니다.",
    lead="규칙 미매칭은 404, Redirect 필터는 3xx, 무효 백엔드·weight 합 0은 500, Ready 파드 0은 503으로 갈립니다",
)

def diamond(cx, cy, hw, hh, line1, c=INFO):
    pts = f"{cx},{cy-hh} {cx+hw},{cy} {cx},{cy+hh} {cx-hw},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{PAPER2}" stroke="{c}" stroke-width="1.2"/>')
    d.t(cx, cy + 5, line1, 13, INK, KR, "middle", 600)

def step_box(x, y, w, h, title, sub, c=INFO, focal=False):
    if focal:
        d.tone(x, y, w, h, ACC, r=6, op="18", sw=1.5)
        tc = ACC
    else:
        d.tone(x, y, w, h, c, r=6, op="12", sw=1.1)
        tc = INK
    d.t(x + w // 2, y + 28, title, 13, tc, KR, "middle", 600)
    d.t(x + w // 2, y + 52, sub, 12, MUTED, KR, "middle")

# ---- Row 1: 시작 -> 1절 -> 3절 -> 매칭? -> 404 ----
# 시작 oval
d.o.append(f'<rect x="20" y="124" width="104" height="56" rx="28" fill="{INFO}14" stroke="{INFO}" stroke-width="1.2"/>')
d.t(72, 148, "시작:", 12, INFO, KR, "middle", 600)
d.t(72, 166, "HTTP 요청", 13, INK, KR, "middle", 600)

# Step 1 (1절)
step_box(156, 116, 180, 72, "1. 리스너 · 호스트 (1절)", "parentRefs · hostnames", INFO)
# Step 2 (3절)
step_box(368, 116, 180, 72, "2. 매칭 · 우선순위 (3절)", "3층 결합 · 5단계 구체성", INFO)
# Decision 1
diamond(628, 152, 52, 36, "일치?", INFO)
# End 404
d.tone(740, 124, 156, 56, BAD, r=6, op="14", sw=1.2)
d.t(818, 148, "HTTP 404", 13, BAD, MONO, "middle", 600)
d.t(818, 168, "매칭 규칙 없음", 12, MUTED, KR, "middle")

# Row 1 arrows
d.arrow([(124, 152), (154, 152)], INFO, "info")
d.arrow([(336, 152), (366, 152)], INFO, "info")
d.arrow([(548, 152), (574, 152)], INFO, "info")
d.arrow([(680, 152), (738, 152)], BAD, "bad")
d.t(708, 142, "No", 12, BAD, MONO, "middle", 600)

# ---- Row 2: 4절 (focal) -> Redirect (WARN) / 왼쪽 -> 2절 ----
# Down arrow from Decision 1 (Yes)
d.arrow([(628, 188), (628, 238)], ACC, "acc")
d.t(640, 218, "Yes", 12, ACC, MONO, "start", 600)

# Step 3 (4절, focal)
step_box(504, 240, 248, 76, "3. 필터 · 타임아웃 · 재시도 (4절)", "헤더 · 재작성 · CORS · 미러 · retry", ACC, focal=True)

# Right exit: Redirect
d.arrow([(752, 278), (792, 278)], WARN, "warn")
d.tone(796, 248, 100, 60, WARN, r=6, op="14", sw=1.2)
d.t(846, 274, "3xx 응답", 13, WARN, KR, "middle", 600)
d.t(846, 294, "Redirect", 12, MUTED, MONO, "middle")

# Left arrow to Step 4 (2절)
d.arrow([(504, 278), (442, 278)], INFO, "info")
step_box(204, 240, 236, 76, "4. 가중 분배 · 백엔드 (2절)", "weight 비율 · 백엔드별 필터", INFO)

# ---- Row 3: 백엔드 유효? -> Service 파드 (OK) / HTTP 500·503 (BAD) ----
d.arrow([(320, 316), (320, 354)], INFO, "info")
diamond(320, 392, 64, 36, "백엔드 유효?", INFO)

# Left exit (Yes -> OK)
d.arrow([(256, 392), (208, 392)], OK, "ok")
d.t(232, 382, "Yes", 12, OK, MONO, "middle", 600)
d.tone(24, 364, 180, 56, OK, r=6, op="14", sw=1.2)
d.t(114, 388, "Service 파드 응답", 13, OK, KR, "middle", 600)
d.t(114, 408, "ResolvedRefs: True", 12, MUTED, MONO, "middle")

# Right exit (No -> BAD)
d.arrow([(384, 392), (444, 392)], BAD, "bad")
d.t(414, 382, "No", 12, BAD, MONO, "middle", 600)
d.tone(448, 364, 260, 56, BAD, r=6, op="14", sw=1.2)
d.t(578, 388, "HTTP 500 (무효 · 합 0)", 13, BAD, KR, "middle", 600)
d.t(578, 408, "HTTP 503 (Ready 파드 0)", 12, MUTED, KR, "middle")

d.legend(456, [
    ("라우팅 단계", INFO),
    ("필터 · 복구 (focal)", ACC),
    ("정상 전달", OK),
    ("직접 응답", WARN),
    ("오류 반환", BAD),
])

d.save("13-02.chapter-overview.svg")
print("ok")
