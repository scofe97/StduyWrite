# 12-01 §2 — 파드 종료 뒤 프록시 설정 갱신까지 열리는 전파 지연 창과 보완 장치 둘.
# 값 출처: 12-01 §2 (수백 ms ~ 수 초, 프록시 재시도, graceful shutdown · preStop hook).
# 타입 스펙: type-gantt
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO

W, H = 980, 480
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 12-01 §2",
    "엔드포인트 전파 지연 창과 보완 장치",
    "파드 종료부터 EndpointSlice 갱신, watch 통지, 목록 재구성, 프록시 반영까지 열리는 전파 지연 창과 "
    "이를 메우는 프록시 재시도·graceful shutdown을 시간축 위에 배치한다.",
    "파드 하나가 종료된 뒤 프록시 백엔드 목록에서 빠지기까지의 구간",
)

STEPS = [
    ("파드 종료", "Terminating"),
    ("EndpointSlice", "목록 갱신"),
    ("컨트롤러", "watch 통지"),
    ("설정 갱신", "목록 재구성"),
    ("프록시 반영", "동적 갱신 · reload"),
]
X0, BW, GP = 28, 164, 26
CX = [X0 + BW // 2 + i * (BW + GP) for i in range(5)]

# 지연 창 막대 (단계 1 ~ 단계 5)
L, R = CX[0], CX[4]
d.tone(L, 112, R - L, 44, ACC, r=6, op="14", sw=1.4)
d.t((L + R) / 2, 139, "전파 지연 창 · 수백 ms ~ 수 초 (죽은 파드 잔존)", 13, ACC, KR, "middle", 600)
d.line(L, 156, L, 180, ACC, 1.1, "4 4")
d.line(R, 156, R, 180, ACC, 1.1, "4 4")

# 단계 상자 5개
for cx, (t, s) in zip(CX, STEPS):
    d.box(cx - BW // 2, 184, BW, 68, PAPER2, RULE, 1.1, 6)
    t_mono = all(ord(c) < 128 for c in t)
    s_mono = all(ord(c) < 128 or c in "· " for c in s)
    d.t(cx, 212, t, 13, INK, MONO if t_mono else KR, "middle", 600)
    d.t(cx, 236, s, 12, MUTED, MONO if s_mono else KR)

for a, b in zip(CX, CX[1:]):
    d.path(f"M {a + BW // 2 + 4} 218 L {b - BW // 2 - 4} 218", MUTED, 1.4, m="ar")

# 하단: 창을 메우는 보완 장치 둘
d.t(28, 296, "전파 지연 창 보완 장치", 13, SOFT, KR, "start", 600)
MIT = [
    (28, "프록시 재시도", "실패 요청을 살아 있는 다른 파드로 재전송"),
    (504, "graceful shutdown · preStop", "파드 종료를 늦춰 명단 전파 시간 확보"),
]
for bx, title, desc in MIT:
    d.box(bx, 312, 448, 84, PAPER2, OK, 1.1, 6)
    d.t(bx + 224, 344, title, 13, OK, KR if any("가" <= c <= "힣" for c in title) else MONO, "middle", 600)
    d.t(bx + 224, 372, desc, 12, MUTED, KR)

d.legend(432, [("전파 지연 창", ACC), ("보완 장치", OK)])
d.save("12-01-endpoint-propagation-window.svg")
print("ok endpoint-propagation-window")
