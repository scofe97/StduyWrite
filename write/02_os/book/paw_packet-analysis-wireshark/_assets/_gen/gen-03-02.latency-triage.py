# 03-02 §4 — 느릴 때 경로·커널 큐, 수신 측 처리, 패킷 유실, 서버 앱 처리 넷을 가르는 순서.
# 비교 기준(평소 RTT, MSS·반대 창)과 네 번째 서버 앱 처리(tcp.time_delta) 분기를 포함한다.
# 타입 스펙: type-flowchart — 조건에 따라 갈라지는 판단 논리. focal 은 수신 창 축소 분기 하나.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, OK, WARN, INFO, PAPER2, RULE, KR, MONO

class D12(D):
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.t(12, 74, lead, 12, MUTED, KR, "start")
    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 100
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            x += 44 + len(lab) * 13

W, H = 900, 916
d = D12(W, H, "PACKET ANALYSIS WITH WIRESHARK · 03-02 §4",
      "느릴 때 무엇부터 가르나",
      "handshake 시각(평소 RTT 대비), tcp.window_size(MSS·반대 창 대비), tcp.analysis.flags(재전송·중복 ACK) 순으로 가르고, 셋 다 정상이면 서버 앱 처리 지연(요청→첫 응답 tcp.time_delta)으로 좁힌다.",
      "handshake · 수신 창 · 재전송을 거르면 남은 것은 서버 앱 처리 지연입니다")

CX, RX = 252, 660
RW = 328
R_LEFT = RX - RW / 2

def oval(cx, y, w, h, txt, c=INK):
    d.o.append(f'<rect x="{cx - w / 2}" y="{y}" width="{w}" height="{h}" rx="20" '
               f'fill="{PAPER2}" stroke="{c}" stroke-width="1.2"/>')
    d.t(cx, y + h / 2 + 5, txt, 13, c, KR, "middle", 600)

def step(cx, y, w, h, title, sub, c=None):
    if c: d.tone(cx - w / 2, y, w, h, c, 6)
    else: d.box(cx - w / 2, y, w, h, PAPER2, RULE, 1.0, 6)
    d.t(cx, y + 25, title, 13, c if c else INK, KR, "middle", 600)
    fam = KR if any("가" <= ch <= "힣" for ch in sub) else MONO
    d.t(cx, y + 48, sub, 12, MUTED, fam)

def diamond(cx, y, hw, hh, line1, line2=None, focal=False):
    cy, c = y + hh, (ACC if focal else INK)
    d.o.append(f'<polygon points="{cx},{y} {cx + hw},{cy} {cx},{y + 2 * hh} {cx - hw},{cy}" '
               f'fill="{ACC + "12" if focal else PAPER2}" stroke="{c}" stroke-width="{1.4 if focal else 1.1}"/>')
    if line2:
        d.t(cx, cy - 3, line1, 13, c, KR, "middle", 600)
        fam2 = KR if any("가" <= ch <= "힣" for ch in line2) else MONO
        d.t(cx, cy + 16, line2, 12, MUTED, fam2)
    else:
        d.t(cx, cy + 5, line1, 13, c, KR, "middle", 600)

Y_S   = 100     # h=40 -> bot 140
Y_D1  = 184     # hh=44 -> mid 228, bot 272
Y_R1  = 194     # h=68  -> mid 228
Y_D2  = 316     # hh=44 -> mid 360, bot 404
Y_R2  = 326     # h=68  -> mid 360, bot 394
Y_D2B = 444     # hh=38 -> mid 482, bot 520
Y_OK  = 568     # h=40  -> mid 588, bot 608
Y_D3  = 628     # hh=44 -> mid 672, bot 716
Y_S5  = 638     # h=68  -> mid 672, bot 706
Y_APP = 764     # h=68  -> mid 798, bot 832

