# 04-02.nine-step-check — Pod 에서 출발해 배선·규칙·상태·경로를 아홉 번에 이어 확인하는 순서
# 본문 요구: "1번은 로컬 kubectl, 2~9번은 워커 노드 root … 1~2번은 배선(CNI), 3~5번은 규칙(kube-proxy),
#           6번은 상태(conntrack), 7~9번은 경로(라우팅·이웃) … 어디서 끊기는지가 곧 어느 컴포넌트의 문제인지"
# 타입 스펙: type-process — 단계 머리 + 같은 의미 슬롯(이름 · 명령 · 기대값)이 칸마다 같은 자리에 반복된다.
#           focal 은 서비스 주소가 Pod 주소로 바뀌는 5번 DNAT 칸.
import sys
sys.path.insert(0, ".")
import ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, PAPER2, KR, MONO

W, H = 1000, 628
d = D(W, H, "CALICO + IPTABLES MODE · NINE-STEP CHECK",
      "아홉 명령이 배선에서 경로까지 한 줄로 이어집니다",
      "1번은 로컬 kubectl 로, 2~9번은 워커 노드 root 로 실행한다. 1~2번은 CNI 배선, 3~5번은 kube-proxy 규칙, "
      "6번은 conntrack 상태, 7~9번은 라우팅·이웃 경로를 점검해 끊긴 자리로 의심 컴포넌트를 가른다.",
      lead="1번은 로컬(kubectl), 2~9번은 워커 노드(root) · 끊긴 줄이 곧 의심 컴포넌트다")

CW, CH, GAP = 200, 108, 16
BX0 = 128
ROWS = [
    ("배선", "CNI · veth", INFO, 136, [
        ("1 · Pod 의 길", ["kubectl exec probe", "-- ip route"], "via 169.254.1.1"),
        ("2 · cali 인터페이스", ["ip link | grep cali"], "cali 수 = 비호스트 Pod"),
    ]),
    ("규칙", "kube-proxy", WARN, 292, [
        ("3 · 진입 체인", ["iptables -t nat -L", "KUBE-SERVICES -n"], "VIP → KUBE-SVC-…"),
        ("4 · 서비스 체인", ["iptables -t nat -L", "KUBE-SVC-… -n"], "random prob 0.5"),
        ("5 · 엔드포인트 체인", ["iptables -t nat -L", "KUBE-SEP-… -n"], "DNAT → $POD_IP:53"),
    ]),
    ("상태·경로", "conntrack·경로", OK, 448, [
        ("6 · conntrack 장부", ["conntrack -L", "-d 10.96.0.10"], "ASSURED · 30/120초"),
        ("7 · 경로 예측", ["ip route get", "$POD_IP"], "cali… / via 노드 IP"),
        ("8 · 이웃 캐시", ["ip neigh"], "REACHABLE·PERMANENT"),
        ("9 · 실측 검증", ["traceroute -n", "$POD_IP"], "예측 hop 과 일치"),
    ]),
]


def bx(j):
    return BX0 + j * (CW + GAP)


# 실행 위치 구획 띠 (1번 로컬 vs 2~9번 워커 노드)
d.o.append(f'<rect x="{bx(0)-4}" y="106" width="{CW+8}" height="24" rx="4" fill="{INFO}18" stroke="{INFO}" stroke-width="0.9"/>')
d.t(bx(0) + CW // 2, 123, "로컬 (kubectl)", 13, INFO, KR, "middle", 600)

d.o.append(f'<rect x="{bx(1)-4}" y="106" width="{CW*3+GAP*2+8}" height="24" rx="4" fill="{PAPER2}" stroke="{RULE}" stroke-width="0.9"/>')
d.t(bx(1) + (CW * 3 + GAP * 2) // 2, 123, "2~9번 · 대상 워커 노드 (root / sudo)", 13, MUTED, KR, "middle", 600)

for band, comp, bc, by, steps in ROWS:
    d.t(64, by + CH // 2 - 4, band, 13, bc, KR, "middle", 600)
    d.t(64, by + CH // 2 + 16, comp, 13, SOFT, KR, "middle")
    for j, (name, cmds, exp) in enumerate(steps):
        focal = name.startswith("5")
        c = ACC if focal else bc
        x = bx(j)
        d.tone(x, by, CW, CH, c, 6, "14", 1.4 if focal else 1.1)
        d.t(x + 10, by + 24, ddx.fit(name, 13, CW - 16, name), 13, c, KR, "start", 600)
        for k, ln in enumerate(cmds):
            d.t(x + 10, by + 48 + k * 17, ddx.fit(ln, 11, CW - 16, ln), 11, INK, MONO, "start")
        efam = KR if any("가" <= ch <= "힣" for ch in exp) else MONO
        esize = 13 if efam == KR else 11
        d.t(x + 10, by + 95, ddx.fit(exp, esize, CW - 16, exp), esize, MUTED, efam, "start")
        if j < len(steps) - 1:
            d.arrow([(x + CW + 2, by + CH // 2), (x + CW + GAP - 4, by + CH // 2)], SOFT, "soft", 1.3)

# 줄 바꿈 화살표
for (_, _, _, by, steps), (_, _, _, ny, _) in zip(ROWS, ROWS[1:]):
    xa = bx(len(steps) - 1) + CW // 2
    xb = bx(0) + CW // 2
    ym = by + CH + 24
    d.arrow([(xa, by + CH + 2), (xa, ym), (xb, ym), (xb, ny - 4)], SOFT, "soft", 1.3)

d.legend(580, [("배선 · 1~2번(CNI)", INFO), ("규칙 · 3~5번(kube-proxy)", WARN), ("상태·경로 · 6~9번", OK), ("DNAT 변환 칸", ACC)])
d.save("04-02.nine-step-check.svg")
print("ok nine-step-check")
