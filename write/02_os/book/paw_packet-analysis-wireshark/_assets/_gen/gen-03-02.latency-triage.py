# 03-02 §4 — 느릴 때 경로·커널 큐인지 수신 측 처리인지 가르는 판단 순서.
# handshake 시각과 tcp.window_size 두 눈금, 그리고 수신 측 튜닝 후 재측정 분기를 보인다.
# 타입 스펙: type-flowchart — 조건에 따라 갈라지는 판단 논리. focal 은 수신 창 축소 분기 하나.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, OK, WARN, INFO, PAPER2, RULE, KR, MONO

W, H = 900, 696
d = D(W, H, "PACKET ANALYSIS WITH WIRESHARK · 03-02 §4",
      "느릴 때 무엇부터 가르나",
      "handshake 시각으로 경로·커널 큐 지연을 먼저 가르고, 이어 tcp.window_size 로 수신 측 처리 병목을 본다. 수신 측 조치 뒤에는 재측정으로 종료 또는 시퀀스 분석으로 분기한다.",
      "handshake 시각과 tcp.window_size 두 눈금으로 병목 위치를 가릅니다")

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

Y_S = 100       # h=40 -> bot 140
Y_D1 = 184      # hh=44 -> mid 228, bot 272
Y_R1 = 194      # h=68 -> mid 228
Y_D2 = 316      # hh=44 -> mid 360, bot 404
Y_R2 = 326      # h=68 -> mid 360, bot 394
Y_MID = 448     # h=68 -> mid 482, bot 516
Y_D3 = 444      # hh=38 -> mid 482, bot 520
Y_END = 568     # h=40 -> mid 588, bot 608

# 화살표 (최소 길이 40px 이상 확보, 직교만 사용)
d.arrow([(CX, Y_S + 40), (CX, Y_D1 - 4)], MUTED, "ar", 1.5)
d.arrow([(CX + 148, Y_D1 + 44), (R_LEFT - 4, Y_R1 + 34)], WARN, "warn", 1.5)
d.arrow([(CX, Y_D1 + 88), (CX, Y_D2 - 4)], MUTED, "ar", 1.5)
d.arrow([(CX + 148, Y_D2 + 44), (R_LEFT - 4, Y_R2 + 34)], ACC, "acc", 1.5)
d.arrow([(CX, Y_D2 + 88), (CX, Y_MID - 4)], MUTED, "ar", 1.5)
d.arrow([(RX, Y_R2 + 68), (RX, Y_D3 - 4)], ACC, "acc", 1.5)
d.arrow([(RX - 124, Y_D3 + 38), (CX + 148 + 4, Y_MID + 34)], MUTED, "ar", 1.5)
d.arrow([(RX, Y_D3 + 76), (RX, Y_END - 4)], OK, "ok", 1.5)
d.arrow([(CX, Y_MID + 68), (CX, Y_END - 4)], INFO, "info", 1.5)

# 노드
oval(CX, Y_S, 232, 40, "시작: 응답이 느림")
diamond(CX, Y_D1, 148, 44, "1 handshake 지연?", "SYN→ACK 시각")
step(RX, Y_R1, RW, 68, "경로 · 커널 큐 점검", "ping · traceroute · SYN 큐", c=WARN)
diamond(CX, Y_D2, 148, 44, "2 수신 창 축소?", "tcp.window_size", focal=True)
step(RX, Y_R2, RW, 68, "수신 측 처리 점검", "앱 read() 속도 · sysctl rmem", c=ACC)
step(CX, Y_MID, 296, 68, "재전송 · 중복 ACK 확인", "tcp.analysis.flags 로 판정 집계")
diamond(RX, Y_D3, 124, 38, "3 재측정 후 개선?")
oval(RX, Y_END, 232, 40, "해결 · 진단 종료", OK)
oval(CX, Y_END, 260, 40, "§5 시퀀스 분석으로", INFO)

# 분기 라벨 (선에서 12~16px 이격)
d.t((CX + 148 + R_LEFT) / 2, Y_D1 + 32, "예", 12, WARN, KR, "middle", 600)
d.t(CX + 16, Y_D1 + 114, "아니오", 12, MUTED, KR, "start", 600)
d.t((CX + 148 + R_LEFT) / 2, Y_D2 + 32, "예", 12, ACC, KR, "middle", 600)
d.t(CX + 16, Y_D2 + 114, "아니오", 12, MUTED, KR, "start", 600)
d.t(RX + 16, Y_R2 + 94, "조치 후 재측정", 12, ACC, KR, "start")
d.t((CX + 148 + RX - 124) / 2, Y_MID + 20, "아니오", 12, MUTED, KR, "middle", 600)
d.t(RX + 16, Y_D3 + 104, "예", 12, OK, KR, "start", 600)

d.legend(H - 52, [("수신 창 분기 (사례)", ACC), ("경로·큐 원인", WARN), ("해결 종료", OK), ("§5 시퀀스 분석", INFO)])
d.save("03-02.latency-triage.svg")
