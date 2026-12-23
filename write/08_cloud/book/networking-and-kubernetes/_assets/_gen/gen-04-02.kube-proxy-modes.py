# 04-02.kube-proxy-modes — 모드는 백엔드를 무엇으로 찾느냐로 갈린다
# 본문 요구: "Linux 의 모드는 iptables·ipvs·nftables 셋이고 Windows 는 kernelspace 하나 … nftables 와 kernelspace 는 iptables 를
#           쓰지 않습니다 … ipvs 는 SNAT 에서 일부 iptables 병용 · 1.35 deprecated … userspace 는 1.26 제거"
# 타입 스펙: type-dp-security-matrix — 행이 모드, 열이 조회 방식·1.37 상태·iptables 사용. 상태 열만 상태색으로 칠한다.
#           제거된 userspace 는 후보에서 빠진 행이라 격자 아래 띠로 내리고 오른쪽 끝을 표와 맞춘다.
import sys
sys.path.insert(0, ".")
import ddx
from dd import D, INK, MUTED, SOFT, RULE, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 1000, 560
d = D(W, H, "KUBE-PROXY · MODES IN 1.37 · HOW EACH ONE LOOKS UP",
      "모드는 백엔드를 무엇으로 찾느냐로 갈린다",
      "Kubernetes 1.37 기준 Linux 모드는 iptables·ipvs·nftables 셋이고 iptables 가 기본이다. "
      "ipvs 는 폐기 예정이며 SNAT 에서 iptables 를 일부 병용한다. nftables 는 1.33 GA 이고 kernelspace 는 Windows 전용이다.",
      lead="1.37 기준 · Linux 셋, Windows 하나 · ipvs 는 폐기 예정")

X0, GAP = 24, 12
COLS = [(148, "모드"), (324, "무엇으로 찾나"), (224, "1.37 상태"), (220, "iptables 사용")]
# 합계: 148 + 324 + 224 + 220 + 3*12 = 952 (X0=24 ~ 976)
TOTAL_W = sum(w for w, _ in COLS) + GAP * (len(COLS) - 1)
HY, RY0, RH = 120, 136, 64
XS = []; x = X0
for w, name in COLS:
    XS.append((x, w))
    d.t(x + w // 2, HY, name, 13, SOFT, KR, "middle", 600)
    x += w + GAP

ROWS = [
    ("iptables", INFO, ("규칙 순차 평가", "확률 규칙으로 선택"), ("기본값", INFO), "사용"),
    ("ipvs", INK, ("커널 해시 테이블 조회", "스케줄러 11종 · 기본 rr(round-robin)"), ("1.35 deprecated", WARN), "일부 병용(SNAT 폴백)"),
    ("nftables", INK, ("맵 · 집합 조회", "iptables 의 후계 API"), ("1.33 GA · 커널 5.13+", OK), "미사용 · nft"),
    ("kernelspace", INK, ("Windows HNS · VFP", None), ("Windows 노드 전용", None), "미사용 · HNS · VFP"),
]


def cellbox(i, y, c):
    cx0, cw = XS[i]
    if c:
        d.o.append(f'<rect x="{cx0}" y="{y}" width="{cw}" height="{RH}" rx="6" fill="{c}12" stroke="{c}" stroke-width="1.2"/>')
    else:
        d.box(cx0, y, cw, RH, PAPER2, RULE, 1.0, 6)
    return cx0, cw


for r, (mode, mc, how, now, ipt) in enumerate(ROWS):
    y = RY0 + r * (RH + GAP)
    cx0, cw = cellbox(0, y, None)
    d.t(cx0 + cw // 2, y + 38, mode, 13, mc, MONO, "middle", 600)
    cx0, cw = cellbox(1, y, None)
    t, s = how
    if s:
        d.t(cx0 + 16, y + 27, ddx.fit(t, 13, cw - 28, t), 13, INK, KR, "start", 600)
        d.t(cx0 + 16, y + 50, ddx.fit(s, 13, cw - 24, s), 13, MUTED, KR, "start")
    else:
        d.t(cx0 + 16, y + 38, ddx.fit(t, 13, cw - 28, t), 13, INK, KR, "start", 600)
    txt, c = now
    cx0, cw = cellbox(2, y, c)
    d.t(cx0 + cw // 2, y + 38, ddx.fit(txt, 13, cw - 20, txt), 13, c or MUTED, KR, "middle", 600 if c else 400)
    cx0, cw = cellbox(3, y, None)
    d.t(cx0 + cw // 2, y + 38, ddx.fit(ipt, 13, cw - 16, ipt), 13, MUTED, KR, "middle")

# 제거된 모드 — 표와 오른쪽 끝 정확히 일치 (TOTAL_W = 952)
WY = RY0 + 4 * (RH + GAP) + 4
d.box(X0, WY, TOTAL_W, 44, PAPER, RULE, 0.9, 6)
d.t(X0 + 18, WY + 27, "userspace", 13, SOFT, MONO, "start", 600)
d.t(X0 + 136, WY + 27, "자체 프로세스가 중계 · 1.23 deprecated · 1.26 제거 · 선택 불가", 13, BAD, KR, "start")

d.legend(512, [("기본값", INFO), ("폐기 예정", WARN), ("GA", OK), ("제거됨", BAD)])
d.save("04-02.kube-proxy-modes.svg")
print("ok kube-proxy-modes")
