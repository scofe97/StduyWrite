# 사실 출처: RFC 8996, OpenSSL·JDK 실측(2026-12-08)
# 타입 스펙: type-flowchart
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import D, INK, MUTED, OK, WARN, BAD, KR, MONO

W, H = 960, 380
d = D(W, H, "MINIMUM VERSION", "최소 1.2 에서 연결이 갈리는 자리",
      "클라이언트가 옛 버전을 스스로 막으면 요청이 나가지 않고, 보내면 서버가 protocol_version 경고로 거절한다.",
      "서버는 TLSv1.2 TLSv1.3 허용")
def node(x, y, w, a, b, col=None):
    if col: d.tone(x, y, w, 64, col)
    else: d.box(x, y, w, 64)
    d.t(x + w / 2, y + 27, a, 14, INK, KR, "middle", 600)
    d.t(x + w / 2, y + 49, b, 12, col or MUTED, KR)

node(20, 116, 200, "1.2 이상 제안", "현행 클라이언트")
node(720, 116, 220, "연결 성공", "TLS 1.2 또는 1.3", OK)
d.arrow([(224, 148), (716, 148)], OK, "ok")
node(20, 224, 200, "1.0·1.1 만 제안", "옛 런타임·고정 설정")
node(320, 224, 220, "클라이언트 검사", "비활성 목록·보안 수준")
node(720, 224, 220, "서버가 거절", "alert 70", BAD)
d.arrow([(224, 256), (316, 256)], MUTED, "ar")
d.arrow([(544, 256), (716, 256)], BAD, "bad")
d.t(630, 246, "보냄", 12, BAD, KR)
d.arrow([(430, 292), (430, 316), (716, 316)], WARN, "warn")
d.t(574, 308, "막음 · 요청 미전송", 12, WARN, KR)
d.t(830, 320, "클라이언트 오류", 13, WARN, KR)
d.legend(340, [("성공", OK), ("서버 거절", BAD), ("클라이언트 차단", WARN)])
d.save("01-03.chapter-overview.svg")
