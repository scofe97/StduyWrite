# 04-02.kube-proxy-timeline — kube-proxy 모드가 버전을 따라 퇴장하고 합류하는 순서
# 본문 요구: "userspace 는 1.23 에서 deprecated, 1.26 에서 제거 … nftables 는 1.29 alpha, 1.31 beta, 1.33 GA …
#           ipvs 는 1.35 deprecated, 1.40 부터 기본 비활성, 1.43 에서 제거 … 1.37 의 기본값은 iptables 이고
#           모드를 정하지 않으면 1.40 에서 nftables 로 바뀐다는 경고를 kube-proxy 가 남긴다 (v1.37.2 server_linux.go)"
# 타입 스펙: type-timeline — 사건이 시간 위에 놓인다. 시간축은 Kubernetes 마이너 버전이고 한 칸이 한 버전이다.
#           1.40 의 ipvs 기본 비활성(노랑)과 기본값 nftables 예고(초록)는 마커와 지시선을 분리해 중앙 정렬한다. focal 은 1.37 기준.
import sys
sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, PAPER, KR, MONO

W, H = 1000, 504
d = D(W, H,
      "KUBE-PROXY MODES / BY KUBERNETES VERSION",
      "모드는 버전을 따라 빠지고 들어옵니다",
      "userspace 는 1.26 에서 제거됐고 nftables 는 1.33 에서 GA 가 됐다. ipvs 는 1.35 에서 deprecated 되어 1.40 에 기본 비활성이 되고 1.43 에서 제거된다. "
      "1.37 기준 기본값은 iptables 이고, 모드를 정하지 않으면 1.40 에서 nftables 로 바뀐다고 kube-proxy 가 경고한다(코드 기준).",
      lead="세 모드의 퇴장과 합류가 한 축 위에 있다 · 1.37 기준, 기본값 전환은 1.40 예고")

V0, V1, STEP = 22, 46, 36        # 1.22 ~ 1.46
X0, AY = 60, 260


def x_of(minor):
    return X0 + (minor - V0) * STEP


d.line(X0, AY, x_of(V1), AY, RULE, 2)
for m in range(V0, V1 + 1):
    tx = x_of(m)
    d.line(tx, AY - 4, tx, AY + 4, MUTED, 1)

# 눈금 버전 숫자 (사건 축과 겹치지 않는 자리에 배치)
TICKS = [
    (22, 18), (23, 18), (26, -10), (29, 18), (31, 18),
    (33, -10), (35, 18), (37, -10), (43, -10), (46, 18),
]
for m, dy in TICKS:
    d.t(x_of(m), AY + dy, f"1.{m}", 11, MUTED, MONO, "middle")

ROW_Y = {-2: 124, -1: 188, 1: 320, 2: 384}
# (마이너, x_offset, 제목, 보조, 단, 정렬, 색, focal)
events = [
    (23, 0, "userspace deprecated", "1.23 · 제거 예고", -1, "start", BAD, False),
    (26, 0, "userspace 제거", "1.26 · 선택 불가", 1, "middle", BAD, False),
    (29, 0, "nftables alpha", "1.29 · 기능 게이트", -2, "middle", OK, False),
    (31, 0, "nftables beta", "1.31 · 검증 단계", -1, "middle", OK, False),
    (33, 0, "nftables GA", "1.33 · 정식 제공", 2, "middle", OK, False),
    (35, 0, "ipvs deprecated", "1.35 · 폐기 예고", -2, "middle", WARN, False),
    (37, 0, "1.37 기준 · 기본 iptables", "1.37 · 모드 기본값", 1, "middle", ACC, True),
    (40, -6, "ipvs 기본 비활성", "1.40 · KubeProxyIPVS", -1, "middle", WARN, False),
    (40, 6, "기본값 nftables 예고", "1.40 · 코드 경고 기준", 2, "middle", OK, False),
    (43, 0, "ipvs 제거", "1.43 · 완전 제거", 1, "middle", WARN, False),
]
for minor, dx, title, sub, row, anchor, col, focal in events:
    ex = x_of(minor) + dx
    ty = ROW_Y[row]
    if row < 0:
        d.line(ex, AY - 7, ex, ty + 28, RULE, 1)
    else:
        d.line(ex, AY + 7, ex, ty - 16, RULE, 1)
    r = 6 if focal else 4.5
    d.o.append(f'<circle cx="{ex}" cy="{AY}" r="{r}" fill="{col}"/>')
    lx = ex + (8 if anchor == "start" else -8 if anchor == "end" else 0)
    d.t(lx, ty, title, 13, ACC if focal else INK, KR, anchor, 600)
    d.t(lx, ty + 19, sub, 13, MUTED, KR, anchor)

# 1.40 은 위아래 줄기가 모두 있어 눈금 정중앙에 배경 마스크를 두고 표시 (줄기 위 덮기)
d.o.append(f'<rect x="{x_of(40) - 16}" y="{AY + 7}" width="32" height="14" rx="2" fill="{PAPER}"/>')
d.t(x_of(40), AY + 18, "1.40", 11, MUTED, MONO, "middle")

d.legend(452, [("userspace", BAD), ("nftables", OK), ("ipvs", WARN), ("1.37 기준", ACC)])
d.save("04-02.kube-proxy-timeline.svg")
print("ok kube-proxy-timeline")
