# 04-01 §5 — 레코드 계층이 애플리케이션 데이터를 어떤 순서로 처리하는가.
# 원문: "The Application Data message is carried by the record layer and fragmented, compressed,
# and encrypted." TLS 1.3 에서 압축 단계가 빠진 것을 색으로 구분한다.
# 실제 값: 랩 a1-handshake.pcap 프레임 11 — 클라이언트가 보낸 평문 1 B(echo 의 개행)가
#          레코드 길이 25 B(헤더 `17 03 03 00 19`)로 선에 실렸다. 25 = nonce 8 + 평문 1 + 태그 16.
# 타입 스펙: type-process — 단계마다 같은 의미 슬롯(번호 · 하는 일 · 남는 것)이 반복되고
#           화살표가 순서를 나른다.
#           축약: 주체(lane)가 없는 단계 지도라 §1 lanes 와 §2 공식을 쓰지 않고 카드 stride 로 놓는다
#           (visual-diagram-selection §알려진 공백 "주체 없는 단계 지도" 관례).
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, OK, BAD, INFO, PAPER, PAPER2, RULE, KR, MONO

W, H = 960, 464
d = D(W, H, "PACKET ANALYSIS WITH WIRESHARK · 04-01 §5",
      "레코드 계층이 하는 일",
      "TLS 1.2 애플리케이션 데이터는 조각내기, 선택된 압축 처리, 암호화와 무결성 보호를 거친다. "
      "압축은 보통 null이며 TLS 1.3에서는 제거됐다. 랩 캡처에서 평문 1바이트는 헤더 5바이트, "
      "nonce 8바이트, 암호문 1바이트, 인증 태그 16바이트의 레코드가 됐다.",
      "평문 1 B 가 선에 오르면 30 B 가 됩니다 — 늘어난 몫은 헤더 5 B 와 암호화 부속 24 B 입니다")

CW, CH, GAP, X0, Y = 208, 108, 24, 24, 100     # stride = 232
cards = [
    ("00", "애플리케이션 데이터", "평문 1 B · 개행 하나", None),
    ("01", "조각내기", "레코드 하나 · 1 B", None),
    ("02", "압축: 보통 null", "그대로 · 1 B", BAD),
    ("03", "암호화·무결성 보호", "8 + 1 + 16 = 25 B", ACC),
]

for i, (n, title, sub, c) in enumerate(cards):
    x = X0 + i * (CW + GAP)
    if c == ACC:
        d.o.append(f'<rect x="{x}" y="{Y}" width="{CW}" height="{CH}" rx="8" '
                   f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
    elif c:
        d.tone(x, Y, CW, CH, c, 8)
    else:
        d.box(x, Y, CW, CH, PAPER2, RULE, 1.0, 8)
    col = c if c else INK
    d.t(x + 20, Y + 28, n, 11, col if c else SOFT, MONO, "start", 600)
    d.t(x + 20, Y + 56, title, 15, col, KR, "start", 600)
    d.t(x + 20, Y + 80, sub, 12, MUTED, KR if i < 3 else MONO, "start")
    if i:
        d.arrow([(x - GAP, Y + CH / 2), (x - 4, Y + CH / 2)], MUTED, "ar", 1.4)

d.t(X0 + 2 * (CW + GAP) + CW / 2, Y + CH + 28, "RFC 8446 이 없앤 단계", 11, BAD, KR)

# 마지막 카드에서 선에 실린 레코드로 — 바이트 폭은 1 B = 24 px
SX, SY, SH, U = 24, 284, 44, 24
d.t(SX, SY - 16, "선에 실린 레코드 · a1-handshake.pcap 프레임 11", 12, SOFT, KR, "start")
parts = [
    ("헤더", 5, "17 03 03 00 19", INFO),
    ("nonce", 8, "", ACC),
    ("암호문", 1, "", ACC),
    ("인증 태그", 16, "", ACC),
]
x = SX
mids = []
for name, n, hexs, c in parts:
    w = n * U
    d.tone(x, SY, w, SH, c, 4)
    if hexs:
        d.t(x + w / 2, SY + 27, hexs, 11, c, MONO, "middle", 600)
    d.t(x + w / 2, SY + SH + 22, name, 12, c, KR if name != "nonce" else MONO, "middle", 600)
    d.t(x + w / 2, SY + SH + 40, f"{n} B", 11, MUTED, MONO)
    mids.append(x + w / 2)
    x += w
d.arrow([(X0 + 3 * (CW + GAP) + CW / 2, Y + CH + 4), (X0 + 3 * (CW + GAP) + CW / 2, SY + SH / 2),
         (SX + 30 * U + 6, SY + SH / 2)], ACC, "acc", 1.4)

d.legend(H - 40, [("Wireshark 가 보는 결과", ACC), ("TLS 1.3 에서 사라진 단계", BAD), ("레코드 헤더", INFO)])
d.save("04-01.record-layer.svg")
