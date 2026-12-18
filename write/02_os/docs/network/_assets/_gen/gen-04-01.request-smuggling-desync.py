# 사실 출처: RFC 9112 §6.3·§7.1·§11.2 (CL.TE 요청 스머글링 경계 불일치)
# 타입 스펙: type-sequence
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import Seq, PAPER, PAPER2, INK, MUTED, RULE, ACC, OK, WARN, BAD, KR, MONO

# 본문 CL.TE 바이트 길이 검증: 0\r\n\r\n(5) + GET /admin HTTP/1.1\r\n(21) + X-Ignored-Header: (18) = 44
SMUGGLED_BODY = b"0\r\n\r\nGET /admin HTTP/1.1\r\nX-Ignored-Header: "
assert len(SMUGGLED_BODY) == 44


def is_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


class KrSeq(Seq):
    """한글은 KR 스택, 프로토콜 토큰·수치는 MONO 로 분리해 렌더한다."""

    def lanes(s, names, y0=100, lane_w=176):
        s.LX = {}
        n = len(names)
        span = (s.w - 48) - lane_w
        for i, (nm, sub) in enumerate(names):
            x = 24 + lane_w / 2 + (span * i / (n - 1) if n > 1 else 0)
            s.LX[nm] = x
            s.box(x - lane_w / 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            s.t(x, y0 + 20, nm, 13, INK, KR if is_kr(nm) else MONO, "middle", 600)
            s.t(x, y0 + 40, sub, 12, MUTED, KR if is_kr(sub) else MONO)
        s.lane_top = y0 + 48
        return s.LX

    def activation(s, a, y1, y2, fill_c=INK, stroke_c=MUTED):
        x = s.LX[a]
        s.o.append(
            f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" '
            f'fill="{fill_c}12" stroke="{stroke_c}" stroke-width="0.8"/>'
        )

    def msg_at(s, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, lx=None):
        x1, x2 = s.LX[a], s.LX[b]
        d = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 8 * d} {y} L {x2 - 10 * d} {y}", c, 1.5, m=mk, dash=dash)
        mx = lx if lx is not None else (x1 + x2) / 2
        fam = KR if is_kr(label) else MONO
        sz = 12 if is_kr(label) else 11
        s.t(mx, y - 10, label, sz, c, fam, "middle", 600)
        if sub:
            sfam = KR if is_kr(sub) else MONO
            ssz = 12 if is_kr(sub) else 11
            s.t(mx, y + 18, sub, ssz, MUTED, sfam)

    def state_box(s, a, txt, y, c, focal=False):
        x = s.LX[a]
        kr = is_kr(txt)
        sz = 12 if kr else 11
        w = sum(sz if "가" <= ch <= "힣" else sz * 0.65 for ch in txt) + 20
        sw = 1.4 if focal else 1.1
        op = "18" if focal else "14"
        s.o.append(
            f'<rect x="{x - w / 2:.1f}" y="{y - 12}" width="{w:.1f}" height="24" rx="4" '
            f'fill="{c}{op}" stroke="{c}" stroke-width="{sw}"/>'
        )
        s.t(x, y + 4, txt, sz, c, KR if kr else MONO, "middle", 600 if focal else 400)


W, H = 920, 560
d = KrSeq(
    W,
    H,
    "HTTP/1.1 DESYNC · CL.TE",
    "CL.TE 요청 경계 불일치와 다음 요청 오염",
    "앞단 프록시는 Content-Length 44로 요청 전체를 전달하지만 백엔드 WAS는 Transfer-Encoding chunked의 0 청크에서 요청을 끊어 잔여 GET /admin 바이트가 다음 정상 사용자의 요청 앞에 결합된다.",
    "프록시는 Content-Length: 44 로, 백엔드는 Transfer-Encoding: chunked 로 끊어 잔여 바이트가 다음 요청에 붙음",
)

# 4 참여자 레인 (x = 112, 344, 576, 808 — 모두 4의 배수)
d.lanes(
    [
        ("공격자", "CL + TE 송신"),
        ("정상 사용자", "HTTP/1.1"),
        ("앞단 프록시", "CL 우선"),
        ("백엔드 WAS", "TE 우선"),
    ],
    y0=100,
    lane_w=176,
)

RAIL_BOT = 496
for nm, x in d.LX.items():
    if nm == "백엔드 WAS":
        d.line(x, d.lane_top + 6, x, 290, RULE, 1.0, "3 6")
        d.line(x, 318, x, 426, RULE, 1.0, "3 6")
        d.line(x, 454, x, RAIL_BOT, RULE, 1.0, "3 6")
    else:
        d.line(x, d.lane_top + 6, x, RAIL_BOT, RULE, 1.0, "3 6")

# Activation bars (상태 칩과 16px 이상 떨어지도록 구간 분리)
d.activation("앞단 프록시", 184, 256)
d.activation("백엔드 WAS", 232, 272)
d.activation("앞단 프록시", 344, 484)
d.activation("백엔드 WAS", 384, 412, fill_c=ACC, stroke_c=ACC)

# 1. 공격자 -> 앞단 프록시 (라벨을 x=228 빈 간격에 배치해 정상 사용자 레인 교차 방지)
d.msg_at(
    "공격자",
    "앞단 프록시",
    "CL: 44 · TE",
    192,
    c=WARN,
    mk="warn",
    sub="0\\r\\n\\r\\n+GET /admin",
    lx=228,
)

# 2. 앞단 프록시 -> 백엔드 WAS (CL: 44 기준 한 요청으로 전달)
d.msg_at(
    "앞단 프록시",
    "백엔드 WAS",
    "44B 한 요청 전달",
    244,
    c=WARN,
    mk="warn",
    sub="keep-alive 공유",
)

# 3. 백엔드 WAS 상태: 0 청크에서 종결, 잔여 바이트 대기
d.state_box("백엔드 WAS", "0\\r\\n\\r\\n 종결 · 대기", 304, WARN)

# 4. 정상 사용자 -> 앞단 프록시
d.msg_at(
    "정상 사용자",
    "앞단 프록시",
    "GET /home",
    356,
    c=OK,
    mk="ok",
    sub="Cookie: sid",
)

# 5. 앞단 프록시 -> 백엔드 WAS (같은 소켓 재사용)
d.msg_at(
    "앞단 프록시",
    "백엔드 WAS",
    "GET /home 전달",
    396,
    c=OK,
    mk="ok",
    sub="같은 소켓 재사용",
)

# 6. Focal(1곳): 백엔드 WAS 에서 잔여 GET /admin 과 정상 Cookie 결합
d.state_box("백엔드 WAS", "/admin+Cookie 결합", 440, ACC, focal=True)

# 7. 오염된 응답 반환 (dashed return + filled arrowhead)
d.msg_at(
    "백엔드 WAS",
    "앞단 프록시",
    "/admin 응답",
    480,
    c=BAD,
    mk="bad",
    dash="4 3",
)
d.msg_at(
    "앞단 프록시",
    "정상 사용자",
    "오염 응답 수신",
    480,
    c=BAD,
    mk="bad",
    dash="4 3",
)

d.legend(
    512,
    [
        ("CL·TE 불일치 요청", WARN),
        ("정상 사용자 요청", OK),
        ("경계 결합 지점", ACC),
        ("오염 응답 반환", BAD),
    ],
)

d.save("04-01.request-smuggling-desync.svg")
