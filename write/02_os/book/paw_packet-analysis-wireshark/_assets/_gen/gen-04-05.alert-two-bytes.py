# 04-05 §2 「캡처의 2바이트 Alert와 응답 차이」 — 성공 연결과 협상 실패 두 연결 비교.
# 실제 값(랩 pcap, tshark -x 직접 확인):
#   a1-handshake.pcap 프레임 5 → 7   ClientHello 레코드 198 B → 서버 핸드셰이크 2, 11, 12, 14 (ECDHE)
#   c8-alerts.pcap    프레임 5 → 7   ClientHello 146 B → Alert `15 03 03 00 02 | 02 28` (level 2, desc 40)
#   c8-alerts.pcap    프레임 15 → 17 ClientHello 114 B → Alert `15 03 02 00 02 | 02 46` (level 2, desc 70)
# 타입 스펙: type-sequence — 주체 둘 사이의 시간순 메시지. 세 연결을 구분선으로 쌓고,
#           ContentType(레코드 21)과 HandshakeType(핸드셰이크 1·2·11·12·14)을 구분해 적는다.
import sys; sys.path.insert(0, ".")
from dd import Seq, ACC, MUTED, INK, OK, BAD, PAPER2, RULE, KR, MONO

def _kr(t): return KR if any("가" <= c <= "힣" for c in str(t)) else MONO

class SeqCustom(Seq):
    def lanes_at(s, specs, y0=104, lane_w=180):
        s.LX = {}
        for nm, sub, cx in specs:
            s.LX[nm] = cx
            s.box(cx - lane_w / 2, y0, lane_w, 44, PAPER2, RULE, 1.0)
            s.t(cx, y0 + 20, nm, 13, INK, KR, "middle", 600)
            s.t(cx, y0 + 37, sub, 11, MUTED, MONO)
        s.lane_top = y0 + 44
        return s.LX

    def msg(s, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, sub2=None):
        x1, x2 = s.LX[a], s.LX[b]; dd = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 10 * dd} {y} L {x2 - 12 * dd} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) / 2
        s.t(mx, y - 9, label, 13, c, _kr(label), "middle", 600)
        if sub: s.t(mx, y + 17, sub, 12, MUTED, _kr(sub))
        if sub2: s.t(mx, y + 36, sub2, 12, MUTED, _kr(sub2))

W, H = 920, 804
d = SeqCustom(W, H, "PACKET ANALYSIS WITH WIRESHARK · 04-05 §2",
              "실패한 연결에는 ServerHello 가 오지 않는다",
              "같은 ClientHello(핸드셰이크 1) 뒤에 성공한 ECDHE 연결은 서버 핸드셰이크 2·11·12·14가 이어지고, "
              "협상이 실패한 두 연결은 Alert 레코드 21 하나로 끝난다. 실패 A는 15 03 03 00 02 02 28(desc 40), "
              "실패 B는 15 03 02 00 02 02 46(desc 70)으로 본문 2바이트(헤더 포함 7바이트)가 평문으로 읽힌다.",
              "ClientHello(핸드셰이크 1) 뒤 서버의 첫 응답을 세 연결에서 비교합니다")

d.lanes_at([("클라이언트", "CLIENT", 344), ("서버", "SERVER", 796)], y0=104, lane_w=180)
d.rails(692)

# ── 성공 (a1-handshake.pcap · ECDHE) ───────────────────────────
d.t(24, 198, "성공 · ECDHE", 13, OK, KR, "start", 600)
d.t(24, 218, "a1-handshake.pcap", 12, MUTED, MONO, "start")
d.t(24, 236, "프레임 5 → 7", 12, MUTED, KR, "start")
d.msg("클라이언트", "서버", "ClientHello", 216, MUTED, "ar", sub="핸드셰이크 1 · 198 B")
d.msg("서버", "클라이언트", "핸드셰이크 2 · 11 · 12 · 14", 280, OK, "ok", sub="ServerHello · Cert · ServerKeyEx · Done")
d.line(24, 324, W - 48, 324, RULE, 0.8, "4 6")

# ── 실패 A (c8-alerts.pcap · cipher 불일치) ────────────────────
d.t(24, 358, "실패 A · cipher 불일치", 13, BAD, KR, "start", 600)
d.t(24, 378, "c8-alerts.pcap", 12, MUTED, MONO, "start")
d.t(24, 396, "프레임 5 → 7", 12, MUTED, KR, "start")
d.msg("클라이언트", "서버", "ClientHello", 376, MUTED, "ar", sub="핸드셰이크 1 · 146 B")
d.msg("서버", "클라이언트", "Alert 레코드 21 · 본문 2 B (총 7 B)", 444, BAD, "bad",
      sub="15 03 03 00 02 | 02 28  (0x15=21 · 0x28=40)",
      sub2="fatal(2) · handshake_failure(40)")
d.line(24, 512, W - 48, 512, RULE, 0.8, "4 6")

# ── 실패 B (c8-alerts.pcap · 버전 불일치) ──────────────────────
d.t(24, 546, "실패 B · 버전 불일치", 13, BAD, KR, "start", 600)
d.t(24, 566, "c8-alerts.pcap", 12, MUTED, MONO, "start")
d.t(24, 584, "프레임 15 → 17", 12, MUTED, KR, "start")
d.msg("클라이언트", "서버", "ClientHello", 564, MUTED, "ar", sub="핸드셰이크 1 · 114 B")
d.msg("서버", "클라이언트", "Alert 레코드 21 · 본문 2 B (총 7 B)", 632, BAD, "bad",
      sub="15 03 02 00 02 | 02 46  (0x0302=1.1 · 0x46=70)",
      sub2="fatal(2) · protocol_version(70)")

d.t(24, 728, "실패 연결: ServerHello(2) 없이 Alert 본문 2 B", 13, ACC, KR, "start", 600)

d.legend(H - 48, [("정상 협상", OK), ("협상 실패 Alert", BAD), ("핵심 차이", ACC)])
d.save("04-05.alert-two-bytes.svg")
