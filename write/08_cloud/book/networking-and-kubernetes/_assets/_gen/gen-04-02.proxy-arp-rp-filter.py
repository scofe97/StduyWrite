# 04-02.proxy-arp-rp-filter — Pod 가 169.254.1.1 MAC 을 묻고, 물리 NIC 로 들어오는 패킷의 rp_filter 판정을 거치는 왕복
# 본문 요구: "Pod 안에서 기본 게이트웨이가 169.254.1.1 … ARP 로 묻는 순간 호스트의 calixxx 가 자기 MAC 으로 대신 응답(proxy_arp=1) …
#           호스트 tcpdump 에는 잡히는데 Pod 안에 안 닿으면 rp_filter 드롭(TcpExtIPReversePathFilter 증가) 의심 …
#           strict(1) 는 역방향 최선 경로가 수신 인터페이스가 아니면 드롭, loose(2) 는 어느 인터페이스로든 경로가 있으면 통과"
# 타입 스펙: type-sequence — 참여자 4개 레인(Pod eth0 · Host calixxx · Host 라우팅 · 물리 NIC · ens5)과 시간축 왕복.
#           Pod 발 패킷(/32 역경로 일치)은 strict(1) 에서도 통과하며, 물리 NIC 로 들어오는 패킷의 rp_filter 갈림길만 ALT 로 표현한다.
import sys
sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 1000, 648
d = D(W, H, "SEQUENCE · CALICO PROXY_ARP & RP_FILTER",
      "Pod 가 169.254.1.1 의 MAC 을 묻고 rp_filter 로 판정되는 왕복",
      "Pod eth0 이 기본 게이트웨이 169.254.1.1 의 MAC 을 ARP 로 물으면 Host calixxx 가 proxy_arp=1 로 자기 MAC 을 대신 응답한다. "
      "Pod 발 패킷은 /32 역경로가 같은 calixxx 라 strict(1) 에서도 통과하고, 외부에서 물리 NIC 로 들어오는 패킷이 rp_filter 로 검증된다. "
      "strict(1) 는 비대칭 복귀만 드롭(TcpExtIPReversePathFilter 증가)하고 대칭이면 통과하며, loose(2) 는 비대칭도 통과한다.",
      lead="Pod 발 패킷은 strict(1) 에서도 통과하고, 물리 NIC 로 들어오는 비대칭 패킷에서 rp_filter 가 갈린다")

# 참여자 4개 레인 (모든 좌표 4의 배수; LX[1]..LX[2] 폭 296px 확보로 드롭 라벨이 생명선을 넘지 않게 배치)
LX = [112, 328, 624, 868]
LW = [184, 184, 184, 192]
ACTORS = [
    ("Pod eth0", "10.244.242.66"),
    ("Host calixxx", "proxy_arp = 1"),
    ("Host 라우팅", "FIB · rp_filter"),
    ("물리 NIC · ens5", "외부 · 보조 NIC 수신"),
]
Y0, LH = 96, 48
BOT = 584

# 생명선 (먼저 그려서 위 요소 뒤에 놓는다)
for cx in LX:
    d.line(cx, Y0 + LH + 4, cx, BOT, RULE, 1.0, "3 5")

