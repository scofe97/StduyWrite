# 13-02 §4 — 클라이언트·게이트웨이·백엔드 구간별 HTTPRoute 필터 3갈래와 timeouts·retry 동작 위치
# 타입 스펙: type-swimlane
# 3개 수평 레인(CLIENT · GATEWAY · BACKEND)에 전처리·직접응답·전달복구·미러링·응답후처리를 배치했다.
# 짝 도식(filter-kinds-and-mirror-trap.svg)은 카나리 vs 미러링 쓰기 부수효과 시퀀스를 맡아 역할을 분리했다.
import sys; sys.path.insert(0, ".")
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 960, 580
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 13-02 §4",
    "요청·응답 경로상 필터 3갈래와 복구 위치",
    "클라이언트, 게이트웨이, 백엔드 세 영역에서 요청 전처리 필터, 백엔드 없는 직접 응답(Redirect·CORS preflight), "
    "timeouts·retry·RequestMirror 전달 분기, 응답 후처리 필터가 어느 시점에 작동하는지 보여 주는 스윔레인 도식입니다.",
    lead="RequestRedirect는 백엔드로 가지 않고, RequestMirror는 원본 전달과 별개로 복제본을 비동기 전송합니다",
)

LANES = [
    (100, 100, "CLIENT", "호출자"),
    (200, 204, "GATEWAY", "HTTPRoute"),
    (404, 116, "BACKEND", "Service"),
]

# 레인 배경과 경계선
for i, (y, h, en, kr) in enumerate(LANES):
    if i == 1:
        d.o.append(f'<rect x="16" y="{y}" width="{W-32}" height="{h}" fill="{PAPER2}" opacity="0.55"/>')
    d.line(16, y, W - 16, y, RULE, 0.9)
    d.t(68, y + h // 2 - 4, en, 12, MUTED, MONO, "middle", 600)
    d.t(68, y + h // 2 + 16, kr, 13, MUTED, KR, "middle")
d.line(16, 520, W - 16, 520, RULE, 0.9)
d.line(120, 100, 120, 520, RULE, 0.9)

# ---- Lane 1: CLIENT ----
d.tone(140, 122, 180, 56, INFO, r=6, op="12", sw=1.1)
d.t(230, 146, "요청 전송", 13, INK, KR, "middle", 600)
d.t(230, 166, "HTTP(S) 요청", 12, MUTED, KR, "middle")

d.tone(364, 122, 184, 56, WARN, r=6, op="12", sw=1.1)
d.t(456, 146, "즉시 응답 수신", 13, WARN, KR, "middle", 600)
d.t(456, 166, "3xx · preflight", 12, MUTED, MONO, "middle")

d.tone(740, 122, 188, 56, OK, r=6, op="12", sw=1.1)
d.t(834, 146, "최종 응답 수신", 13, OK, KR, "middle", 600)
d.t(834, 166, "원본 백엔드 응답", 12, MUTED, KR, "middle")

# ---- Lane 2: GATEWAY ----
# 1. 전처리
d.tone(140, 260, 180, 84, INFO, r=6, op="12", sw=1.1)
d.t(230, 284, "1. 요청 전처리", 13, INK, KR, "middle", 600)
d.t(230, 306, "RequestHeader · Rewrite", 11, MUTED, MONO, "middle")
d.t(230, 326, "ExternalAuth · ExtRef", 11, MUTED, MONO, "middle")

# 2a. 백엔드 없음 (WARN)
d.tone(364, 212, 184, 72, WARN, r=6, op="12", sw=1.2)
d.t(456, 238, "2a. 백엔드 없음", 13, WARN, KR, "middle", 600)
d.t(456, 260, "Redirect · CORS OPTIONS", 11, MUTED, MONO, "middle")

# 2b. 전달·복구·복제 (focal ACC)
d.tone(364, 312, 184, 76, ACC, r=6, op="18", sw=1.5)
d.t(456, 338, "2b. 전달 · 복구 · 복제", 13, ACC, KR, "middle", 600)
d.t(456, 360, "timeouts · retry", 12, INK, MONO, "middle")
d.t(456, 378, "RequestMirror 분기", 11, MUTED, KR, "middle")

# 4. 응답 후처리 (OK)
d.tone(740, 260, 188, 84, OK, r=6, op="12", sw=1.1)
d.t(834, 286, "4. 응답 후처리", 13, OK, KR, "middle", 600)
d.t(834, 310, "ResponseHeader", 12, MUTED, MONO, "middle")
d.t(834, 330, "CORS 응답 헤더", 12, MUTED, KR, "middle")

# ---- Lane 3: BACKEND ----
# 3a. 미러 백엔드
d.box(364, 440, 184, 64, PAPER2, RULE, 1.1, 6)
d.t(456, 466, "3a. 미러 백엔드", 13, INK, KR, "middle", 600)
d.t(456, 488, "kiada-new (응답 폐기)", 13, MUTED, KR, "middle")

# 3. 원본 백엔드
d.tone(740, 440, 188, 64, OK, r=6, op="12", sw=1.1)
d.t(834, 466, "3. 원본 백엔드", 13, OK, KR, "middle", 600)
d.t(834, 488, "kiada-stable (응답 반환)", 13, MUTED, KR, "middle")

# ---- 직각 화살표 (교차 0) ----
# Client -> Gateway 전처리
d.arrow([(230, 178), (230, 258)], INFO, "info")
# 전처리 -> 2a 직접 응답
d.arrow([(320, 284), (342, 284), (342, 248), (362, 248)], WARN, "warn")
# 2a -> Client 즉시 응답
d.arrow([(456, 212), (456, 180)], WARN, "warn")
# 전처리 -> 2b 전달·복구
d.arrow([(320, 320), (342, 320), (342, 350), (362, 350)], ACC, "acc")
# 2b -> 3a 미러 (점선 비동기)
d.arrow([(456, 388), (456, 438)], ACC, "acc", dash="5 4")
d.t(468, 426, "복제", 13, ACC, KR, "start", 600)
# 2b -> 3 원본 백엔드
d.arrow([(548, 350), (644, 350), (644, 472), (738, 472)], ACC, "acc")
d.t(644, 340, "원본 전달 · 재시도", 13, ACC, KR, "middle", 600)
# 3 원본 백엔드 -> 4 응답 후처리 -> Client 최종 응답
d.arrow([(834, 440), (834, 346)], OK, "ok")
d.arrow([(834, 260), (834, 180)], OK, "ok")

d.legend(532, [
    ("요청 전처리", INFO),
    ("백엔드 없음 (직접 응답)", WARN),
    ("전달 · 복구 · 복제 (focal)", ACC),
    ("원본 백엔드 · 응답 후처리", OK),
])

d.save("13-02-httproute-filters.svg")
print("ok")
