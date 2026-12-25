# 04-05 §1 — 어디까지 평문이고 어디부터 암호화인가.
# 본문 요구: "암호화가 시작되는 지점은 ChangeCipherSpec 뒤의 Finished 부터" 와
#            "TLS 가 가리는 층과 못 가리는 층"을 한 장에서 읽힌다. SNI는 앞서 보낸 ClientHello에서 확인한다.
# 경계는 방향마다 따로 선다 — ChangeCipherSpec 자체는 평문(INFO)이고, 경계선(ACC) 아래의
# 다음 레코드(Finished)부터 그 방향의 메시지가 암호화(OK)된다.
# 타입 스펙: type-sequence — 주체 둘 사이의 시간순 메시지. 메시지 색이 평문인지 암호문인지를 나르고,
#           focal(ACC)은 방향별 전환 경계 표지다. 아래 띠는 그 경계와 무관하게 남는 정보이다.
import sys; sys.path.insert(0, ".")
from dd import Seq, ACC, MUTED, INK, OK, INFO, PAPER2, RULE, KR, MONO

def _kr(t): return KR if any("가" <= c <= "힣" for c in str(t)) else MONO

class SeqKR(Seq):
    def msg(s, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None):
        x1, x2 = s.LX[a], s.LX[b]; dd = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 10 * dd} {y} L {x2 - 12 * dd} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) / 2
        s.t(mx, y - 9, label, 13, c, _kr(label), "middle", 600)
        if sub: s.t(mx, y + 17, sub, 12, MUTED, _kr(sub))

W, H = 920, 944
d = SeqKR(W, H, "PACKET ANALYSIS WITH WIRESHARK · 04-05 §1",
          "TLS 1.2: 방향마다 Finished 부터 암호화",
          "정적 RSA(ServerKeyExchange 12 없음), 서버 인증만 사용하는 최초 전체 핸드셰이크의 예다. "
          "ChangeCipherSpec(레코드 20) 자체는 평문이며, 보낸 쪽이 자기 ChangeCipherSpec을 보낸 뒤부터 "
          "그 방향의 Finished와 Application Data가 암호화된다. 암호화 구간에서도 IP·TCP 헤더와 "
          "앞선 ClientHello의 SNI는 캡처에 남는다.",
          "정적 RSA(12 없음) · 서버 인증만 쓰는 TLS 1.2 최초 핸드셰이크입니다")

d.lanes([("클라이언트", "CLIENT"), ("서버", "SERVER")], y0=104, lane_w=280)
d.rails(728)
LC, LS = d.LX["클라이언트"], d.LX["서버"]

# ── 평문 구간 ─────────────────────────────────────────────────
d.msg("클라이언트", "서버", "1. ClientHello (22 · 1)", 192, INFO, "info", sub="버전 · cipher suite 목록 · SNI")
d.msg("서버", "클라이언트", "2. ServerHello (22 · 2)", 246, INFO, "info", sub="고른 버전 · cipher suite 하나")
d.msg("서버", "클라이언트", "3. Certificate (22 · 11)", 300, INFO, "info", sub="서버 인증서 체인")
d.msg("서버", "클라이언트", "4. ServerHelloDone (22 · 14)", 352, INFO, "info")
d.msg("클라이언트", "서버", "5. ClientKeyExchange (22 · 16)", 396, INFO, "info")

# ── 클라이언트 쪽 경계 (CCS 자체는 평문 INFO, 경계선만 ACC) ─────────
d.msg("클라이언트", "서버", "6. ChangeCipherSpec (20)", 444, INFO, "info", sub="평문 전송 · 다음 레코드부터 보호")
d.line(LC - 24, 484, LC + 24, 484, ACC, 1.8)
d.t(LC - 32, 488, "클라이언트 경계", 12, ACC, KR, "end", 600)
d.msg("클라이언트", "서버", "7. Finished (22)", 524, OK, "ok", sub="Encrypted Handshake Message")

# ── 서버 쪽 경계 (CCS 자체는 평문 INFO, 경계선만 ACC) ──────────────
d.msg("서버", "클라이언트", "8. ChangeCipherSpec (20)", 578, INFO, "info", sub="평문 전송 · 서버 송신 전환")
d.line(LS - 24, 618, LS + 24, 618, ACC, 1.8)
d.t(LS + 32, 622, "서버 경계", 12, ACC, KR, "start", 600)
d.msg("서버", "클라이언트", "9. Finished (22)", 658, OK, "ok", sub="Encrypted Handshake Message")

d.msg("클라이언트", "서버", "10. Application Data (23)", 712, OK, "ok", sub="복호화 키 없으면 내용 비공개")

# ── 경계와 무관하게 남는 정보 ───────────────────────────────────
BY = 760
d.line(24, BY - 16, W - 48, BY - 16, RULE, 0.8, "4 6")
d.t(24, BY + 8, "암호화 구간에서도 남는 정보", 13, MUTED, KR, "start", 600)
BW_, GAP = 272, 24
for i, (title, sub) in enumerate((("출발지·목적지 IP", "IP 헤더 · 계층이 다름"),
                                  ("출발지·목적지 포트", "TCP 헤더 · 계층이 다름"),
                                  ("도메인 이름", "앞선 ClientHello 의 SNI"))):
    x = 24 + i * (BW_ + GAP)
    d.box(x, BY + 24, BW_, 66, PAPER2, RULE, 1.0, 8)
    d.t(x + BW_ / 2, BY + 50, title, 13, INK, KR, "middle", 600)
    d.t(x + BW_ / 2, BY + 72, sub, 12, MUTED, KR)

d.legend(H - 48, [("평문 — 화면에서 읽힘", INFO), ("암호화 — 안이 안 보임", OK), ("방향별 전환 경계", ACC)])
d.save("04-05.encryption-boundary.svg")