# 화살표 (전부 직교, 길이 >= 40px)
d.arrow([(CX, Y_S + 40), (CX, Y_D1 - 4)], MUTED, "ar", 1.5)
d.arrow([(CX + 160, Y_D1 + 44), (R_LEFT - 4, Y_R1 + 34)], WARN, "warn", 1.5)
d.arrow([(CX, Y_D1 + 88), (CX, Y_D2 - 4)], MUTED, "ar", 1.5)
d.arrow([(CX + 160, Y_D2 + 44), (R_LEFT - 4, Y_R2 + 34)], ACC, "acc", 1.5)
d.arrow([(CX, Y_D2 + 88), (CX, Y_D3 - 4)], MUTED, "ar", 1.5)
d.arrow([(RX, Y_R2 + 68), (RX, Y_D2B - 4)], ACC, "acc", 1.5)
d.arrow([(RX, Y_D2B + 76), (RX, Y_OK - 4)], OK, "ok", 1.5)
d.arrow([(RX - 132, Y_D2B + 38), (CX + 8, Y_D2B + 38)], MUTED, "ar", 1.5)
d.arrow([(CX + 160, Y_D3 + 44), (R_LEFT - 4, Y_S5 + 34)], INFO, "info", 1.5)
d.arrow([(CX, Y_D3 + 88), (CX, Y_APP - 4)], WARN, "warn", 1.5)

# 노드
oval(CX, Y_S, 232, 40, "시작: 응답이 느림")
diamond(CX, Y_D1, 160, 44, "1 handshake 지연?", "평소 RTT 초과 · SYN 재전송")
step(RX, Y_R1, RW, 68, "경로 · 커널 큐 점검", "ping · traceroute · SYN/accept 큐", c=WARN)
diamond(CX, Y_D2, 160, 44, "2 수신 창 축소?", "실제 창 < MSS·반대 창", focal=True)
step(RX, Y_R2, RW, 68, "수신 측 처리 점검", "앱 read() · sysctl tcp_rmem", c=ACC)
diamond(RX, Y_D2B, 132, 38, "2b 재측정 후 개선?")
oval(RX, Y_OK, 232, 40, "해결 · 진단 종료", OK)
diamond(CX, Y_D3, 160, 44, "3 재전송 · 중복 ACK?", "tcp.analysis.flags 집계")
step(RX, Y_S5, RW, 68, "§5 시퀀스 분석으로", "유실 · 순서 · ZeroWindow 판독", c=INFO)
step(CX, Y_APP, 320, 68, "4 서버 앱 처리 지연", "요청→첫 응답 tcp.time_delta", c=WARN)

# 분기 라벨 (선에서 12~16px 이격)
d.t((CX + 160 + R_LEFT) / 2, Y_D1 + 32, "예", 12, WARN, KR, "middle", 600)
d.t(CX + 16, Y_D1 + 114, "아니오", 12, MUTED, KR, "start", 600)
d.t((CX + 160 + R_LEFT) / 2, Y_D2 + 32, "예", 12, ACC, KR, "middle", 600)
d.t(CX + 16, Y_D2 + 114, "아니오", 12, MUTED, KR, "start", 600)
d.t(RX + 16, Y_R2 + 94, "조치 후 재측정", 12, ACC, KR, "start")
d.t((CX + RX - 132) / 2, Y_D2B + 26, "아니오", 12, MUTED, KR, "middle", 600)
d.t(RX + 16, Y_D2B + 102, "예", 12, OK, KR, "start", 600)
d.t((CX + 160 + R_LEFT) / 2, Y_D3 + 32, "예", 12, INFO, KR, "middle", 600)
d.t(CX + 16, Y_D3 + 114, "아니오", 12, WARN, KR, "start", 600)

d.legend(H - 52, [("수신 창 분기 (사례)", ACC), ("경로·큐·서버 앱 조치", WARN), ("해결 종료", OK), ("§5 시퀀스 분석", INFO)])
d.save("03-02.latency-triage.svg")
