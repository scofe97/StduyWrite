# 04-05 §2 「평문과 암호화 Alert 진단 순서」 — Alert(레코드 21)를 만났을 때 확인 대상을 가르는 갈림길.
# 본문 요구: 평문 2 B(TLS 1.2 CCS 전 · TLS 1.3 서버 Finished 전 가능) vs 암호화(TLS 1.2 GCM 26 B · TLS 1.3 바깥 23)와
#            송신 방향, 대표 desc(40·70·48)로 첫 확인 대상을 분기한다.
# 타입 스펙: type-flowchart — 실제 값 갈림길 패턴. 결정 마름모(≤3 출구)와 직각 분기로 진단 경로를 보인다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, INK, OK, BAD, WARN, INFO, PAPER2, RULE, KR, MONO

W, H = 920, 640
d = D(W, H, "PACKET ANALYSIS WITH WIRESHARK · 04-05 §2",
      "Alert 진단 갈림길",
      "Alert 레코드(21)가 잡혔을 때 평문(2바이트)인지 TLS 1.2 암호화 Alert(예: 26바이트)인지 먼저 가른다. "
      "TLS 1.3 암호화 Alert는 바깥 레코드 23이라 키 없이 이 필터에 잡히지 않으며, 클라이언트가 서버 Finished 전에 보내는 인증서 Alert는 구현에 따라 평문으로 잡힐 수 있다.",
      "평문 여부(CCS 전후)와 송신 방향, 대표 desc 번호(40·70·48)로 첫 확인 대상을 가릅니다")

CX = 300

# 시작 (Oval)
d.box(CX - 160, 104, 320, 40, PAPER2, RULE, 1.0, 20)
d.t(CX, 129, "시작: tls.alert_message (레코드 21)", 13, INK, KR, "middle", 600)
d.arrow([(CX, 144), (CX, 180)], MUTED, "ar", 1.4)

# TLS 1.3 암호화 Alert 필터 제외 주석
d.o.append(f'<rect x="540" y="96" width="356" height="52" rx="6" fill="{PAPER2}" stroke="{RULE}" stroke-width="1" stroke-dasharray="4 3"/>')
d.t(718, 118, "제외: TLS 1.3 암호화 Alert (바깥 23)", 12, MUTED, KR, "middle", 600)
d.t(718, 138, "예: close_notify 19 B · 키 없이 식별 불가", 12, MUTED, KR)

# 결정 1 (Focal ACC): CCS 전 평문?
p1 = f"{CX},180 {CX + 124},224 {CX},268 {CX - 124},224"
d.o.append(f'<polygon points="{p1}" fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
d.t(CX, 220, "CCS 전 평문?", 13, ACC, KR, "middle", 600)
d.t(CX, 238, "2 B vs 26 B (1.2)", 12, MUTED, KR)

# 오른쪽 갈래: 아니오 → 암호화 Alert
d.arrow([(CX + 124, 224), (540, 224)], WARN, "warn", 1.4)
d.t(482, 212, "아니오", 12, WARN, KR, "middle", 600)

d.tone(540, 176, 356, 96, WARN, 6)
d.t(718, 204, "암호화 Alert (TLS 1.2: 21 · 26 B)", 13, WARN, KR, "middle", 600)
d.t(718, 228, "TLS 1.3 암호화 Alert: 바깥 23 · 필터 제외", 12, MUTED, KR)
d.t(718, 252, "확인: SSLKEYLOGFILE · 끝점 로그", 12, INK, KR)

# 아래 갈래: 예 → 결정 2 (desc 값과 송신 방향)
d.arrow([(CX, 268), (CX, 312)], INFO, "info", 1.4)
d.t(CX - 16, 294, "예 · 평문 2 B", 12, INFO, KR, "end", 600)

p2 = f"{CX},312 {CX + 124},356 {CX},400 {CX - 124},356"
d.o.append(f'<polygon points="{p2}" fill="{INFO}14" stroke="{INFO}" stroke-width="1.2"/>')
d.t(CX, 361, "desc 값 · 방향?", 13, INFO, KR, "middle", 600)

# 출구 1 (왼쪽): desc 40 · 70 → Box 1 상단 중앙 (x=160)
d.arrow([(CX - 124, 356), (160, 356), (160, 464)], BAD, "bad", 1.4)
d.t(146, 412, "40 · 70", 12, BAD, KR, "end", 600)

d.tone(24, 464, 272, 104, BAD, 6)
d.t(160, 492, "desc 40 · 70 (서버→클라)", 14, BAD, KR, "middle", 600)
d.t(160, 516, "handshake_failure · protocol_version", 11, MUTED, MONO)
d.t(160, 542, "ClientHello 제안 · 서버 설정 대조", 12, INK, KR)

# 출구 2 (가운데): desc 48 클라→서버 → 직각 꺾어 Box 2 상단 중앙 (x=458)
d.arrow([(CX, 400), (CX, 428), (458, 428), (458, 464)], INFO, "info", 1.4)
d.t(458, 416, "48 (클라→서버)", 12, INFO, KR, "middle", 600)

d.tone(320, 464, 276, 104, INFO, 6)
d.t(458, 488, "desc 48 (클라→서버)", 14, INFO, KR, "middle", 600)
d.t(458, 512, "unknown_ca · 서버 인증 실패", 12, MUTED, KR)
d.t(458, 534, "1.3 서버 Finished 전 평문 포함 가능", 12, MUTED, KR)
d.t(458, 556, "서버 체인 · 클라 신뢰 CA 확인", 12, INK, KR)

# 출구 3 (오른쪽): desc 48 서버→클라 (상호 인증) → Box 3 상단 중앙 (x=758)
d.arrow([(CX + 124, 356), (758, 356), (758, 464)], OK, "ok", 1.4)
d.t(592, 344, "48 (서버→클라 · mTLS)", 12, OK, KR, "middle", 600)

d.tone(620, 464, 276, 104, OK, 6)
d.t(758, 492, "desc 48 (서버→클라)", 14, OK, KR, "middle", 600)
d.t(758, 516, "unknown_ca · 상호 인증 실패", 12, MUTED, KR)
d.t(758, 542, "클라 체인 · 서버 CA 설정 확인", 12, INK, KR)

d.legend(H - 48, [("평문 여부 분기", ACC), ("협상·버전 실패", BAD), ("서버 인증서", INFO), ("상호 인증", OK), ("키 로그 필요", WARN)])
d.save("04-05.alert-triage-flowchart.svg")
