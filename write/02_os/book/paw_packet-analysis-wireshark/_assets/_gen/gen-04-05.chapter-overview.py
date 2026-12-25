# 04-05 개요 — 평문 핸드셰이크에서 ChangeCipherSpec 경계·레코드 보호로 넘어가고, 실패 시 Alert 2바이트로 분기하는 흐름.
# 타입 스펙: type-flowchart — 협상 성공 여부 결정(마름모)과 보호 전환 전후의 Alert 갈림길을 위에서 아래로 배치한다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, INK, OK, BAD, WARN, INFO, PAPER2, RULE, KR, MONO

W, H = 880, 660
d = D(W, H, "PACKET ANALYSIS WITH WIRESHARK · 04-05",
      "암호화 시작과 Alert 흐름",
      "TLS 1.2 연결은 평문 ClientHello로 시작해 협상에 성공하면 방향별 ChangeCipherSpec 경계를 거쳐 "
      "암호화된 레코드(23·21)로 전환된다. 협상이 CCS 전에 실패하면 평문 2바이트 Alert(21)로 종료되며, "
      "보호 전환 뒤 Alert와 TLS 1.3 서버 측 ServerHello 이후 Alert는 암호화되어 복호화 키가 필요하다. "
      "TLS 1.3 클라이언트가 서버 Finished 전에 보내는 인증서 Alert는 구현에 따라 평문일 수 있다.",
      "평문 협상에서 ChangeCipherSpec 경계·레코드 보호로 넘어가고, 실패하면 Alert(21)로 갈립니다")

CX = 236

# 시작 (Oval)
d.box(CX - 128, 104, 256, 40, PAPER2, RULE, 1.0, 20)
d.t(CX, 129, "시작: ClientHello (22 · 1)", 13, INK, KR, "middle", 600)
d.arrow([(CX, 144), (CX, 180)], MUTED, "ar", 1.4)

# 결정: 협상 성공? (Diamond)
pts = f"{CX},180 {CX + 116},224 {CX},268 {CX - 116},224"
d.o.append(f'<polygon points="{pts}" fill="{INFO}14" stroke="{INFO}" stroke-width="1.2"/>')
d.t(CX, 229, "협상 성공?", 14, INFO, KR, "middle", 600)

# 오른쪽 갈래: 아니오 · CCS 전 평문 Alert
d.arrow([(CX + 116, 224), (484, 224)], BAD, "bad", 1.4)
d.t(418, 212, "아니오 · CCS 전", 12, BAD, KR, "middle", 600)

d.tone(484, 180, 364, 88, BAD, 6)
d.t(666, 208, "평문 Alert (21) · 본문 2 B", 14, BAD, KR, "middle", 600)
d.t(666, 232, "desc 40 · 70 · 48 → 방향·제안 대조 (§2)", 12, MUTED, KR)
d.t(666, 254, "TLS 1.3 서버 Finished 전 Alert 포함 가능", 12, MUTED, KR)
d.arrow([(666, 268), (666, 300)], BAD, "bad", 1.4)

d.box(526, 300, 280, 40, PAPER2, BAD, 1.1, 20)
d.t(666, 325, "연결 종료 · 복호화 불필요", 13, BAD, KR, "middle", 600)

# 아래 갈래: 예 → 평문 핸드셰이크 → CCS 경계 → 레코드 보호
d.arrow([(CX, 268), (CX, 304)], OK, "ok", 1.4)
d.t(CX - 16, 290, "예", 12, OK, KR, "end", 600)

d.tone(84, 304, 304, 64, INFO, 6)
d.t(CX, 330, "1. 평문 핸드셰이크 (22)", 14, INFO, KR, "middle", 600)
d.t(CX, 354, "ServerHello · Cert · KeyEx (§1)", 12, MUTED, KR)
d.arrow([(CX, 368), (CX, 404)], MUTED, "ar", 1.4)

# Focal 1곳: CCS 경계
d.o.append(f'<rect x="84" y="404" width="304" height="64" rx="6" fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
d.t(CX, 430, "2. CCS 경계 (20) → Finished", 14, ACC, KR, "middle", 600)
d.t(CX, 454, "방향별 전환 · 다음 레코드 보호 (§1)", 12, MUTED, KR)
d.arrow([(CX, 468), (CX, 504)], OK, "ok", 1.4)

d.tone(84, 504, 304, 64, OK, 6)
d.t(CX, 530, "3. 레코드 보호 (23 · 21)", 14, OK, KR, "middle", 600)
d.t(CX, 554, "헤더 5B + nonce_explicit 8B + 태그 16B", 12, MUTED, KR)

# 보호 전환 후 Alert 분기
d.arrow([(388, 536), (484, 536)], WARN, "warn", 1.4)
d.t(436, 522, "보호 후 오류", 12, WARN, KR, "middle", 600)

d.tone(484, 492, 364, 96, WARN, 6)
d.t(666, 520, "암호화 Alert · 키 로그 필요", 14, WARN, KR, "middle", 600)
d.t(666, 544, "TLS 1.2 GCM: 레코드 21 · 26 B", 12, MUTED, KR)
d.t(666, 568, "TLS 1.3: 바깥 23 · 예: 19 B (식별 불가)", 12, MUTED, KR)

d.legend(H - 48, [("평문 협상", INFO), ("방향별 경계", ACC), ("보호 레코드", OK), ("평문 실패", BAD), ("암호화 Alert", WARN)])
d.save("04-05.chapter-overview.svg")
