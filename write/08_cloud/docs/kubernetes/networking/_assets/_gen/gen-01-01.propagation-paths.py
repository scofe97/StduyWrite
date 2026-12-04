#!/usr/bin/env python3
# 타입 스펙: type-flowchart
"""Kubernetes TLS Secret 갱신 전파 경로: API Watch vs 볼륨 마운트 비교."""
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.dirname(HERE)
sys.path.insert(0, ASSETS)
from dd import D, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 476
d = D(
    W, H,
    "KUBERNETES · TLS SECRET PROPAGATION",
    "TLS Secret 갱신 전파 경로 — API Watch vs 볼륨 마운트",
    "kubernetes.io/tls Secret 을 kubectl apply 로 갱신했을 때 API Watch 기반 진입 컨트롤러와 볼륨 마운트·환경변수 파드의 반영 차이를 비교한다.",
    "같은 kubectl apply 여도 소비 방식에 따라 무중단 자동 반영·주기적 파일 교체·파드 재기동 필수로 갈린다",
)

# Left source box: Secret update
sx, sy, sw, sh = 24, 155, 220, 145
d.tone(sx, sy, sw, sh, ACC, r=8, op="18", sw=1.4)
d.t(sx + sw / 2, sy + 26, "Secret 갱신 (제자리 apply)", 13, ACC, KR, weight=600)
d.t(sx + sw / 2, sy + 48, "type: kubernetes.io/tls", 11, INK, MONO)
d.line(sx + 16, sy + 62, sx + sw - 16, sy + 62, RULE, 0.8)
d.t(sx + sw / 2, sy + 82, "tls.crt (리프 + 중간 CA)", 11, MUTED, KR)
d.t(sx + sw / 2, sy + 100, "tls.key (개인키)", 11, MUTED, KR)
d.t(sx + sw / 2, sy + 124, "--dry-run=client | apply -f -", 10, SOFT, MONO)

# Branch 1 (Top): API Watch Path
b1y, b1h = 100, 108
d.tone(296, b1y, 260, b1h, INFO, r=8, op="14", sw=1.2)
d.t(426, b1y + 24, "경로 1 · API Watch (Informer)", 12, INFO, KR, weight=600)
d.t(426, b1y + 46, "Ingress / Gateway 컨트롤러", 12, INK, KR, weight=500)
d.t(426, b1y + 66, "spec.tls[].secretName 일치 확인", 11, MUTED, MONO)
d.t(426, b1y + 86, "변경 이벤트 즉시 수신", 11, MUTED, KR)

d.tone(616, b1y, 320, b1h, OK, r=8, op="14", sw=1.2)
d.t(776, b1y + 24, "진입 프록시 무중단 재적재", 12.5, OK, KR, weight=600)
d.t(776, b1y + 46, "NGINX · Envoy · OpenShift Route", 11, INK, MONO)
d.t(776, b1y + 68, "프록시 메모리·설정 자동 갱신", 11, MUTED, KR)
d.t(776, b1y + 88, "백엔드 앱 파드 재기동 불필요", 11, OK, KR, weight=500)

# Branch 2 (Middle): Whole Volume Mount
b2y, b2h = 224, 92
d.tone(296, b2y, 260, b2h, WARN, r=8, op="14", sw=1.2)
d.t(426, b2y + 24, "경로 2 · 전체 볼륨 마운트", 12, WARN, KR, weight=600)
d.t(426, b2y + 46, "kubelet 주기적 동기화", 11.5, INK, KR)
d.t(426, b2y + 68, "심볼릭 링크 원자 교체 (최종 일관성)", 11, MUTED, KR)

d.tone(616, b2y, 320, b2h, WARN, r=8, op="12", sw=1.1)
d.t(776, b2y + 24, "파일 자동 갱신 · 앱 감지는 별개", 12, WARN, KR, weight=600)
d.t(776, b2y + 46, "디스크 파일은 자동 교체됨", 11, INK, KR)
d.t(776, b2y + 68, "기동 시 1회 로드 앱(JVM 등)은 재기동 필요", 11, MUTED, KR)

# Branch 3 (Bottom): subPath / env
b3y, b3h = 332, 76
d.tone(296, b3y, 260, b3h, BAD, r=8, op="14", sw=1.2)
d.t(426, b3y + 24, "경로 3 · subPath · env / envFrom", 12, BAD, KR, weight=600)
d.t(426, b3y + 48, "kubelet 자동 갱신 예외 대상", 11, MUTED, KR)

d.tone(616, b3y, 320, b3h, BAD, r=8, op="12", sw=1.1)
d.t(776, b3y + 24, "실행 중 자동 반영 불가", 12, BAD, KR, weight=600)
d.t(776, b3y + 48, "파드 재생성(rollout restart) 필수", 11, INK, KR)

# Arrows from source to 3 branches (staggered bus x to avoid segment overlap)
src_rx = sx + sw
d.arrow([(src_rx, sy + 35), (262, sy + 35), (262, b1y + b1h / 2), (294, b1y + b1h / 2)], INFO, "info")
d.arrow([(src_rx, sy + 72), (272, sy + 72), (272, b2y + b2h / 2), (294, b2y + b2h / 2)], WARN, "warn")
d.arrow([(src_rx, sy + 110), (262, sy + 110), (262, b3y + b3h / 2), (294, b3y + b3h / 2)], BAD, "bad")

# Arrows from middle to right
d.arrow([(556, b1y + b1h / 2), (614, b1y + b1h / 2)], OK, "ok")
d.arrow([(556, b2y + b2h / 2), (614, b2y + b2h / 2)], WARN, "warn")
d.arrow([(556, b3y + b3h / 2), (614, b3y + b3h / 2)], BAD, "bad", dash="5,4")

d.legend(422, [
    ("무중단 자동 반영", OK),
    ("파일 갱신 (앱 재적재 별도)", WARN),
    ("파드 재기동 필수", BAD),
])

out = os.path.join(ASSETS, "01-01.propagation-paths.svg")
d.save(out)
print("wrote", out)
