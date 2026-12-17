# 타입 스펙: type-sequence
# 03-04 §2 GitLab Webhook 트리거, 차단 경계(ALT), Commit Status 보고, MR 머지 게이트 시퀀스
"""03-04 GitLab Webhook·MR 머지 게이트 시퀀스(type-sequence) — 도식 생성기.

실행: cd ~/runners-high/write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-03-04.gitlab-jenkins-webhook-flow.py
"""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import (  # noqa: E402
    Seq,
    PAPER,
    PAPER2,
    INK,
    MUTED,
    RULE,
    ACC,
    OK,
    WARN,
    BAD,
    INFO,
    KR,
    MONO,
)


def _kr(txt):
    return KR if any("가" <= c <= "힣" for c in str(txt)) else MONO


def _text_w(txt, size):
    return sum(size * (1.0 if "가" <= c <= "힣" else 0.62) for c in str(txt)) + 16


class SeqKR(Seq):
    def lanes_grid(s, names, y0=100, lane_w=188, x0=28, stride=236):
        s.LX = {}
        for i, (nm, sub) in enumerate(names):
            cx = x0 + lane_w // 2 + i * stride
            s.LX[nm] = cx
            s.box(cx - lane_w // 2, y0, lane_w, 48, PAPER2, RULE, 1.0, 6)
            s.t(cx, y0 + 21, nm, 13, INK, _kr(nm), "middle", 600)
            s.t(cx, y0 + 39, sub, 12, MUTED, _kr(sub))
        s.lane_top = y0 + 48
        return s.LX

    def msg(s, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, mask=True):
        x1, x2 = s.LX[a], s.LX[b]
        d = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 8 * d} {y} L {x2 - 12 * d} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) // 2
        if mask:
            lw = int(_text_w(label, 13))
            s.o.append(
                f'<rect x="{mx - lw // 2}" y="{y - 25}" width="{lw}" height="18" rx="3" fill="{PAPER}"/>'
            )
        s.t(mx, y - 12, label, 13, c, _kr(label), "middle", 600)
        if sub:
            if mask:
                sw = int(_text_w(sub, 13))
                s.o.append(
                    f'<rect x="{mx - sw // 2}" y="{y + 6}" width="{sw}" height="18" rx="3" fill="{PAPER}"/>'
                )
            s.t(mx, y + 20, sub, 13, MUTED, _kr(sub))

    def state(s, a, txt, y, c):
        x = s.LX[a]
        w = int(_text_w(txt, 13)) + 8
        s.o.append(
            f'<rect x="{x - w // 2}" y="{y - 14}" width="{w}" height="28" rx="4" '
            f'fill="{PAPER}" stroke="{c}" stroke-width="1.2"/>'
        )
        s.o.append(
            f'<rect x="{x - w // 2}" y="{y - 14}" width="{w}" height="28" rx="4" fill="{c}22"/>'
        )
        s.t(x, y + 4, txt, 13, c, _kr(txt), "middle", 600)


W = 960
Y_M1 = 188
ALT_TOP = 224
Y_M2 = 288
Y_M3 = 356
ALT_DIV = 388
ALT_G2 = 414
Y_ST_BAD = 450
ALT_BOT = 480
Y_M4 = 524
Y_M5 = 588
Y_M6 = 652
RAIL_BOT = 688
LEG_Y = RAIL_BOT + 20  # 708
H = LEG_Y + 48  # 756

d = SeqKR(
    W,
    H,
    "GITLAB · JENKINS WEBHOOK & MERGE GATE",
    "GitLab Webhook 트리거와 MR 머지 게이트 흐름",
    "개발자 Push 와 MR 생성부터 GitLab Webhook 발송 및 3개 초과 스킵·4회 연속 실패 차단 분기, Jenkins 빌드 실행, Commit Status API 보고, GitLab 머지 게이트 판정까지의 시퀀스",
    lead="ALT 경계를 통과해야 Jenkins 가 실행되고, Commit Status 결과로 MR 머지 여부가 갈립니다",
)

DEV, HOOK, JENK, GATE = "개발자", "GitLab Webhook", "Jenkins", "GitLab MR Gate"
d.lanes_grid([
    (DEV, "git push · MR"),
    (HOOK, "Push·MR Hook"),
    (JENK, "/project/app"),
    (GATE, "Commit Status"),
])
d.rails(RAIL_BOT)

# ALT 결합 프래그먼트: Webhook 과 Jenkins 레인 범위만 감쌈
ALT_X = d.LX[HOOK] - 116  # 242
ALT_W = (d.LX[JENK] + 116) - ALT_X  # 468
d.o.append(
    f'<rect x="{ALT_X}" y="{ALT_TOP}" width="{ALT_W}" height="{ALT_BOT - ALT_TOP}" rx="4" '
    f'fill="#F5F5F308" stroke="{RULE}" stroke-width="1.0"/>'
)
# ALT 연산자 탭 (eyebrow mono)
d.o.append(
    f'<rect x="{ALT_X}" y="{ALT_TOP}" width="44" height="18" rx="2" '
    f'fill="{PAPER}" stroke="{RULE}" stroke-width="1.0"/>'
)
d.t(ALT_X + 22, ALT_TOP + 12, "ALT", 9, MUTED, MONO, "middle", 600)

# Region 1 가드
d.t(ALT_X + 56, ALT_TOP + 14, "[정상 · ≤3브랜치 · 활성 Hook]", 13, OK, KR, "start", 600)

# Region 1→2 구분선
d.line(ALT_X + 8, ALT_DIV, ALT_X + ALT_W - 8, ALT_DIV, RULE, 1.0, "4 3")

# Region 2 가드
d.t(ALT_X + 12, ALT_G2, "[차단 · >3브랜치 스킵 · 4회 연속 실패]", 13, BAD, KR, "start", 600)

# 메시지 시퀀스
d.msg(DEV, HOOK, "Push / MR 이벤트", Y_M1, INFO, "info", sub="SHA a1b2c3d", mask=False)
d.msg(HOOK, JENK, "POST /project/app", Y_M2, INFO, "info", sub="X-Gitlab-Token", mask=False)
d.msg(JENK, HOOK, "200 OK · 큐 등록", Y_M3, OK, "ok", dash="5 4", mask=False)

# 차단 상태 칩 (ALT Region 2 안, HOOK · JENK 레인)
d.state(HOOK, "미발송 · 자동 비활성", Y_ST_BAD, BAD)
d.state(JENK, "Test 2xx 로 재활성화", Y_ST_BAD, OK)

# 빌드 상태 보고 및 머지 게이트
d.msg(JENK, GATE, "Commit Status: running", Y_M4, WARN, "warn", sub="updateGitlabCommitStatus", mask=False)
d.msg(JENK, GATE, "POST /statuses/a1b2c3d", Y_M5, ACC, "acc", sub="state: success | failed", mask=False)
d.msg(GATE, DEV, "Pipelines must succeed 판정", Y_M6, OK, "ok", dash="5 4", sub="통과 시 머지 · 실패 시 차단", mask=True)

d.legend(
    LEG_Y,
    [
        ("트리거 요청", INFO),
        ("진행 보고", WARN),
        ("최종 상태 보고", ACC),
        ("정상 응답·통과", OK),
        ("스킵·비활성 차단", BAD),
    ],
)

out_path = pathlib.Path(__file__).resolve().parent.parent / "03-04.gitlab-jenkins-webhook-flow.svg"
d.save(str(out_path))
print(f"saved: {out_path}")
