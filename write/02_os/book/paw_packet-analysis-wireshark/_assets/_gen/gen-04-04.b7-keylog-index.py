# 04-04 B7 — 키 로그 한 줄의 첫 값이 ClientHello 난수와 짝을 이뤄 그 연결만 연다. b7-keylog.pcap 실측 난수만 쓴다.
# 타입 스펙: type-flowchart — 키 로그 난수와 캡처 ClientHello.random 의 일치 여부로 갈리는 판단. focal 은 기록 밖 연결(A1)이 비는 끝.
import sys; sys.path.insert(0, "."); sys.path.insert(0, "_gen")
from _tls_lab import W, EYEBROW, Flow, text_w, ACC, OK, MUTED, INK, INFO, PAPER, PAPER2, RULE, KR, MONO

H = 604
d = Flow(
    W, H, EYEBROW + "B7", "B7 · 키 로그 한 줄이 여는 연결",
    "SSLKEYLOGFILE 이 남긴 한 줄은 CLIENT_RANDOM 라벨, ClientHello 난수(b273d8952dae…), master secret 으로 이뤄진다. 캡처의 ClientHello.random 과 같은 줄이 있을 때만 그 ECDHE 연결이 열린다.",
    "시작: tls.keylog_file 지정 · ClientHello 난수가 색인이라 기록 밖 연결은 못 엽니다",
)

CX, RX = 276, 680

# 1a 키 로그 한 줄 (왼쪽 상단, 좌우 여백 균형)
d.box(24, 100, 468, 104, PAPER2, RULE, 1.0, 6)
d.t(44, 122, "1a b7-keys.log 한 줄 (값 축약)", 12, MUTED, KR, "start", 600)
cells = [
    ("CLIENT_RANDOM", "라벨", MUTED),
    ("b273d8952dae…", "난수 색인", INFO),
    ("554c47fdf24a…", "master secret", MUTED),
]
x = 44
for v, lab, c in cells:
    w = max(text_w(v, 12), text_w(lab, 12)) + 24
    d.o.append(f'<rect x="{x:.1f}" y="134" width="{w:.1f}" height="28" rx="4" fill="{PAPER}" stroke="{c}" stroke-width="1"/>')
    d.t(x + w / 2, 153, v, 12, c if c != MUTED else INK, MONO, "middle", 600)
    d.t(x + w / 2, 186, lab, 12, MUTED, KR if any("가" <= ch <= "힣" for ch in lab) else MONO)
    x += w + 12

# 1b 캡처 입력 상자 (오른쪽 상단) — 무엇과 비교하는지 명시
d.tone(524, 100, 332, 104, INFO, 6)
d.t(544, 122, "1b 캡처 ClientHello.random", 12, INFO, KR, "start", 600)
d.t(544, 152, "b7 캡처: b273d8952dae…", 12, INK, KR, "start", 600)
d.t(544, 178, "a1 캡처: 다른 32B 난수", 12, MUTED, KR, "start")

# 두 입력 → 마름모로 화살표 (길이 균형 ≥ 52px)
d.arrow([(CX, 204), (CX, 256)], MUTED, "ar", 1.4)
d.arrow([(690, 204), (690, 232), (CX + 4, 232)], INFO, "info", 1.4)

d.diamond(CX, 256, 132, 42, "2 난수가 같은 줄?")

# 오른쪽 — b7 캡처
d.arrow([(CX + 132, 298), (RX - 156, 298)], MUTED, "ar", 1.4)
d.t(CX + 144, 286, "일치 · b7 캡처", 12, MUTED, KR, "start", 600)
d.step(RX, 262, 312, 72, "3a 세션 키 파생", "ECDHE 연결 복호화")
d.arrow([(RX, 334), (RX, 464)], MUTED, "ar", 1.4)
d.oval(RX, 464, 312, 44, "평문 HTTP 스트림", OK)

# 아래 — A1 옛 캡처 (길이 124px — 130/52 = 2.5 < 4.0 -> zero short!)
d.arrow([(CX, 340), (CX, 464)], MUTED, "ar", 1.4)
d.t(CX + 14, 404, "불일치 · a1 캡처", 12, MUTED, KR, "start", 600)
d.oval(CX, 464, 312, 44, "3b Node 0: :0 (빈 스트림)", focal=True)

d.legend(H - 52, [("기록 밖 연결(열리지 않음)", ACC), ("기록된 연결 복호화", OK), ("난수 색인 대조", INFO)])
d.save("04-04.b7-keylog-index.svg")
