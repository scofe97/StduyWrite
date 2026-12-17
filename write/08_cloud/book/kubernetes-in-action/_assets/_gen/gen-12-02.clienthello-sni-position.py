# 12-02 §2 — 평문 구간은 생각보다 짧다
# 캡션이 "핸드셰이크 앞의 두 메시지뿐"을 요구한다. 메시지 순서 위에 평문 구간을 대괄호로
# 묶어야 그 짧음이 보인다. SNI 가 실린 자리 하나만 focal.
# 타입 스펙: type-gantt — 메시지 순서를 축으로 삼고 평문·암호화 구간을 대괄호로 잰다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, WARN, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO
import ddx

W, H = 920, 560
assert W % 4 == 0 and H % 4 == 0

d = D(
    W, H,
    "KUBERNETES IN ACTION · 12-02",
    "SNI 는 첫 메시지 안에 있다",
    "TLS 1.3 에서는 ServerHello 직후 키 교환이 끝나 그 뒤로는 서버 인증서마저 암호화되어 전송된다. "
    "프록시가 passthrough 에서 건질 수 있는 것은 맨 앞 두 메시지뿐이다.",
    "TLS 1.3 (RFC 9846) 핸드셰이크 순서와 암호화 경계",
)

MSG = [
    ("ClientHello", "SNI · 지원 암호군 · key_share", ACC, True),
    ("ServerHello", "고른 암호군 · key_share", None, False),
    ("EncryptedExtensions · Certificate", "확장 응답 · 서버 인증서", WARN, False),
    ("Finished", "핸드셰이크 검증", WARN, False),
    ("Application Data", "HTTP 요청 · Host 헤더 · 경로", WARN, False),
]

Y0, BH, GP = 112, 60, 12
BX, BW = 136, 488
for i, (t, s, c, focal) in enumerate(MSG):
    y = Y0 + i * (BH + GP)
    if focal:
        d.o.append(
            f'<rect x="{BX}" y="{y}" width="{BW}" height="{BH}" rx="6" '
            f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>'
        )
        tc = ACC
    else:
        d.box(BX, y, BW, BH, PAPER2, c or RULE, 1.1, 6)
        tc = c or INK
    d.t(BX + 24, y + 25, t, 13, tc, MONO, "start", 600)
    d.t(BX + 24, y + 46, s, 12, MUTED, KR, "start")

ddx.bracket(d, 36, Y0, Y0 + 2 * BH + GP, "평문", SOFT, size=13)
ddx.bracket(d, 36, Y0 + 2 * (BH + GP), Y0 + 5 * BH + 4 * GP, "암호화", WARN, size=13)

RX = BX + BW + 28  # 652
d.t(RX, Y0 + 24, "server_name 평문 자리", 13, ACC, KR, "start", 600)
d.t(RX, Y0 + 46, "프록시가 암호 없이 읽음", 12, MUTED, KR, "start")

d.t(RX, Y0 + 2 * (BH + GP) + 34, "ServerHello 직후 암호화", 13, WARN, KR, "start", 600)
d.t(RX, Y0 + 2 * (BH + GP) + 56, "인증서 · Host · 경로 비가시", 12, MUTED, KR, "start")

d.legend(H - 52, [("암호 없이 읽히는 자리 (focal)", ACC), ("암호 뒤 구간", WARN)])
d.save("12-02-clienthello-sni-position.svg")
print("ok")
