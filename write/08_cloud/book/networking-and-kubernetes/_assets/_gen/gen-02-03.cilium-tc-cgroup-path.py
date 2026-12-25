# 02-03.cilium-tc-cgroup-path — 기존 kube-proxy(iptables) 경로 vs Cilium eBPF(cgroup·TC) 대체 경로
# 본문 요구: 같은 ClusterIP(10.96.192.224:8080) 요청이 상단(A1~A4: kube-proxy iptables Netfilter 다중 체인 선형 순회)과
#           하단(B1~B4: Cilium cgroup/connect4 소켓 훅 + cilium_lb4_services_v2 O(1) 조회 + veth TC 훅)을 지나는 차이를 보인다.
#           호스트 Netfilter·iptables 훅 자체 우회는 eBPF Host-Routing(bpf.masquerade=true 등) 활성 조건임을 구분한다.
# 타입 스펙: type-data-flow — 상하 2트랙(기존 vs 개선) × 4단계 비교 흐름. focal 1곳(B2 BPF 해시맵 조회).
import sys; sys.path.insert(0, ".")
import ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 960, 608
d = D(W, H, "CILIUM DATA PATH · IPTABLES VS EBPF",
      "Cilium eBPF 경로 — cgroup·TC 훅으로 Service 규칙 순회를 대체한다",
      "같은 ClusterIP 요청(10.96.192.224:8080)에 대해 상단 A1~A4 는 kube-proxy iptables 가 Netfilter 에서 "
      "규칙 리스트를 O(N) 선형 순회하고, 하단 B1~B4 는 Cilium 이 cgroup/connect4 훅과 cilium_lb4_services_v2 "
      "해시맵 O(1) 조회, veth TC 훅으로 kube-proxy Service 규칙 순회를 대체한다. "
      "호스트 Netfilter·iptables 훅 자체 우회는 eBPF Host-Routing 활성 조건에서 적용된다.",
      lead="상단 A1~A4 기존 iptables 선형 순회 · 하단 B1~B4 Cilium cgroup + TC (호스트 훅 우회는 Host-Routing 조건)")

# ── 시작 요청 배너 ──
d.tone(24, 96, 912, 40, INFO, 6, "10", 1.2)
d.t(40, 121, "시작: 10.244.1.11 → 10.96.192.224:8080", 13, INFO, KR, "start", 600)

# 좌표 — 4단계 열 (카드 x·폭·간격 모두 4의 배수)
CW, CH, GAP, STRIDE = 164, 84, 32, 196
CX = [246, 442, 638, 834]                           # 카드: [164..328, 360..524, 556..720, 752..916]
LANE_X, LANE_W, LANE_H = 24, 912, 148
YA, YB = 156, 360                                   # 상단 A 트랙, 하단 B 트랙


def track(y, title, sub1, sub2, c):
    d.box(LANE_X, y, LANE_W, LANE_H, PAPER2, RULE, 1.0, 8)
    d.o.append(f'<rect x="{LANE_X}" y="{y}" width="4" height="{LANE_H}" rx="2" fill="{c}"/>')
    d.t(40, y + 52, title, 13, c, KR, "start", 600)
    d.t(40, y + 76, sub1, 12, MUTED, MONO if all(ord(ch) < 128 or ch in '·' for ch in sub1) else KR, "start")
    d.t(40, y + 98, sub2, 12, SOFT, MONO if all(ord(ch) < 128 or ch in '·' for ch in sub2) else KR, "start")


