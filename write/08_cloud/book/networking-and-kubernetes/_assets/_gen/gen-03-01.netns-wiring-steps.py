# 03-01.netns-wiring-steps — 네 단계마다 바뀌는 veth1 상태 + 기본 경로 함정
# 본문 요구: 배선 단계마다 인터페이스 상태가 어떻게 바뀌는지(veth 생성·이동, veth1 net1 안 / veth0 호스트 쪽,
#           NO-CARRIER(신호 미감지)·LOWERLAYERDOWN(하위 링크 다운), br0·veth0 master br0 편입·up →
#           반대쪽 veth1: UP(관리 켜짐)·LOWER_UP(링크 켜짐), 기본 경로 추가)와 경로 누락 시 실패 메시지
# 타입 스펙: type-flowchart.md — 본선 넷을 한 줄로, 누락 함정은 3단계 아래 가지로 뺀다.
#           서브넷 밖 오류가 풀리는 기본 경로 한 줄에 focal.
import sys
sys.path.insert(0, ".")
import ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 1000, 648
d = D(W, H, "NETNS WIRING BY HAND · VETH1 STATE",
      "맨손 배선 — 단계마다 바뀌는 veth1 상태와 기본 경로 함정",
      "시작: net1 과 veth 쌍(호스트 veth0 · net1 안 veth1) 생성·이동 뒤 안쪽 끝 켜기(NO-CARRIER·LOWERLAYERDOWN), "
      "br0·veth0 편입·up 에 따른 반대쪽 veth1 전환(UP·LOWER_UP), 기본 경로 추가의 네 단계와 누락 시 Network is unreachable 실패 분기.",
      lead="시작: net1 + veth 쌍 생성 — 양쪽을 켜도 서브넷 밖 경로는 비어 있으며 기본 경로 추가로 송신이 열린다")

ddx.band(d, 104, 576, "시작: net1 + veth 쌍 생성 · veth0 호스트 · veth1 net1")

BW, BH, GAP, X0 = 204, 184, 36, 38
BY = 192
CY = BY + BH // 2  # 284
CX = [X0 + BW // 2 + i * (BW + GAP) for i in range(4)]  # 140, 380, 620, 860

STAGES = ["1 격리 · veth 이동", "2 안쪽 끝 켜기", "3 브리지 · 바깥 켜기", "4 기본 경로 추가"]
# (title, action, state_subj, state_flag, state_gloss, col, focal)
NODES = [
    ("net1 + veth 쌍", "veth1 → net1 이동", "veth1 상태: DOWN", "양쪽 꺼짐", "경로표 비어 있음", None, False),
    ("veth1 (net1 안)", "IP 부여 · veth1 up", "veth0 꺼짐 → 대기", "NO-CARRIER·LOWERLAYERDOWN", "신호 미감지 · 하위 링크 다운", WARN, False),
    ("br0 · veth0 (호스트)", "master br0 편입·둘 다 up", "→ 반대쪽 veth1 전환", "UP · LOWER_UP", "관리 켜짐 · 링크 켜짐", OK, False),
    ("기본 경로 추가", "default via <게이트웨이>", "기본 경로 있음", "서브넷 밖으로 송신", "게이트웨이가 전달해야 응답", ACC, True),
]

for cx, st in zip(CX, STAGES):
    d.t(cx, 172, st, 13, SOFT, KR, "middle", 600)

# 수평 화살표 (노드보다 먼저 그림, 1→2, 2→3, 3→4)
for i in range(3):
    a = CX[i] + BW // 2 + 4
    b = CX[i + 1] - BW // 2 - 6
    c = ACC if i == 2 else (OK if i == 1 else MUTED)
    mk = "acc" if i == 2 else ("ok" if i == 1 else "ar")
    d.path(f"M {a} {CY} L {b} {CY}", c, 1.5, m=mk)

for cx, (title, action, subj, flag, gloss, col, focal) in zip(CX, NODES):
    x, y = cx - BW // 2, BY
    if focal:
        d.o.append(
            f'<rect x="{x}" y="{y}" width="{BW}" height="{BH}" rx="6" '
            f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.5"/>'
        )
        tc = ACC
    else:
        d.box(x, y, BW, BH, PAPER2, col or RULE, 1.1, 6)
        tc = col or INK

    # 윗칸: 수행 작업
    d.t(cx, y + 28, ddx.fit(title, 13, BW - 12, title), 13, tc, KR, "middle", 600)
    d.t(cx, y + 54, ddx.fit(action, 13, BW - 12, action), 13, MUTED, KR)

    # 구분선 (작업 / veth1 상태 결과)
    d.line(x + 12, y + 72, x + BW - 12, y + 72, RULE, 0.8)

    # 아랫칸: veth1 상태 · 커널 플래그 · 입문 풀이
    d.t(cx, y + 100, ddx.fit(subj, 13, BW - 12, subj), 13, tc if col else MUTED, KR, "middle", 600 if col else 400)
    flag_mono = all(ord(ch) < 128 or ch in "·" for ch in flag)
    flag_sz = 10.5 if (flag_mono and len(flag) > 20) else (12 if flag_mono else 13)
    d.t(cx, y + 130, ddx.fit(flag, flag_sz, BW - 10, flag),
        flag_sz, col or INK, MONO if flag_mono else KR, "middle", 600 if col else 400)
    d.t(cx, y + 158, ddx.fit(gloss, 13, BW - 12, gloss), 13, MUTED if focal else (col or SOFT), KR)

# 3 → 실패 분기 (기본 경로 누락 시)
SKIP_X, SKIP_Y = CX[2], 500
SW, SH = 316, 100
d.path(f"M {CX[2]} {BY + BH + 6} L {CX[2]} {SKIP_Y - SH // 2 - 8}", BAD, 1.5, m="bad", dash="6 5")
d.t(CX[2] + 14, (BY + BH + SKIP_Y - SH // 2) // 2 + 4, "4 생략 시", 13, BAD, KR, "start", 600)

d.o.append(
    f'<rect x="{SKIP_X - SW // 2}" y="{SKIP_Y - SH // 2}" width="{SW}" height="{SH}" rx="6" '
    f'fill="{BAD}12" stroke="{BAD}" stroke-width="1.4" stroke-dasharray="6 5"/>'
)
d.t(SKIP_X, SKIP_Y - 18, "기본 경로 누락 시", 13, BAD, KR, "middle", 600)
d.t(SKIP_X, SKIP_Y + 8, "Network is unreachable", 12, INK, MONO, "middle", 600)
d.t(SKIP_X, SKIP_Y + 34, "서브넷 밖 ping 즉시 실패", 13, BAD, KR)

# 범례: 흐름 순 (노랑 WARN → 초록 OK → 빨강 BAD → 주황 ACC)
d.legend(592, [
    ("반대쪽 꺼짐", WARN),
    ("양쪽 켜짐 (UP)", OK),
    ("기본 경로 누락", BAD),
    ("기본 경로 추가 (focal)", ACC),
])
d.save("03-01.netns-wiring-steps.svg")
print("ok netns-wiring-steps")
