# 타입 스펙: type-pyramid — 위아래로 마주 본 두 삼각형. 좁아지는 지점이 곧 결론.
# 출처: 《Computer Networking A Top-Down Approach》 9판 §4.5 Figure 4.31 (narrow-waisted hourglass) + RFC 1958 + RFC 3234
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, WARN, KR, MONO

W, H = 980, 608
d = D(W, H, "THE IP HOURGLASS · RFC 1958",
      "허리가 하나라서 자랐습니다",
      "인터넷 프로토콜 스택의 모래시계 그림. 위아래로는 프로토콜이 많고 네트워크 계층의 공통 규격은 IP 뿐이며, 오른쪽에 웹 캐시·DPI(L7), 방화벽·TCP 분리기(L4), NAT(L3·L4)가 읽고 고치는 계층을 표시해 허리가 굵어지는 압력을 보인다.",
      "목표는 연결성, 도구는 인터넷 프로토콜, 지능은 종단에 — RFC 1958")

LX, RX = 116, 644          # 넓은 쪽 (오른쪽 미들박스 카드 폭 264px 확보)
WL, WR = 300, 460          # 허리 (중심 x=380)
CX = (LX + RX) // 2        # 380
TOP, WT, WB, BOT = 116, 292, 340, 508

# 위쪽 깔때기
d.o.append(f'<path d="M {LX} {TOP} L {RX} {TOP} L {WR} {WT} L {WL} {WT} Z" '
           f'fill="{INK}0C" stroke="{RULE}" stroke-width="1.1"/>')
# 아래쪽 깔때기
d.o.append(f'<path d="M {WL} {WB} L {WR} {WB} L {RX} {BOT} L {LX} {BOT} Z" '
           f'fill="{INK}0C" stroke="{RULE}" stroke-width="1.1"/>')
# 허리 (focal 1곳)
d.o.append(f'<rect x="{WL}" y="{WT}" width="{WR - WL}" height="{WB - WT}" rx="4" '
           f'fill="{ACC}1E" stroke="{ACC}" stroke-width="1.6"/>')
d.t(CX, 322, "IP", 18, ACC, MONO, "middle", 600)

d.t(CX, 150, "애플리케이션 계층", 13, INK, KR, "middle", 600)
d.t(CX, 170, "HTTP · SMTP · IMAP · DNS · DASH", 11, MUTED, MONO)
d.t(CX, 214, "트랜스포트 계층", 13, INK, KR, "middle", 600)
d.t(CX, 234, "TCP · UDP", 11, MUTED, MONO)
d.t(CX, 274, "공통 네트워크 계층은 IP", 13, MUTED, KR)

d.t(CX, 384, "링크 계층", 13, INK, KR, "middle", 600)
d.t(CX, 404, "Ethernet · WiFi · Cellular · PPP", 11, MUTED, MONO)
d.t(CX, 448, "물리 계층", 13, INK, KR, "middle", 600)
d.t(CX, 470, "동축 · 꼬임쌍선 · 광 · 무선", 13, MUTED, KR)

# 왼쪽 주석
d.t(LX - 14, 158, "프로토콜", 12, MUTED, KR, "end")
d.t(LX - 14, 176, "여럿", 12, MUTED, KR, "end")
d.t(LX - 14, 414, "프로토콜", 12, MUTED, KR, "end")
d.t(LX - 14, 432, "여럿", 12, MUTED, KR, "end")

# 오른쪽 미들박스 개입 계층 카드 (수평 화살표만 사용)
MB_X, MB_W, MB_H = 684, 260, 48
MB_ROWS = [
    (160, 610, "웹 캐시 · DPI", "L7 HTTP · 본문 검사"),
    (224, 540, "방화벽 · TCP 분리기", "L4 포트 · 연결 상태 개입"),
    (316, 474, "NAT 변환", "L3·L4 주소 · 포트 재작성"),
]
d.t(MB_X, 122, "미들박스가 읽고 고치는 계층", 13, WARN, KR, "start", 600)
for cy, tip_x, name, role in MB_ROWS:
    d.tone(MB_X, cy - MB_H // 2, MB_W, MB_H, WARN, 6, "14", 1.2)
    d.t(MB_X + MB_W / 2, cy - 4, name, 13, WARN, KR, "middle", 600)
    d.t(MB_X + MB_W / 2, cy + 15, role, 12, MUTED, KR)
    d.arrow([(MB_X, cy), (tip_x, cy)], WARN, "warn", 1.5)

d.t(MB_X, 368, "단순한 IP 허리가 점점 굵어짐", 13, ACC, KR, "start", 600)

d.t(44, 536, "IP 만 맞추면 다른 링크도 인터넷의 일부 · 걸침 계층(Clark)", 13, MUTED, KR, "start")

d.legend(556, [("모두가 구현해야 하는 하나 · IP 허리", ACC), ("미들박스 개입 계층", WARN)])

out = pathlib.Path(__file__).resolve().parent.parent / "04-04.hourglass.svg"
d.save(out)
print("→", out)
