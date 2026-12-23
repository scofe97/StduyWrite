# 04-01 §6 Telemetry API 적용 범위 셋과 우선순위 — 메시 전체 ⊃ 네임스페이스 ⊃ 워크로드.
# 본문 요구(04-01 「Telemetry API 접근 로그」): Telemetry 설정은 메시 전체(istio-system), 네임스페이스 전체,
#           워크로드(selector 지정) 세 범위가 중첩되며 안쪽(더 좁은 범위)이 바깥을 덮어쓴다.
#           selector 없는 리소스는 네임스페이스당 1개만 허용된다.
# 값 근거: 04-01 §6 및 Istio 1.32 Telemetry 레퍼런스 · mesh.go(prometheus·stackdriver·envoy).
# 타입 스펙: type-nested — 3단 동심 포함 계층(일정 인셋 36/64), 안쪽일수록 획이 진하고 최내부 워크로드에 단일 focal.
import sys; sys.path.insert(0, ".")
from dd import D, INK, MUTED, SOFT, RULE, ACC, INFO, KR, MONO

W, H = 920, 568


def text_w(t, size):
    return sum(size if "가" <= c <= "힣" else size * 0.62 for c in t)


class D13(D):
    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.t(12, 74, lead, 13, MUTED, KR, "start")

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            x += int(text_w(lab, 13)) + 40


d = D13(
    W, H, "NESTED · 04-01 §6",
    "Telemetry API 적용 범위 셋과 우선순위",
    "메시 전체(istio-system) 안에 네임스페이스 전체가, 그 안에 selector로 지정한 워크로드 범위가 놓인다. "
    "안쪽으로 갈수록 구체적이며 바깥 범위의 설정을 덮어쓴다.",
    lead="바깥에서 안쪽으로 갈수록 구체적이며 안쪽 설정이 바깥을 우선 덮어쓰기",
)


def ring(x, y, w, h, tag, sub, stroke, fill, tag_col, focal=False):
    d.o.append(
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="8" fill="{fill}" '
        f'stroke="{stroke}" stroke-width="{1.5 if focal else 1.1}"/>'
    )
    d.t(x + 20, y + 24, tag, 13, tag_col, KR, "start", 600)
    d.t(x + 20, y + 46, sub, 13, ACC if focal else MUTED, KR, "start")


# 3단 균일 인셋 (좌우 36, 상단 64, 하단 24)
ring(
    36, 108, 848, 376,
    "1 · 메시 전체 (istio-system)",
    "루트 네임스페이스 · selector 없음 · 가장 낮은 기본 우선순위",
    f"{INK}48", f"{INK}04", INK,
)
ring(
    72, 172, 776, 288,
    "2 · 네임스페이스 전체 (대상 네임스페이스)",
    "selector 없음 · 네임스페이스당 1개 제한 · 메시 전체 덮어쓰기",
    INFO, f"{INFO}0A", INFO,
)
ring(
    108, 236, 704, 200,
    "3 · 워크로드 지정 (selector 있음 · 최우선)",
    "가장 구체적 · 메시와 네임스페이스 설정 모두 덮어쓰기",
    ACC, f"{ACC}14", ACC, focal=True,
)

# 기본 provider 는 메시 설정(mesh.go)의 값이라 메시 전체 층 상단 우측에 둔다
d.t(864, 132, "메시 설정의 기본 provider 3종", 13, MUTED, KR, "end", 600)
d.t(864, 154, "prometheus · stackdriver · envoy", 12, MUTED, MONO, "end")

# 최내부 워크로드 설정 핵심 2블록 (폭 332, 간격 8 -> 124, 464, 우측 끝 796 < 812)
cards = [
    ("selector.matchLabels", "app: istio-ingressgateway", "대상 Pod만 선택"),
    ("accessLogging", "providers: [{name: envoy}]", "disabled: false"),
]
for i, (head, val, sub) in enumerate(cards):
    cx = 124 + i * 340
    d.tone(cx, 304, 332, 100, ACC, 6, "10", 1.0)
    d.t(cx + 166, 332, head, 13, INK, KR if any("가" <= c <= "힣" for c in head) else MONO, "middle", 600)
    d.t(cx + 166, 360, val, 11, ACC, MONO, "middle", 600)
    d.t(cx + 166, 386, sub, 13, MUTED, KR if any("가" <= c <= "힣" for c in sub) else MONO, "middle")

d.t(36, 506, "우선순위: 워크로드 > 네임스페이스 > 메시 전체 · default 프로필 기본 로깅은 꺼짐", 13, MUTED, KR, "start")

d.legend(H - 44, [
    ("워크로드 최우선(핵심)", ACC),
    ("네임스페이스 범위", INFO),
    ("메시 전역 기본값", MUTED),
])
d.save("04-01.telemetry-scope-nested.svg")
print("ok 04-01 telemetry-scope-nested")
