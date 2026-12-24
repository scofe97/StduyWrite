# 04-02 §6 — WFQ 가중치 분배와 유휴 클래스 몫 재분배.
# 링크 용량 R = 12 Mbps, 가중치 w1=3, w2=2, w3=1 (Σw=6).
# 모두 활성일 때 기준 몫은 6.0 / 4.0 / 2.0 Mbps 이고, 클래스 3이 비어 있으면 남은 2.0 Mbps가 3:2 비례(+1.2 / +0.8)로 재분배되어
# 클래스 1이 7.2 Mbps, 클래스 2가 4.8 Mbps를 받는다.
# 타입 스펙: type-sankey — 3단계 열, 수직 막대(폭 12px), 스케일 k=20 px/Mbps(총 240px), 수평 접선 3차 베지어 리본, 화살촉 없음.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, RULE, KR, MONO

W, H = 1000, 608
BW = 12
K = 20  # 1 Mbps = 20px (4px 배수 완벽 정합, 총 높이 12 Mbps = 240px)

X1, X2, X3 = 204, 494, 784  # 3단계 열의 막대 왼쪽 x

d = D(W, H, "COMPUTER NETWORKING TOP-DOWN · 04-02 §6",
      "WFQ는 유휴 클래스 몫을 활성 가중치 비례로 재분배합니다",
      "링크 용량 12 Mbps에 가중치 3, 2, 1을 둔 세 클래스의 분배. 모두 활성이면 6, 4, 2 Mbps가 보장되지만 "
      "클래스 3 큐가 비면 그 2.0 Mbps가 3:2 비례(+1.2, +0.8 Mbps)로 클래스 1과 2에 재분배된다.",
      "가정: 유체 모델 · 링크 R=12 Mbps · 가중치 w1=3, w2=2, w3=1 · 클래스 3 큐 비어 있음")

# 열 머리표 (상단 단계 구분 11px MONO MUTED)
d.t(X1 + BW / 2, 112, "LINK CAPACITY", 11, MUTED, MONO, "middle", 600)
d.t(X2 + BW / 2, 112, "WEIGHT SHARE (ALL ACTIVE)", 11, MUTED, MONO, "middle", 600)
d.t(X3 + BW / 2, 112, "ACTUAL ALLOCATION (C3 IDLE)", 11, MUTED, MONO, "middle", 600)

# ── 노드 높이·y 좌표 (모든 열 합계 = 240px, 교차 0건이 되도록 Col2는 C1 → C3(빈 큐) → C2 순 배치) ──
# Col 1: R = 12 Mbps (240px)
C1_Y, C1_H = 196, 12 * K  # 196..436

# Col 2: C1 = 6 Mbps (120px), C3 = 2 Mbps (40px), C2 = 4 Mbps (80px), 거터 56px 씩 (라벨 전용 빈 여백)
G2 = 56
N2_C1_Y, N2_C1_H = 168, 6 * K             # 168..288
N2_C3_Y, N2_C3_H = N2_C1_Y + N2_C1_H + G2, 2 * K  # 344..384
N2_C2_Y, N2_C2_H = N2_C3_Y + N2_C3_H + G2, 4 * K  # 440..520

# Col 3: C1 = 7.2 Mbps (144px), C2 = 4.8 Mbps (96px), 거터 76px
G3 = 76
N3_C1_Y, N3_C1_H = 176, int(round(7.2 * K))       # 176..320 (144px)
N3_C2_Y, N3_C2_H = N3_C1_Y + N3_C1_H + G3, int(round(4.8 * K))  # 396..492 (96px)


def ribbon(x0, y0a, y0b, x1, y1a, y1b, color, opacity):
    """양쪽 제어점 모두 수평 중앙 midX에 두어 수평 접선으로 막대에 직각 결합한다."""
    mx = (x0 + x1) / 2
    path = (
        f"M {x0} {y0a} "
        f"C {mx} {y0a} {mx} {y1a} {x1} {y1a} "
        f"L {x1} {y1b} "
        f"C {mx} {y1b} {mx} {y0b} {x0} {y0b} Z"
    )
    d.o.append(f'<path d="{path}" fill="{color}" fill-opacity="{opacity}"/>')


# ── 일반 리본 먼저 그리기 (MUTED 0.18) ──
# Col 1 → Col 2: C1(120px), C3(40px), C2(80px)
ribbon(X1 + BW, C1_Y, C1_Y + 120, X2, N2_C1_Y, N2_C1_Y + 120, MUTED, "0.18")
ribbon(X1 + BW, C1_Y + 120, C1_Y + 160, X2, N2_C3_Y, N2_C3_Y + 40, MUTED, "0.18")
ribbon(X1 + BW, C1_Y + 160, C1_Y + 240, X2, N2_C2_Y, N2_C2_Y + 80, MUTED, "0.18")