# 참여자 머리 상자
for cx, w, (nm, sub) in zip(LX, LW, ACTORS):
    d.box(cx - w // 2, Y0, w, LH, PAPER2, RULE, 1.0, 6)
    d.t(cx, Y0 + 20, nm, 13, INK, KR, "middle", 600)
    sfam = KR if any("가" <= ch <= "힣" for ch in sub) else MONO
    d.t(cx, Y0 + 40, sub, 13 if sfam == KR else 12, MUTED, sfam, "middle")

# 활성화 막대 (w=8, 레인 중심)
for cx, ya, yb in ((LX[1], 176, 236), (LX[1], 264, 324), (LX[2], 308, 372)):
    d.o.append(f'<rect x="{cx-4}" y="{ya}" width="8" height="{yb-ya}" fill="{INK}10" stroke="{MUTED}" stroke-width="0.8"/>')


def seq_msg(i, j, y, label, c, mk, dash=None, lx=None):
    x1, x2 = LX[i], LX[j]
    dir_ = 1 if x2 > x1 else -1
    d.path(f"M {x1+10*dir_} {y} L {x2-12*dir_} {y}", c, 1.5, m=mk, dash=dash)
    mx = (x1 + x2) // 2 if lx is None else lx
    fam = KR if any("가" <= ch <= "힣" for ch in label) else MONO
    d.t(mx, y - 10, label, 13 if fam == KR else 12, c, fam, "middle", 600)


# 1~4 Pod 발 왕복 및 호스트 진입 (/32 역경로 일치 → strict 1 통과)
seq_msg(0, 1, 184, "1 ARP Who-has 169.254.1.1", INFO, "info")
seq_msg(1, 0, 228, "2 대리 응답 (calixxx MAC)", OK, "ok", dash="6 4")
seq_msg(0, 1, 272, "3 송신 (목적 MAC=calixxx)", ACC, "acc")
seq_msg(1, 2, 316, "4 /32 대칭 · strict(1) 통과", OK, "ok")

# 5 외부/물리 NIC 수신 방향 (본문 증상: 호스트 tcpdump 잡힘 → Pod 전달 전 rp_filter 검사)
seq_msg(3, 2, 364, "5 물리 NIC 수신 (rp_filter 검사)", INFO, "info")

# ALT 복합 프래그먼트 (Host 라우팅 → Pod eth0 방향의 rp_filter 판정)
FX, FY, FW, FH = 48, 388, 600, 188
DIV1, DIV2 = 456, 516
d.o.append(f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" fill="{INK}08" stroke="{RULE}" stroke-width="1.0"/>')
# ALT 연산자 탭 (eyebrow 8px MONO, fill=MUTED)
d.o.append(f'<rect x="{FX}" y="{FY}" width="44" height="18" rx="2" fill="{PAPER}" stroke="{RULE}" stroke-width="1.0"/>')
d.t(FX + 22, FY + 12, "ALT", 8, MUTED, MONO, "middle", 600)

# Region 1: rp_filter = 1 (strict · 비대칭 복귀 드롭)
d.t(FX + 52, FY + 16, "[rp_filter=1 · strict · 비대칭 복귀]", 13, BAD, KR, "start", 600)
DY = 428
d.path(f"M {LX[2]-10} {DY} L {LX[2]-62} {DY}", BAD, 1.6, m="bad")
xm = LX[2] - 74
d.line(xm - 6, DY - 6, xm + 6, DY + 6, BAD, 1.8)
d.line(xm - 6, DY + 6, xm + 6, DY - 6, BAD, 1.8)
d.t(xm - 14, DY - 4, "6a 드롭 · Pod 미도달", 13, BAD, KR, "end", 600)
d.t(xm - 14, DY + 14, "TcpExtIPReversePathFilter", 11, MUTED, MONO, "end")

# ALT 영역 구분 점선 1
d.line(FX + 8, DIV1, FX + FW - 8, DIV1, RULE, 1.0, "4 3")

# Region 2: rp_filter = 1 (strict · 대칭 경로 통과)
d.t(FX + 52, DIV1 + 20, "[rp_filter=1 · strict · 대칭 경로]", 13, OK, KR, "start", 600)
seq_msg(2, 0, 504, "6b 정상 통과 · Pod 전달", OK, "ok", lx=(LX[1] + LX[2]) // 2)

# ALT 영역 구분 점선 2
d.line(FX + 8, DIV2, FX + FW - 8, DIV2, RULE, 1.0, "4 3")

# Region 3: rp_filter = 2 (loose · 비대칭 경로 통과)
d.t(FX + 52, DIV2 + 20, "[rp_filter=2 · loose · 비대칭 경로]", 13, OK, KR, "start", 600)
seq_msg(2, 0, 564, "6c 통과 · Pod 전달", OK, "ok", lx=(LX[1] + LX[2]) // 2)

d.legend(600, [("요청 · 수신 검사", INFO), ("핵심 전달 (focal)", ACC), ("대리 응답 · 통과", OK), ("비대칭 strict 드롭", BAD)])
d.save("04-02.proxy-arp-rp-filter.svg")
print("ok proxy-arp-rp-filter")
