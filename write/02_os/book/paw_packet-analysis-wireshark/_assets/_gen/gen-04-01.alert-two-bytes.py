# 04-01 §6 「캡처에서는 두 바이트로 찍힙니다」 — 성공한 연결과 협상이 서지 못한 두 연결을 같은 틀에 놓는다.
# 본문 요구: "실패는 대개 ChangeCipherSpec 보다 앞에서 나므로 이 두 바이트는 평문으로 읽힙니다.
#            종류 2 가 아예 오지 않았다는 사실 자체가 협상이 서지 못했다는 단서입니다."
# 실제 값(랩 pcap, tshark 로 확인):
#   a1-handshake.pcap 프레임 5 → 7   ClientHello 레코드 198 B → 서버 메시지 종류 2, 11, 12, 14
#   c8-alerts.pcap    프레임 5 → 7   ClientHello 146 B → Alert `15 03 03 00 02 | 02 28`  (level 2, desc 40)
#   c8-alerts.pcap    프레임 15 → 17 ClientHello 114 B → Alert `15 03 03 00 02 | 02 46`  (level 2, desc 70)
# 타입 스펙: type-sequence — 주체 둘 사이의 시간순 메시지. 세 연결을 구분선으로 쌓고,
#           headline(acc)은 응답 자리에 서버 메시지 대신 Alert 하나가 오는 두 줄이다.
import sys; sys.path.insert(0, ".")
from dd import Seq, ACC, MUTED, SOFT, INK, OK, BAD, WARN, INFO, PAPER, PAPER2, RULE, KR, MONO

def _kr(t): return KR if any("가" <= c <= "힣" for c in str(t)) else MONO

class SeqKR(Seq):
    def msg(s, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, sub2=None):
        x1, x2 = s.LX[a], s.LX[b]; dd = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 10 * dd} {y} L {x2 - 12 * dd} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) / 2
        s.t(mx, y - 9, label, 13, c, _kr(label), "middle", 600)
        if sub: s.t(mx, y + 16, sub, 12, MUTED, _kr(sub))
        if sub2: s.t(mx, y + 34, sub2, 12, MUTED, _kr(sub2))

W, H = 960, 764
d = SeqKR(W, H, "PACKET ANALYSIS WITH WIRESHARK · 04-01 §6",
          "실패한 연결에는 ServerHello 가 오지 않는다",
          "같은 ClientHello 뒤에 성공한 연결은 서버 메시지 넷이 이어지고, 협상이 서지 못한 두 연결은 "
          "종류 21 레코드 하나로 끝난다. 그 레코드는 2바이트이며 수준 2 와 번호 40 또는 70 이다. "
          "실패는 암호화가 시작되기 전에 나므로 두 바이트가 평문으로 읽힌다.",
          "ClientHello 에 이어지는 서버의 첫 응답을 세 연결에서 비교합니다")

d.lanes([("클라이언트", "CLIENT"), ("서버", "SERVER")], y0=104, lane_w=280)
d.rails(668)
for top in (200, 360, 556):
    d.o.append(f'<rect x="{d.LX["클라이언트"] - 8}" y="{top}" width="16" height="40" fill="{PAPER}"/>')

# ── 성공 ───────────────────────────────────────────────────
d.t(24, 190, "성공", 13, OK, KR, "start", 600)
d.t(24, 208, "프레임 5 → 7", 12, MUTED, MONO, "start")
d.msg("클라이언트", "서버", "ClientHello", 226, MUTED, "ar", sub="종류 1 · 198 B")
d.msg("서버", "클라이언트", "종류 2 · 11 · 12 · 14", 286, OK, "ok", sub="ServerHello 부터 이어지는 서버 메시지")
d.line(24, 322, W - 48, 322, RULE, 0.8, "4 6")

# ── 실패 A ─────────────────────────────────────────────────
d.t(24, 350, "실패 A · cipher 불일치", 13, BAD, KR, "start", 600)
d.t(24, 368, "프레임 5 → 7", 12, MUTED, MONO, "start")
d.msg("클라이언트", "서버", "ClientHello", 386, MUTED, "ar", sub="종류 1 · 146 B")
d.msg("서버", "클라이언트", "Alert · 종류 21 · 길이 2", 450, BAD, "bad",
      sub="15 03 03 00 02 | 02 28", sub2="수준 2 fatal · 번호 40 handshake_failure")
d.line(24, 508, W - 48, 508, RULE, 0.8, "4 6")

# ── 실패 B ─────────────────────────────────────────────────
d.t(24, 540, "실패 B · 버전 불일치", 13, BAD, KR, "start", 600)
d.t(24, 558, "프레임 15 → 17", 12, MUTED, MONO, "start")
d.msg("클라이언트", "서버", "ClientHello", 576, MUTED, "ar", sub="종류 1 · 114 B")
d.msg("서버", "클라이언트", "Alert · 종류 21 · 길이 2", 640, BAD, "bad",
      sub="15 03 03 00 02 | 02 46", sub2="수준 2 fatal · 번호 70 protocol_version")

d.t(24, 700, "실패한 두 연결에서 종류 2 는 한 번도 오지 않음 — 응답 자리에 두 바이트 레코드가 옴", 12, ACC, KR, "start")

d.legend(H - 40, [("정상 협상", OK), ("협상 실패 Alert", BAD), ("클라이언트 제안", MUTED)])
d.save("04-01.alert-two-bytes.svg")
