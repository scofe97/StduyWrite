# 사실 출처: CoreDNS forward plugin 공식 문서 (0.5s . IN NS, max_fails 2, REFUSED/SERVFAIL/NOTIMPL/NXDOMAIN 생존 판정)
# 타입 스펙: type-sequence
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, KR, MONO


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


class Seq13(Seq):
    """dd.py 무수정으로 한글 스택·13px 크기·ALT 프레임을 지원하는 시퀀스 렌더러."""

    def __init__(self, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            self.t(12, 74, lead, 13, MUTED, KR, "start")

    def lanes(self, names, centers, y0=96, lane_w=188):
        self.LX = {}
        for (nm, sub), x in zip(names, centers):
            self.LX[nm] = x
            self.box(x - lane_w // 2, y0, lane_w, 52, PAPER2, RULE, 1.0)
            self.t(x, y0 + 22, nm, 14, INK, KR, "middle", 600)
            self.t(x, y0 + 42, sub, 13 if has_kr(sub) else 12, MUTED, KR if has_kr(sub) else MONO)
        self.lane_top = y0 + 52
        return self.LX

    def act(self, a, y1, y2):
        x = self.LX[a]
        self.o.append(
            f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" '
            f'fill="{INK}0F" stroke="{MUTED}" stroke-width="0.8"/>'
        )

    def msg(self, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, lx=None, bold=True):
        x1, x2 = self.LX[a], self.LX[b]
        d = 1 if x2 > x1 else -1
        self.path(f"M {x1 + 8 * d} {y} L {x2 - 10 * d} {y}", c, 1.5, m=mk, dash=dash)
        mx = lx if lx is not None else (x1 + x2) // 2
        kr = has_kr(label)
        self.t(mx, y - 10, label, 13 if kr else 11, c, KR if kr else MONO, "middle", 600 if bold else 400)
        if sub:
            skr = has_kr(sub)
            self.t(mx, y + 18, sub, 13 if skr else 11, MUTED, KR if skr else MONO)

    def pill(self, a, txt, y, c):
        x = self.LX[a]
        kr = has_kr(txt)
        sz = 13 if kr else 11
        w = int(sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in txt)) + 20
        self.o.append(
            f'<rect x="{x - w // 2}" y="{y - 12}" width="{w}" height="24" rx="9" '
            f'fill="{PAPER}" stroke="{c}" stroke-width="1.2"/>'
        )
        self.t(x, y + 5, txt, sz, c, KR if kr else MONO, "middle", 600)

    def legend(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            self.o.append(
                f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" '
                f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
            )
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            tw = sum(13 if "가" <= ch <= "힣" else 13 * 0.62 for ch in lab)
            x += int(tw) + 40


W, H = 960, 704
d = Seq13(
    W,
    H,
    "COREDNS UPSTREAM FAILURE SEQUENCE",
    "CoreDNS 상위 DNS 타임아웃 우회와 오류 응답 반환 비교",
    "Pod 가 github.com 을 질의할 때 상위 사내 DNS 가 무응답이면 진행 중인 질의는 down 표시를 기다리지 않고 곧바로 다음 상위인 공용 DNS 로 재시도해 정상 IP 를 반환한다. 이와 별도로 0.5초 간격 . IN NS 헬스체크가 max_fails 2 회 실패하면 down 표시해 뒤이은 질의에서 제외한다. 반면 NXDOMAIN·REFUSED·SERVFAIL·NOTIMPL 패킷을 받으면 생존으로 판정하고 오류를 Pod 에 그대로 반환한다.",
    "무응답 시 진행 질의는 즉시 공용 DNS 로 재시도하고 별도 헬스체크로 down 표시 · 오류 패킷은 생존 판정 후 그대로 반환",
)

CENTERS = (120, 360, 600, 840)
d.lanes(
    [
        ("클러스터 Pod", "ClusterFirst"),
        ("CoreDNS", "forward ."),
        ("사내 DNS", "외부 이름 모름"),
        ("공용 DNS", "외부 이름 해석"),
    ],
    CENTERS,
    y0=96,
    lane_w=188,
)
d.rails(632)

# ALT combined fragment frame (spans all 4 lifelines, >= 64px inset from centers)
FX, FY, FW, FH = 48, 200, 864, 424
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" '
    f'fill="{INK}0A" stroke="{INK}38" stroke-width="1"/>'
)
# Operator tab (eyebrow 8px mono)
d.o.append(
    f'<rect x="{FX}" y="{FY}" width="44" height="18" rx="2" '
    f'fill="{PAPER}" stroke="{INK}38" stroke-width="1"/>'
)
d.t(FX + 22, FY + 12, "ALT", 8, MUTED, MONO, "middle", 600)

# Divider between Region 1 and Region 2
DIV_Y = 468
d.line(FX + 8, DIV_Y, FX + FW - 8, DIV_Y, f"{INK}33", 1.0, "4 3")

# Activation bars on CoreDNS
d.act("CoreDNS", 172, 360)
d.act("CoreDNS", 512, 608)

# Shared start request above ALT
d.msg("클러스터 Pod", "CoreDNS", "1 github.com 질의", 176, MUTED, "ar")

# Region 1: Network timeout -> immediate retry -> normal IP -> separate health check & down mark
d.t(136, 224, "[경로 A: 통신 타임아웃]", 13, OK, KR, "start", 600)
d.msg("CoreDNS", "사내 DNS", "2a github.com 전달 (무응답)", 256, WARN, "warn")
d.msg("CoreDNS", "공용 DNS", "2b 즉시 공용 DNS 재시도", 296, OK, "ok", lx=720)
d.msg("공용 DNS", "CoreDNS", "정상 IP 응답", 328, OK, "ok", dash="4 3", lx=720, bold=False)
d.msg("CoreDNS", "클러스터 Pod", "2c 정상 IP 반환", 356, ACC, "acc")
d.msg("CoreDNS", "사내 DNS", "2d 별도 0.5s . IN NS", 392, WARN, "warn", dash="4 3", sub="max_fails 2 실패 → 이후 제외")
d.pill("사내 DNS", "down 표시", 440, BAD)

# Region 2: DNS error response -> considered healthy -> returned to Pod
d.t(136, 492, "[경로 B: DNS 오류 응답 패킷]", 13, BAD, KR, "start", 600)
d.msg("CoreDNS", "사내 DNS", "3a github.com 전달", 524, MUTED, "ar")
d.msg("사내 DNS", "CoreDNS", "3b NXDOMAIN · REFUSED", 560, BAD, "bad", dash="4 3", sub="SERVFAIL · NOTIMPL")
d.pill("사내 DNS", "생존 판정 (제외 안 됨)", 600, WARN)
d.msg("CoreDNS", "클러스터 Pod", "3c 오류 그대로 반환", 600, BAD, "bad", dash="4 3")

d.legend(652, [
    ("우회 뒤 정상 반환", ACC),
    ("건강한 상위 우회", OK),
    ("헬스체크 · 생존 오판", WARN),
    ("비정상 전환 · 오류 전파", BAD),
])

d.save("02-01.coredns-upstream-failure.svg")
