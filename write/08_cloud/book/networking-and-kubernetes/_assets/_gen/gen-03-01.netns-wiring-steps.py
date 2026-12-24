# 03-01.netns-wiring-steps — 네 단계마다 바뀌는 veth1 상태 + 기본 경로 함정
# 본문 요구: 배선 단계마다 인터페이스 상태가 어떻게 바뀌는지(veth 생성·이동, veth1 net1 안 / veth0 호스트 쪽,
#           NO-CARRIER·LOWERLAYERDOWN, br0 up·veth0 up, 기본 경로 추가)와 경로 누락 시 실패 메시지
# 타입 스펙: type-flowchart.md — 본선 넷을 한 줄로, 함정은 아래 가지로 뺀다.
#           서브넷 밖 오류가 풀리는 기본 경로 한 줄에 focal.
import sys
sys.path.insert(0, ".")
import dd, ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 1000, 616
d = D(W, H, "NETNS WIRING BY HAND · VETH1 STATE",
      "맨손 배선 — 단계마다 바뀌는 veth1 상태와 기본 경로 함정",
      "net1 과 veth 쌍(호스트 veth0 · net1 안 veth1) 생성·이동 뒤 안쪽 끝 켜기(NO-CARRIER), br0·veth0 켜기(UP·LOWER_UP), 기본 경로 추가의 네 단계와 누락 시 실패 분기.",
      lead="시작: net1 + veth 쌍 생성 — 양쪽을 켜도 서브넷 밖은 막혀 있으며 기본 경로 추가에서 풀린다")

ddx.band(d, 104, 548, "시작: net1 + veth 쌍 생성 (veth0 호스트 쪽 · veth1 net1 안 이동)")

BW, BH, GAP, X0, CY = 204, 132, 44, 26, 276
CX = [X0 + BW // 2 + i * (BW + GAP) for i in range(4)]  # 128, 376, 624, 872

STAGES = ["1 격리 · veth 이동", "2 안쪽 끝 켜기", "3 브리지 · 바깥 켜기", "4 기본 경로 추가"]
NODES = [
    ("net1 + veth 쌍", "veth1 → net1 이동", "경로표 비어 있음", None),
    ("veth1 (net1 안)", "IP 부여 + veth1 up", "NO-CARRIER·LOWERLAYERDOWN", WARN),
    ("veth0 (호스트 쪽)", "br0 up · master br0 · up", "veth1: UP · LOWER_UP", None),
    ("기본 경로 추가", "default via 게이트웨이", "서브넷 밖 통신 가능", ACC),
]

for cx, st in zip(CX, STAGES):
    d.t(cx, 192, st, 13, SOFT, KR, "middle", 600)

for cx, (title, sub, state, col) in zip(CX, NODES):
    x, y = cx - BW // 2, CY - BH // 2
    if col is ACC:
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{BW}" height="{BH}" rx="6" '
            f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>'
        )
        tc = ACC
    else:
        d.box(x, y, BW, BH, PAPER2, col or RULE, 1.1, 6)
        tc = col or INK
    d.t(cx, CY - 28, ddx.fit(title, 13, BW - 14, title), 13, tc, KR, "middle", 600)
    sub_mono = all(ord(ch) < 128 or ch in "·→" for ch in sub)
    d.t(cx, CY + 2, ddx.fit(sub, 12 if sub_mono else 13, BW - 14, sub),
        12 if sub_mono else 13, MUTED, MONO if sub_mono else KR)
    st_mono = all(ord(ch) < 128 or ch in "·:" for ch in state)
    st_size = 10.5 if len(state) > 22 else (11.5 if st_mono else 13)
    d.t(cx, CY + 34, ddx.fit(state, st_size, BW - 10, state),
        st_size, col or INK, MONO if st_mono else KR, "middle", 600 if col else 400)

# 수평 화살표 (1→2, 2→3, 3→4)
for i in range(3):
    a = CX[i] + BW // 2 + 6
    b = CX[i + 1] - BW // 2 - 8
    c = ACC if i == 2 else MUTED
    mk = "acc" if i == 2 else "ar"
    d.path(f"M {a} {CY} L {b} {CY}", c, 1.5, m=mk)

# 3 → 실패 분기 (기본 경로 누락 시)
SKIP = (CX[2], 472)
SW, SH = 308, 104
d.o.append(
    f'<rect x="{SKIP[0]-SW//2}" y="{SKIP[1]-SH//2}" width="{SW}" height="{SH}" rx="6" '
    f'fill="{BAD}12" stroke="{BAD}" stroke-width="1.4" stroke-dasharray="6 5"/>'
)
d.t(SKIP[0], SKIP[1] - 20, "기본 경로 누락 시", 13, BAD, KR, "middle", 600)
d.t(SKIP[0], SKIP[1] + 6, "Network is unreachable", 12, MUTED, MONO)
d.t(SKIP[0], SKIP[1] + 32, "서브넷 밖 ping 즉시 실패", 13, BAD, KR)

d.path(f"M {CX[2]} {CY+BH//2+6} L {CX[2]} {SKIP[1]-SH//2-8}", BAD, 1.5, m="bad", dash="6 5")
d.t(CX[2] + 14, (CY + BH // 2 + SKIP[1] - SH // 2) // 2 + 4, "4 생략 시", 13, BAD, KR, "start", 600)

# 범례: 흐름 순(노랑 WARN → 빨강 BAD → 주황 ACC)
d.legend(564, [("반대쪽 꺼짐 (NO-CARRIER)", WARN), ("기본 경로 누락 실패", BAD), ("기본 경로로 해결", ACC)])
d.save("03-01.netns-wiring-steps.svg")
print("ok netns-wiring-steps")
