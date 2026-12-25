# 04-05 §1 — 레코드 계층이 애플리케이션 데이터를 어떤 순서로 처리하는가.
# 원문: "The Application Data message is carried by the record layer and fragmented, compressed,
# and encrypted." TLS 1.3 에서 압축 단계가 빠진 것을 색으로 구분한다.
# 실제 값(랩 a1-handshake.pcap 프레임 11, tshark -x 실측):
#   헤더 5 B: 17 03 03 00 19 (0x17=23 App Data, 0x0303=TLS 1.2, 0x0019=25 B)
#   본문 25 B: nonce_explicit 8 B (54 2f b6 df a2 c1 6a ea) + 암호문 1 B (43)
#             + 인증 태그 16 B (81 28 bf c5 6b 63 d2 83 b4 5d 21 ee da ee 19 23)
#   RFC 5288 §3: AES-GCM nonce 12 B = salt 4 B(암묵) + nonce_explicit 8 B(명시 전송).
# 타입 스펙: type-process — 단계마다 같은 의미 슬롯(번호 · 하는 일 · 크기)이 반복되고
#           화살표가 순서를 나른다. 주체 없는 단계 지도 관례로 카드 stride 로 놓는다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, BAD, INFO, PAPER2, RULE, KR, MONO

W, H = 920, 560
d = D(W, H, "PACKET ANALYSIS WITH WIRESHARK · 04-05 §1",
      "레코드 계층의 분할과 보호",
      "TLS 1.2 애플리케이션 데이터는 조각내기, 선택된 압축 처리(보통 null, TLS 1.3 제거), "
      "AES-GCM 암호화·무결성 보호, 5바이트 레코드 헤더 부착을 거친다. "
      "a1-handshake.pcap 프레임 11에서 평문 1바이트는 헤더 5바이트와 보호 본문 25바이트"
      "(nonce_explicit 8바이트 + 암호문 1바이트 + 인증 태그 16바이트)로 총 30바이트가 됐다.",
      "평문 1 B 가 선에 오르면 30 B 가 됩니다 — 헤더 5 B 와 AES-GCM 부속 24 B 가 붙습니다")

CW, CH, GAP, X0, Y = 196, 108, 28, 24, 100     # stride = 224, 끝 x = 892
cards = [
    ("START", "평문 데이터", "개행 1 B (echo)", None),
    ("1", "조각내기", "레코드 본문 1 B", None),
    ("2", "압축: 보통 null", "변화 없음 · 1 B", BAD),
    ("3", "AES-GCM 보호", "8 + 1 + 16 = 25 B", ACC),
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
    d.t(x + 16, Y + 26, n, 12, col if c else SOFT, MONO, "start", 600)
    d.t(x + 16, Y + 54, title, 14, col, KR, "start", 600)
    d.t(x + 16, Y + 82, sub, 12, MUTED, KR if i < 3 else MONO, "start")
    if i:
        d.arrow([(x - GAP + 2, Y + CH / 2), (x - 2, Y + CH / 2)], MUTED, "ar", 1.4)

d.t(X0 + 2 * (CW + GAP) + CW / 2, Y + CH + 24, "TLS 1.3(RFC 8446) 삭제", 12, BAD, KR)

# ── 선에 실린 레코드 (1 B = 28 px, 30 B = 840 px) ───────────────
SX, SY, SH, U = 40, 344, 48, 28
d.t(SX, 268, "선에 실린 레코드 · a1-handshake.pcap 프레임 11 (총 30 B)", 13, MUTED, KR, "start", 600)

# 4. 헤더 5 B 부착 단계 → 헤더 블록으로 직접 연결
d.tone(SX, 284, 140, 32, INFO, 6)
d.t(SX + 70, 305, "4. 헤더 5 B 부착", 12, INFO, KR, "middle", 600)
d.arrow([(SX + 70, 316), (SX + 70, SY - 2)], INFO, "info", 1.4)

# 03 카드 → 25 B 보호 본문 브래킷 전체로 연결
BX1, BX2 = SX + 5 * U + 4, SX + 30 * U - 4
BMID = (BX1 + BX2) / 2
C3X = X0 + 3 * (CW + GAP) + CW / 2
d.arrow([(C3X, Y + CH + 2), (C3X, 276), (BMID, 276), (BMID, 296)], ACC, "acc", 1.4)
d.t(BMID, 316, "보호 본문 25 B = 부속 24 B + 암호문 1 B", 12, ACC, KR, "middle", 600)
d.line(BX1, 328, BX2, 328, ACC, 1.2)
d.line(BX1, 328, BX1, 336, ACC, 1.2)
d.line(BX2, 328, BX2, 336, ACC, 1.2)

parts = [
    ("헤더", 5, "17 03 03 00 19", "5 B", INFO),
    ("nonce_explicit", 8, "54 2f b6 df a2 c1 6a ea", "8 B (12 B 중 명시)", ACC),
    ("암호문", 1, "43", "1 B", ACC),
    ("인증 태그", 16, "81 28 bf c5 6b 63 d2 83 b4 5d 21 ee da ee 19 23", "16 B", ACC),
]
x = SX
for name, n, hexs, sz, c in parts:
    w = n * U
    d.tone(x, SY, w, SH, c, 4)
    d.t(x + w / 2, SY + 29, hexs, 11, c, MONO, "middle", 600)
    d.t(x + w / 2, SY + SH + 24, name, 13, c, KR if name != "nonce_explicit" else MONO, "middle", 600)
    d.t(x + w / 2, SY + SH + 44, sz, 12, MUTED, KR if "명시" in sz else MONO)
    x += w

# 16진수 헤더 해독 줄
d.box(SX, 456, 840, 34, PAPER2, RULE, 0.9, 6)
d.t(SX + 16, 478, "헤더 해독: 0x17 = 23 (App Data) · 0x0303 = TLS 1.2 · 0x0019 = 25 B", 12, INFO, KR, "start", 600)

d.legend(H - 48, [("보호 본문 (25 B)", ACC), ("TLS 1.3 삭제 단계", BAD), ("레코드 헤더 (5 B)", INFO)])
d.save("04-05.record-layer.svg")
