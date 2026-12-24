# 06-03 §6 — 개선 Corefile 1단계와 2단계를 줄 단위로 맞대어, 무엇을 왜 뺐는지와 둘째 블록 prometheus 유지 이유를 보인다.
# 본문 근거: 이 노트 §6 의 두 Corefile 코드 블록과 「2단계 Corefile 정리」.
# 1차 근거: upstream — 1.3.1 예고 · 1.4.0 기본화 · 1.5.2(PR #2956) no-op · 1.7.0 제거(unknown property).
#           prometheus — plugin/metrics/setup.go:72-75 AddPlugin 블록별 미들웨어 등록(빼면 coredns_dns_* 외부 집계 누락; cache·proxy 기본 registry 지표는 잔존).
# 타입 스펙: type-dp-security-matrix — 줄(행) × 단계(열) 격자에서 칸이 있음·뺌·추가·유지 중 무엇인지가 논지다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER2, RULE, OK, BAD, WARN, KR, MONO

W, H = 880, 668
d = D(W, H, "LEARNING COREDNS · 06-03 §6",
      "두 단계에 걸쳐 무엇을 뺐나",
      "1단계는 클러스터 존을 블록 앞으로 옮겨 캐시를 떼고, 2단계는 폐기된 레코드와 중복 줄을 뺀다. "
      "upstream 은 1.4.0 기본화 · 1.5.2 no-op 후 1.7.0 에서 제거돼 오류가 나며, 둘째 블록 prometheus 는 운영에서 유지해야 한다.",
      "주황 줄은 1.7.0+ 기동 오류 · 노란 칸은 원서 생략이나 운영 유지 필수입니다")

COLS = [(20, 290, "줄"), (320, 100, "1단계"), (430, 100, "2단계"), (540, 320, "왜")]
first = [
    ("errors", "있음", "있음", ""),
    ("health", "있음", "있음", "1.5.0 부터 플러그인 상태 대신 생존만"),
    ("kubernetes · pods insecure", "있음", "뺌", "파드 레코드 명세 제거"),
    ("kubernetes · upstream", "있음", "뺌", "1.4.0 기본 · 1.5.2 no-op · 1.7.0 제거"),
    ("kubernetes · fallthrough", "있음", "뺌", "CIDR 열거 가능 시"),
    ("ready", "없음", "추가", "API 캐시 완료 즉시 준비"),
    ("prometheus :9153", "있음", "있음", "블록별 미들웨어 등록"),
    ("forward . UPSTREAMNAMESERVER", "있음", "뺌", "CIDR 열거 가능 시"),
    ("loop · reload · loadbalance", "있음", "있음", ""),
]
second = [
    ("errors · forward · cache · loop", "있음", "있음", ""),
    ("prometheus :9153", "있음", "유지", "빼면 coredns_dns_* 외부 집계 누락"),
]
PITCH, RH = 34, 30


def colour(v):
    return {"뺌": BAD, "추가": OK, "유지": WARN}.get(v, MUTED)


def rows(items, y0):
    for i, (line, s1, s2, why) in enumerate(items):
        y = y0 + i * PITCH
        focal = "upstream" in line
        if focal:
            d.tone(16, y - 2, 848, RH + 4, ACC, 6, "14", 1.4)
        for x, w, _ in COLS:
            if not focal:
                d.box(x, y, w, RH, PAPER2, RULE, 0.8, 4)
        d.t(32, y + 20, line, 12, ACC if focal else INK, MONO, "start", 600)
        d.t(370, y + 20, s1, 12, colour(s1), KR)
        d.t(480, y + 20, s2, 12, colour(s2), KR, "middle", 600)
        if why:
            d.t(552, y + 20, why, 12, WARN if s2 == "유지" else MUTED, KR, "start")


for x, w, head in COLS:
    d.t(x + 12, 112, head, 12, SOFT, KR, "start", 600)
d.t(20, 136, "첫 블록 · CLUSTER_DOMAIN REVERSE_CIDRS", 12, SOFT, MONO, "start", 600)
rows(first, 146)
y2 = 146 + len(first) * PITCH + 18
d.t(20, y2, "둘째 블록 · .", 12, SOFT, MONO, "start", 600)
rows(second, y2 + 10)

d.t(20, 578, "upstream · 1.3.1 예고 → 1.4.0 기본화 → 1.5.2 no-op(#2956) → 1.7.0 제거(unknown property)", 13, MUTED, KR, "start")
d.t(20, 600, "둘째 블록 prometheus · cache·proxy 지표는 남으나 coredns_dns_* 집계를 위해 유지", 12, SOFT, KR, "start")

d.legend(620, [("1.7.0+ 기동 오류", ACC), ("뺀 줄", BAD), ("더한 줄", OK), ("운영 유지 필수", WARN)])
d.save("06-03.corefile-stages.svg")
