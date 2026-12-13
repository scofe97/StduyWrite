# 타입 스펙: type-sequence
"""01-06 초기 바이트 감지 프록시와 Server-First 교착 시퀀스."""
import os, sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, KR, MONO


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


class KrSeq(Seq):
    """한글은 KR, 영문·식별자는 MONO 로 갈라 찍는 Seq 서브클래스."""

    def custom_lanes(self, names, xs, y0=104, lane_w=216, lane_h=48):
        self.LX = {}
        for (nm, sub), x in zip(names, xs):
            self.LX[nm] = x
            self.box(x - lane_w // 2, y0, lane_w, lane_h, PAPER2, RULE, 1.0)
            self.t(x, y0 + 20, nm, 13, INK, KR if has_kr(nm) else MONO, "middle", 600)
            self.t(x, y0 + 38, sub, 12, MUTED, KR if has_kr(sub) else MONO, "middle", 400)
        self.lane_top = y0 + lane_h
        return self.LX

    def act(self, a, y1, y2, c=MUTED):
        x = self.LX[a]
        self.o.append(
            f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" '
            f'fill="{c}18" stroke="{c}" stroke-width="0.8"/>'
        )

    def msg(self, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None):
        x1, x2 = self.LX[a], self.LX[b]
        d = 1 if x2 > x1 else -1
        self.path(f"M {x1 + 12 * d} {y} L {x2 - 12 * d} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) // 2
        fam = KR if has_kr(label) else MONO
        self.t(mx, y - 10, label, 12, c, fam, "middle", 600)
        if sub:
            sfam = KR if has_kr(sub) else MONO
            self.t(mx, y + 18, sub, 12, MUTED, sfam, "middle", 400)

    def state(self, a, txt, y, c):
        x = self.LX[a]
        is_kr = has_kr(txt)
        w = int(sum(12.2 if "가" <= ch <= "힣" else 7.4 for ch in txt) + 24)
        w = ((w + 3) // 4) * 4
        self.o.append(
            f'<rect x="{x - w // 2}" y="{y - 12}" width="{w}" height="24" rx="4" '
            f'fill="{PAPER}" stroke="{c}" stroke-width="1.1"/>'
        )
        self.t(x, y + 4, txt, 12, c, KR if is_kr else MONO, "middle", 600)


W, H = 920, 584
d = KrSeq(
    W,
    H,
    "PROXY · 01-06 · SEQUENCE",
    "초기 바이트 감지 프록시와 Server-First 교착",
    "TCP 3-way handshake 성립 후 클라이언트와 프록시가 서로 첫 바이트를 기다리다 타임아웃으로 끊기는 흐름",
    "TCP 연결은 성립하지만 클라이언트와 프록시가 서로 첫 바이트를 기다리다 기한 초과로 끊깁니다.",
)

XS = [148, 460, 772]
d.custom_lanes(
    [
        ("클라이언트", "MySQL · SMTP"),
        ("프록시", "ssl_preread · tls_inspector"),
        ("백엔드 서버", "Server-First"),
    ],
    XS,
    y0=104,
    lane_w=224,
    lane_h=48,
)
d.rails(512)

# 1. TCP 3-way handshake (커널 완료)
d.msg("클라이언트", "프록시", "SYN", 188, OK, "ok")
d.msg("프록시", "클라이언트", "SYN-ACK", 224, OK, "ok", dash="5 4")
d.msg("클라이언트", "프록시", "ACK · ESTABLISHED", 260, OK, "ok")

# 2. 상호 대기 교착 구간 (focal 1곳)
d.tone(36, 292, 540, 108, ACC, r=6, op="12", sw=1.4)
d.state("클라이언트", "서버 greeting 대기", 332, ACC)
d.state("프록시", "클라이언트 첫 바이트 대기", 332, ACC)
d.t(304, 380, "상호 대기 · payload 0 bytes", 12, ACC, KR, "middle", 600)

# 백엔드는 아직 연결되지 않음
d.state("백엔드 서버", "미연결 · greeting 미송신", 332, INFO)

# 3. 기한 초과 종료
d.state("프록시", "기한 만료 (15s · 30s)", 436, BAD)
d.msg("프록시", "클라이언트", "FIN / RST", 484, BAD, "bad", dash="5 4", sub="ERROR 2013 · EOF")

# 범례
d.legend(
    532,
    [
        ("TCP 연결 성립", OK),
        ("교착 · 첫 바이트 대기", ACC),
        ("미연결 백엔드", INFO),
        ("기한 초과 종료", BAD),
    ],
)

out = d.save("01-06.server-first-deadlock.svg")
print("wrote:", out)
