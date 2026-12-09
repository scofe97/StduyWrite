# 사실 출처: RFC 9846 4.3.1·부록 E, RFC 9001 4.2, 실측(2026-12-08)
# 타입 스펙: type-flowchart
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, INK, MUTED, ACC, OK, WARN, BAD, KR, MONO

W, H = 960, 440
d = D(W, H, "VERSION NEGOTIATION", "1.2 만 받는 서버에 접속할 때",
      "1.3 과 1.2 를 아는 클라이언트와 1.2 클라이언트는 1.2 로 연결되고, 1.3 만 허용하는 상대는 실패한다.",
      "ssl_protocols TLSv1.2 인 서버 기준")
for x, t in ((130, "클라이언트의 제안"), (480, "서버"), (820, "결과")):
    d.t(x, 108, t, 12, MUTED, KR)
rows = [(128, "TLS 1.3 · 1.2", "현행 브라우저·라이브러리", WARN, "warn", "TLS 1.2 로 연결", "오류 없이 하향"),
        (212, "TLS 1.2", "1.3 미지원 클라이언트", OK, "ok", "TLS 1.2 로 연결", "변화 없음"),
        (296, "TLS 1.3 만", "QUIC · 최소 1.3 설정", BAD, "bad", "연결 실패", "protocol_version")]
d.box(400, 128, 160, 232)
d.t(480, 238, "서버", 14, INK, KR, "middle", 600)
d.t(480, 262, "TLSv1.2", 13, ACC, MONO)
for y, a, asub, col, mk, r, rsub in rows:
    d.box(20, y, 220, 64)
    d.t(130, y + 27, a, 14, INK, MONO, "middle", 600)
    d.t(130, y + 49, asub, 12, MUTED, KR)
    d.arrow([(244, y + 32), (396, y + 32)], MUTED, "ar")
    d.arrow([(564, y + 32), (696, y + 32)], col, mk)
    d.tone(700, y, 240, 64, col)
    d.t(820, y + 27, r, 14, INK, KR, "middle", 600)
    d.t(820, y + 49, rsub, 12, col, KR)
d.legend(388, [("조용한 하향", WARN), ("영향 없음", OK), ("연결 실패", BAD)])
d.save("01-02.chapter-overview.svg")
