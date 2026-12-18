#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# 타입 스펙: type-sequence
"""OpenTelemetry Operator MutatingWebhook 자동계측 주입 및 OTLP 스팬 전송 시퀀스.

선언이 SSOT다. 생성된 SVG 를 손으로 고치지 않는다 (writing-method Diagram Design 계약).
"""
import importlib.util
import pathlib
import sys

ASSETS = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ASSETS))
try:
    from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO
except ModuleNotFoundError:
    _prim = pathlib.Path.home() / "claude/.claude/skills/writing-method/assets/scripts/dd-primitives.py"
    _spec = importlib.util.spec_from_file_location("dd", _prim)
    _mod = importlib.util.module_from_spec(_spec)
    sys.modules["dd"] = _mod
    _spec.loader.exec_module(_mod)
    from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, INFO, KR, MONO

W, H = 1000, 660
assert W % 4 == 0 and H % 4 == 0


def has_kr(txt):
    return any("가" <= ch <= "힣" for ch in str(txt))


class OperatorSeq(Seq):
    """5개 참여자 레인을 4px 격자에 맞추고 한글은 KR 13px, 식별자·헤더 값은 MONO 11px 로 구분한다."""

    def lanes(self, names, y0=104, lane_w=172):
        self.LX = {}
        centers = [108, 304, 500, 696, 892]
        for x, (nm, sub) in zip(centers, names):
            self.LX[nm] = x
            self.box(x - lane_w // 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            sz_n = 13 if has_kr(nm) else 12
            self.t(x, y0 + 20, nm, sz_n, INK, KR if has_kr(nm) else MONO, "middle", 600)
            sz_s = 13 if has_kr(sub) else 11
            self.t(x, y0 + 39, sub, sz_s, MUTED, KR if has_kr(sub) else MONO)
        self.lane_top = y0 + 48
        return self.LX

    def act(self, lane, y1, y2, c=MUTED):
        x = self.LX[lane]
        self.o.append(
            f'<rect x="{x - 4}" y="{y1}" width="8" height="{y2 - y1}" rx="2" '
            f'fill="{INK}0F" stroke="{c}" stroke-width="0.9"/>'
        )

    def msg(self, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, label_x=None):
        x1, x2 = self.LX[a], self.LX[b]
        sgn = 1 if x2 > x1 else -1
        self.path(f"M {x1 + 5 * sgn} {y} L {x2 - 5 * sgn} {y}", c, 1.5, m=mk, dash=dash)
        mx = label_x if label_x is not None else (x1 + x2) // 2
        lsz = 13 if has_kr(label) else 11
        self.t(mx, y - 10, label, lsz, c, KR if has_kr(label) else MONO, "middle", 600)
        if sub:
            ssz = 13 if has_kr(sub) else 11
            self.t(mx, y + 18, sub, ssz, MUTED, KR if has_kr(sub) else MONO)

    def state(self, a, txt, y, c):
        x = self.LX[a]
        is_kr = has_kr(txt)
        sz = 13 if is_kr else 11
        w = int(sum(sz if "가" <= ch <= "힣" else sz * 0.62 for ch in str(txt)) + 24)
        w = (w + 3) // 4 * 4
        # 불투명 PAPER 바탕을 먼저 깔아 뒤쪽 점선 라이프라인이 글자를 비치지 않게 한다
        self.o.append(
            f'<rect x="{x - w // 2}" y="{y - 12}" width="{w}" height="24" rx="4" fill="{PAPER}"/>'
        )
        self.o.append(
            f'<rect x="{x - w // 2}" y="{y - 12}" width="{w}" height="24" rx="4" '
            f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>'
        )
        self.t(x, y + 4, txt, sz, c, KR if is_kr else MONO)


d = OperatorSeq(
    W,
    H,
    "SEQUENCE · OTEL OPERATOR ZERO-CODE INJECTION",
    "OTel Operator MutatingWebhook 의 Java 자동계측 주입 흐름",
    "inject-java 어노테이션이 붙은 Pod 생성 요청을 K8s API Server 가 OTel Operator MutatingWebhook 으로 넘기고 "
    "Instrumentation CRD 를 조회해 InitContainer 와 JAVA_TOOL_OPTIONS 패치를 반환한 뒤, "
    "앱 Pod 기동 후 OTLP 스팬이 OTel Collector 로 전송되는 시간순 흐름이다.",
    lead="Admission 단계에서 InitContainer 와 JAVA_TOOL_OPTIONS 를 패치해 이미지 재빌드 없이 OTLP 스팬을 전송합니다",
)

d.lanes(
    [
        ("K8s API Server", "Admission 제어"),
        ("OTel Operator", "MutatingWebhook"),
        ("Instrumentation", "v1alpha1 CRD"),
        ("App Pod", "orders-api"),
        ("OTel Collector", ":4318 OTLP/HTTP"),
    ],
    y0=104,
    lane_w=172,
)
d.rails(592)

# 활성 구간 막대 (state 칩과 겹치지 않게 y 구간 분리)
d.act("K8s API Server", 204, 376, INFO)
d.act("OTel Operator", 204, 376, INFO)
d.act("Instrumentation", 252, 320, INFO)
d.act("K8s API Server", 408, 432, INFO)
d.act("App Pod", 408, 444, INFO)
d.act("App Pod", 544, 584, OK)
d.act("OTel Collector", 544, 584, OK)

# 1. Pod 생성 요청 수신 상태
d.state("K8s API Server", 'inject-java: "true"', 180, INFO)

# 2. AdmissionReview 호출
d.msg(
    "K8s API Server",
    "OTel Operator",
    "AdmissionReview",
    220,
    c=INFO,
    mk="info",
    sub="Pod(orders-api)",
)

# 3. Instrumentation CRD 조회 및 반환
d.msg(
    "OTel Operator",
    "Instrumentation",
    "GET Instrumentation",
    264,
    c=INFO,
    mk="info",
    sub="default/demo-inst",
)
d.msg(
    "Instrumentation",
    "OTel Operator",
    "java.image · :4318",
    312,
    c=INFO,
    mk="info",
    dash="5 4",
    sub="parentbased_traceidratio",
)

# 4. JSON Patch 반환 (Focal: ACC)
d.msg(
    "OTel Operator",
    "K8s API Server",
    "JSON Patch 반환",
    364,
    c=ACC,
    mk="acc",
    sub="Init + JAVA_TOOL_OPTIONS",
)

# 5. 패치된 Pod 생성 (라벨은 500·696 레인 사이 598 에 배치해 레인 겹침 회피)
d.msg(
    "K8s API Server",
    "App Pod",
    "패치된 Pod 생성",
    420,
    c=INFO,
    mk="info",
    sub="emptyDir · javaagent",
    label_x=598,
)

# 6. InitContainer 실행 및 앱 기동 상태
d.state("App Pod", "Init: cp javaagent.jar", 468, WARN)
d.state("App Pod", "-javaagent:/otel-auto-…/javaagent.jar", 516, OK)

# 7. 앱에서 Collector 로 OTLP 스팬 전송
d.msg(
    "App Pod",
    "OTel Collector",
    "POST /v1/traces",
    564,
    c=OK,
    mk="ok",
    sub="OTLP · service=orders",
)

LEG_Y = 612
assert H - (LEG_Y + 24) >= 16
d.legend(
    LEG_Y,
    [
        ("Webhook·CRD 조회", INFO),
        ("Pod 패치 반환(Focal)", ACC),
        ("InitContainer 복사", WARN),
        ("자동계측·OTLP 전송", OK),
    ],
)

out = ASSETS / "01-01.otel-operator-injection.svg"
d.save(str(out))
print(f"wrote {out.name}")