def node(cx, cy, t, s1, s2, c, focal=False):
    x, y = cx - CW // 2, cy - CH // 2
    if focal:
        d.o.append(f'<rect x="{x}" y="{y}" width="{CW}" height="{CH}" rx="6" '
                   f'fill="{ACC}14" stroke="{ACC}" stroke-width="1.5"/>')
        tc = ACC
    else:
        d.tone(x, y, CW, CH, c, 6, "0E", 1.2)
        tc = c
    is_mono_t = all(ord(ch) < 128 or ch in '/·()' for ch in t)
    d.t(cx, cy - 18, ddx.fit(t, 12 if is_mono_t else 13, CW - 10, t),
        12 if is_mono_t else 13, tc, MONO if is_mono_t else KR, "middle", 600)
    is_mono_1 = all(ord(ch) < 128 or ch in '·→:()' for ch in s1)
    d.t(cx, cy + 4, ddx.fit(s1, 11 if is_mono_1 else 13, CW - 10, s1),
        11 if is_mono_1 else 13, INK if focal else MUTED, MONO if is_mono_1 else KR)
    is_mono_2 = all(ord(ch) < 128 or ch in '·→:()' for ch in s2)
    d.t(cx, cy + 26, ddx.fit(s2, 11 if is_mono_2 else 13, CW - 10, s2),
        11 if is_mono_2 else 13, ACC if focal else SOFT, MONO if is_mono_2 else KR)


def link_track(cy, nums, cols, mks):
    # 첫 진입 화살표는 왼쪽 레인 라벨 영역(x=132)에서 1번 카드(x=164)로
    d.path(f"M 132 {cy} L {CX[0] - CW // 2 - 4} {cy}", cols[0], 1.5, m=mks[0])
    d.t(146, cy - 12, nums[0], 12, cols[0], MONO, "middle", 600)
    for i in range(3):
        x1 = CX[i] + CW // 2 + 2
        x2 = CX[i + 1] - CW // 2 - 4
        d.path(f"M {x1} {cy} L {x2} {cy}", cols[i + 1], 1.5, m=mks[i + 1])
        d.t((x1 + x2) // 2, cy - 12, nums[i + 1], 12, cols[i + 1], MONO, "middle", 600)


# ── 상단 트랙 A: 기존 kube-proxy iptables ──
track(YA, "기존 경로", "kube-proxy", "iptables", WARN)
CYA = YA + 76
node(CX[0], CYA, "소켓 송신", "10.96.192.224:8080", "veth → 호스트 진입", WARN)
node(CX[1], CYA, "Netfilter 훅", "PREROUTING·OUTPUT", "skb · ct(-200)", WARN)
node(CX[2], CYA, "nat 선형 순회", "KUBE-SVC → SEP", "규칙 리스트 O(N)", BAD)
node(CX[3], CYA, "DNAT 후 전달", "10.244.1.66:8080", "규칙 수 비례 비용", WARN)
link_track(CYA, ["A1", "A2", "A3", "A4"], [WARN, WARN, BAD, WARN], ["warn", "warn", "bad", "warn"])

# ── 중간 비교 구분 띠 (선 분절로 text-line 0 · 칩 좌우 16px 여유) ──
d.line(24, 332, 332, 332, RULE, 1.0, "6 5")
d.line(748, 332, 936, 332, RULE, 1.0, "6 5")
d.o.append(f'<rect x="348" y="318" width="384" height="28" rx="6" fill="{PAPER}" stroke="{ACC}" stroke-width="1.0"/>')
d.t(540, 337, "B2 Service 순회 대체 · Host-Routing 시 훅 우회", 13, ACC, KR)

# ── 하단 트랙 B: Cilium eBPF cgroup · TC ──
track(YB, "개선 경로", "Cilium eBPF", "cgroup · TC", OK)
CYB = YB + 76
node(CX[0], CYB, "cgroup/connect4", "소켓 시스템콜 훅", "패킷 생성 전 가로챔", OK)
node(CX[1], CYB, "BPF 해시맵 O(1)", "cilium_lb4_services_v2", "→ 10.244.1.66:8080", ACC, focal=True)
node(CX[2], CYB, "veth TC 훅", "cilium_ct4_global", "정책 · 조건부 훅 우회", OK)
node(CX[3], CYB, "백엔드 Pod 직행", "10.244.1.66:8080", "L7 시에만 Envoy 경유", OK)
link_track(CYB, ["B1", "B2", "B3", "B4"], [OK, ACC, OK, OK], ["ok", "acc", "ok", "ok"])

d.legend(544, [("시작 요청", INFO), ("기존 경로", WARN), ("O(N) 병목", BAD),
               ("BPF 해시맵 O(1)", ACC), ("eBPF 대체 경로", OK)])
d.save("02-03.cilium-tc-cgroup-path.svg")
print("ok cilium-tc-cgroup-path")