# Col 2 → Col 3 일반 몫: C1 기본 6.0 Mbps(120px), C2 기본 4.0 Mbps(80px)
ribbon(X2 + BW, N2_C1_Y, N2_C1_Y + 120, X3, N3_C1_Y, N3_C1_Y + 120, MUTED, "0.18")
ribbon(X2 + BW, N2_C2_Y, N2_C2_Y + 80, X3, N3_C2_Y + 16, N3_C2_Y + 96, MUTED, "0.18")

# ── 초점 리본 (ACC 0.30, 마지막에 그려 위로 올림 — C3 유휴 몫 2.0 Mbps 재분배) ──
# C3 상단 24px (+1.2 Mbps) → C1 하단 24px
ribbon(X2 + BW, N2_C3_Y, N2_C3_Y + 24, X3, N3_C1_Y + 120, N3_C1_Y + 144, ACC, "0.30")
# C3 하단 16px (+0.8 Mbps) → C2 상단 16px
ribbon(X2 + BW, N2_C3_Y + 24, N2_C3_Y + 40, X3, N3_C2_Y, N3_C2_Y + 16, ACC, "0.30")


def bar(x, y, h, fill=INK):
    d.o.append(f'<rect x="{x}" y="{y}" width="{BW}" height="{h}" fill="{fill}"/>')


# ── 노드 수직 막대 ──
bar(X1, C1_Y, C1_H, INK)
bar(X2, N2_C1_Y, N2_C1_H, INK)
bar(X2, N2_C3_Y, N2_C3_H, ACC)
bar(X2, N2_C2_Y, N2_C2_H, INK)
bar(X3, N3_C1_Y, N3_C1_H, INK)
bar(X3, N3_C2_Y, N3_C2_H, INK)

# ── 라벨 (Col 1: 바깥 end · Col 2: 거터 중앙 middle · Col 3: 바깥 start) ──
# Col 1
d.t(X1 - 14, C1_Y + C1_H / 2 - 4, "링크 용량 R", 13, INK, KR, "end", 600)
d.t(X1 - 14, C1_Y + C1_H / 2 + 16, "12.0 Mbps", 12, MUTED, MONO, "end")

# Col 2 (각 막대 위 거터 중앙에 배치 — 겹침 없음)
d.t(X2 + BW / 2, N2_C1_Y - 22, "클래스 1 (w=3)", 13, INK, KR, "middle", 600)
d.t(X2 + BW / 2, N2_C1_Y - 6, "6.0 Mbps (3/6)", 12, MUTED, MONO)

d.t(X2 + BW / 2, N2_C1_Y + N2_C1_H + 24, "클래스 3 (w=1 · 빈 큐)", 13, ACC, KR, "middle", 600)
d.t(X2 + BW / 2, N2_C1_Y + N2_C1_H + 42, "2.0 Mbps → 재분배", 12, ACC, MONO)

d.t(X2 + BW / 2, N2_C3_Y + N2_C3_H + 24, "클래스 2 (w=2)", 13, INK, KR, "middle", 600)
d.t(X2 + BW / 2, N2_C3_Y + N2_C3_H + 42, "4.0 Mbps (2/6)", 12, MUTED, MONO)

# 재분배 리본 위/사이 빈 공간 수치 주석
d.t((X2 + BW + X3) / 2, 312, "+1.2 Mbps (3/5)", 12, ACC, MONO, "middle", 600)
d.t((X2 + BW + X3) / 2, 370, "+0.8 Mbps (2/5)", 12, ACC, MONO, "middle", 600)

# Col 3
d.t(X3 + BW + 14, N3_C1_Y + N3_C1_H / 2 - 6, "클래스 1 실제 몫", 13, INK, KR, "start", 600)
d.t(X3 + BW + 14, N3_C1_Y + N3_C1_H / 2 + 14, "7.2 Mbps (6.0 + 1.2)", 12, ACC, MONO, "start", 600)

d.t(X3 + BW + 14, N3_C2_Y + N3_C2_H / 2 - 6, "클래스 2 실제 몫", 13, INK, KR, "start", 600)
d.t(X3 + BW + 14, N3_C2_Y + N3_C2_H / 2 + 14, "4.8 Mbps (4.0 + 0.8)", 12, ACC, MONO, "start", 600)

# 하단 보장 하한 식
d.t(24, 548, "최소 보장 하한: R × w_i / Σ(전체 w_j) · 활성 재분배: R × w_i / Σ(활성 w_j)",
    13, MUTED, KR, "start")

d.legend(H - 44, [("유휴 클래스 몫 재분배 (w1:w2 = 3:2)", ACC), ("기본 가중치 대역폭", MUTED)])
d.save("04-02.wfq-share.svg")
