# 02-04.triage-decision-flow — 커널 데이터패스 진단 분기 흐름 (§6 Mermaid 대체)
# 본문 요구: "6. 커널 데이터패스 진단 순서" 절. 금지된 Mermaid 코드 블록을 정적 SVG로 교체한다.
#           송신(Egress) 경로 순서대로 netns/veth → 라우팅 → Conntrack(-200) → Netfilter(0)
#           → TC/XDP eBPF → 양단 tcpdump [S] 대조(focal) → 수신 응답 [S.]을 분기 판정한다.
# 타입 스펙: type-flowchart — 타원(rx=20) 시작/종료, 마름모 판정(≤3출구), 사각형 조치.
#           단 하나의 핵심 분기(6 양단 tcpdump [S])에 coral focal 적용, 직각 화살표만 사용.
import sys
sys.path.insert(0, ".")
from dd import D, INK, MUTED, RULE, ACC, OK, BAD, INFO, PAPER2, KR, MONO

W = 920
SPINE_X = 248
DW, DH = 136, 28
ACT_X, ACT_W, ACT_H = 464, 432, 56
Y0, STRIDE = 200, 88

# (질문, 우측 분기 라벨, 아래 분기 라벨, 조치 명령, 조치 관측 단서, focal여부)
STEPS = [
    ("1 netns·veth 정상?", "실패", "정상",
     "ip netns · ip link · bridge link", "veth·브리지 DOWN 확인", False),
    ("2 라우팅·next-hop?", "오경로", "정상",
     "ip route get 198.51.100.10 · ip rule", "출력 NIC·게이트웨이 점검", False),
    ("3 Conntrack(-200)?", "포화", "여유",
     "conntrack -C/-S · nf_conntrack_max", "count≈max · insert_failed", False),
    ("4 Netfilter(0) 차단?", "차단", "통과",
     "iptables -t nat/filter -nvL · nft", "DROP·REJECT 카운터 증가", False),
    ("5 TC·XDP eBPF?", "드롭", "통과",
     "tc filter · bpftool prog show", "TC·XDP 패킷 폐기 점검", False),
    ("6 양단 tcpdump [S]?", "미도착", "수신 [S]",
     "양단 tcpdump -nn · ethtool -S", "발신 무→송신 · 수신 무→ACL", True),
    ("7 수신 응답 [S.]?", "무응답", "[S.] 수신",
     "수신 INPUT · rp_filter · ss -lnt", "방화벽·역경로·accept 큐", False),
]

LAST_CY = Y0 + (len(STEPS) - 1) * STRIDE
END_Y = LAST_CY + DH + 32
LEG_Y = END_Y + 64
H = LEG_Y + 56

d = D(W, H, "KERNEL DATAPATH · 02-04 §6",
      "커널 데이터패스 진단 분기 흐름",
      "송신(Egress) 경로를 따라 netns/veth, 라우팅, Conntrack(-200), Netfilter Filter(0), "
      "TC/XDP eBPF, 양단 tcpdump [S] 대조, 수신 응답 [S.] 순서로 패킷 손실 지점을 좁히는 흐름도.",
      lead="송신(Egress) 기준 1→7 순서로 확인합니다 · Conntrack(-200)이 Filter(0)보다 먼저 돕니다.")

def diamond(cx, cy, dw, dh, fill, stroke, sw=1.2):
    pts = f"{cx},{cy - dh} {cx + dw},{cy} {cx},{cy + dh} {cx - dw},{cy}"
    d.o.append(f'<polygon points="{pts}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

# 1) 화살표 먼저 그려 z-order 확보
START_Y, START_H = 100, 40
d.path(f"M {SPINE_X} {START_Y + START_H} L {SPINE_X} {Y0 - DH - 2}", INFO, 1.5, m="info")

for i, (_, rlab, dlab, _, _, focal) in enumerate(STEPS):
    cy = Y0 + i * STRIDE
    # 우측 분기 화살표 (이상 → 조치)
    d.path(f"M {SPINE_X + DW} {cy} L {ACT_X - 4} {cy}", BAD, 1.5, m="bad")
    d.t((SPINE_X + DW + ACT_X) // 2, cy - 8, rlab, 12, BAD, KR, "middle", 600)
    # 아래 통과 화살표
    next_top = (Y0 + (i + 1) * STRIDE - DH) if i < len(STEPS) - 1 else END_Y
    d.path(f"M {SPINE_X} {cy + DH} L {SPINE_X} {next_top - 2}", OK, 1.5, m="ok")
    d.t(SPINE_X + 12, (cy + DH + next_top) // 2 + 4, dlab, 12, OK, KR, "start", 600)

# 2) 시작 타원 (rx=20)
d.box(SPINE_X - 160, START_Y, 320, START_H, f"{INFO}14", INFO, 1.3, 20)
d.t(SPINE_X, START_Y + 25, "시작: 패킷 미도달 (Pod→198.51.100.10:8080)", 12, INK, KR, "middle", 600)

# 3) 7단계 마름모 판정 + 우측 사각형 조치
for i, (q, _, _, cmd, cue, focal) in enumerate(STEPS):
    cy = Y0 + i * STRIDE
    if focal:
        diamond(SPINE_X, cy, DW, DH, f"{ACC}1A", ACC, 1.5)
        d.t(SPINE_X, cy + 5, q, 13, ACC, KR, "middle", 600)
    else:
        diamond(SPINE_X, cy, DW, DH, PAPER2, INFO, 1.2)
        d.t(SPINE_X, cy + 5, q, 13, INK, KR, "middle", 600)

    d.box(ACT_X, cy - ACT_H // 2, ACT_W, ACT_H, f"{BAD}10", BAD, 1.1, 6)
    d.t(ACT_X + 14, cy - 4, cmd, 12, INK, MONO, "start", 600)
    d.t(ACT_X + 14, cy + 16, cue, 12, MUTED, KR, "start")

# 4) 종료 타원 (rx=20) + 우측 수신(Ingress) 참고 상자
d.box(SPINE_X - 160, END_Y, 320, 40, f"{OK}18", OK, 1.3, 20)
d.t(SPINE_X, END_Y + 25, "L3·L4 통과 → 상위 L7 대화(§5) 점검", 13, OK, KR, "middle", 600)

d.box(ACT_X, END_Y, ACT_W, 40, f"{INFO}10", INFO, 1.0, 6)
d.t(ACT_X + 14, END_Y + 25, "수신: NIC→XDP→tcpdump→TC→Conntrack(-200)→INPUT", 12, MUTED, KR, "start")

d.legend(LEG_Y, [
    ("단계 판정", INFO),
    ("핵심 분기 (양단 캡처)", ACC),
    ("이상 시 진단·조치", BAD),
    ("통과", OK),
])
d.save("02-04.triage-decision-flow.svg")
print("ok triage-decision-flow")
