# 04-02 §1 「두 서명이 가르는 것」 — 같은 서버에 두 번 접속했을 때 두 서명이 같은 값인가 다른 값인가.
# 본문 요구: 표가 여섯 축(있는 곳·주체·보증 대상·시점·검증 키·복사 가능)을 세지만 "왜 하나는 복사되고 하나는
#            안 되는가"가 표로는 안 선다. 행(CA 서명·서버 서명) × 열(연결 1·연결 2)의 칸에 실제 값을 놓고,
#            행마다 두 칸이 같은 바이트인지 다른 바이트인지를 맞댄다.
# 타입 스펙: type-dp-security-matrix — 행×열 격자의 같은 문법을 비교 행렬로 쓴다. 칸마다 값 하나, 행 머리에는 누가·
#           어느 키로·언제, 오른쪽 끝 칸에 연결 1 의 값을 연결 2 에 붙였을 때의 결과. focal 은 연결마다 달라지는
#           서버 서명(연결 2) 한 칸이다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, OK, BAD, WARN, INFO, PAPER, PAPER2, RULE, KR, MONO

def _kr(t): return KR if any("가" <= c <= "힣" for c in str(t)) else MONO

W, H = 960, 440
d = D(W, H, "PACKET ANALYSIS WITH WIRESHARK · 04-02 §1",
      "같은 서버에 두 번 접속하면 — CA 서명은 같고 서버 서명은 다르다",
      "인증서 속 CA 서명은 발급 때 한 번 만들어져 두 연결에서 같은 바이트로 온다. ServerKeyExchange 의 서버 서명은 "
      "client_random·server_random·x25519 공개값에 대해 연결마다 새로 만들어지므로 두 연결의 값이 다르다. "
      "그래서 연결 1 의 서명을 연결 2 에 붙이면 CA 서명은 그대로 유효하고 서버 서명은 검증에서 실패한다.",
      "TLS 1.2 ECDHE 기준입니다. 정적 RSA 는 서버 서명 자리가 비고 Finished 가 그 역할을 대신합니다")

C1, C2, C3 = 240, 488, 736           # 열 left. 칸 폭 208, 셋째 칸 폭 176
CW, C3W = 208, 176
HEAD_Y = 112
R1, R1H = 128, 88                    # CA 서명 행
R2, R2H = 232, 148                   # 서버 서명 행

# ── 열 머리 ────────────────────────────────────────────────
d.t(C1 + CW / 2, HEAD_Y, "연결 1", 13, SOFT, KR, "middle", 600)
d.t(C2 + CW / 2, HEAD_Y, "연결 2", 13, SOFT, KR, "middle", 600)
d.t(C3 + C3W / 2, HEAD_Y, "연결 1 의 값을 붙이면", 13, SOFT, KR, "middle", 600)

# ── 행 머리 ────────────────────────────────────────────────
d.t(24, R1 + 28, "CA 서명", 14, INFO, KR, "start", 600)
d.t(24, R1 + 50, "CA · ca.key", 12, MUTED, MONO, "start")
d.t(24, R1 + 70, "발급 때 한 번", 12, MUTED, KR, "start")

d.t(24, R2 + 28, "서버 서명", 14, ACC, KR, "start", 600)
d.t(24, R2 + 50, "서버 · a.test.key", 12, MUTED, MONO, "start")
d.t(24, R2 + 70, "핸드셰이크마다", 12, MUTED, KR, "start")

def card(x, top, h, w, lines, c=None, focal=False):
    if focal:
        d.o.append(f'<rect x="{x}" y="{top}" width="{w}" height="{h}" rx="8" '
                   f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
    elif c:
        d.tone(x, top, w, h, c, 8)
    else:
        d.box(x, top, w, h, PAPER2, RULE, 1.0, 8)
    y = top + 24
    for txt, size, col, wt in lines:
        d.t(x + 12, y, txt, size, col, _kr(txt), "start", wt)
        y += 22 if size >= 13 else 20

# ── CA 서명 행: 두 칸이 같은 바이트 ─────────────────────────
ca = [("인증서 속 CA 서명", 13, INFO, 600),
      ("a67012b9…d345 · 256B", 12, INK, 400),
      ("a.test.crt · a1 실측", 12, MUTED, 400)]
card(C1, R1, R1H, CW, ca, INFO)
card(C2, R1, R1H, CW, ca, INFO)
d.chip(C1 + CW + 20, R1 + R1H / 2, "=", INFO, 13)

# ── 서버 서명 행: 두 칸이 다른 값 ───────────────────────────
card(C1, R2, R2H, CW, [
    ("ServerKeyExchange 서명", 13, ACC, 600),
    ("6932b3c3…11d4 · 256B", 12, INK, 400),
    ("client_random f22ae827…", 12, MUTED, 400),
    ("server_random e2be0f7e…", 12, MUTED, 400),
    ("x25519 공개값 403a5570…", 12, MUTED, 400),
    ("a1-handshake.pcap 실측", 11, MUTED, 400),
])
card(C2, R2, R2H, CW, [
    ("ServerKeyExchange 서명", 13, ACC, 600),
    ("c8e4f19a…7c09 · 256B", 12, INK, 400),
    ("client_random 9d41c07b…", 12, MUTED, 400),
    ("server_random 51e8aa03…", 12, MUTED, 400),
    ("x25519 공개값 7be2194c…", 12, MUTED, 400),
    ("예시 값 — 두 번째 캡처 없음", 11, WARN, 400),
], focal=True)
d.chip(C1 + CW + 20, R2 + R2H / 2, "≠", ACC, 13)

# ── 연결 1 의 값을 붙이면 ───────────────────────────────────
card(C3, R1, R1H, C3W, [("그대로 통과", 13, INFO, 600),
                        ("인증서째 따라옴", 12, MUTED, 400)], INFO)
card(C3, R2, R2H, C3W, [("검증 실패", 13, BAD, 600),
                        ("서명 대상 값이 달라", 12, MUTED, 400),
                        ("계산이 맞지 않음", 12, MUTED, 400)], BAD)

d.legend(H - 40, [("CA 서명 · 같은 값", INFO), ("서버 서명 · 다른 값", ACC), ("검증 실패", BAD), ("예시 값", WARN)])
d.save("04-02.two-signatures.svg")
