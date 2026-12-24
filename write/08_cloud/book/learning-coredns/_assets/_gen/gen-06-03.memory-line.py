# 06-03 §4 — 메모리 추정식 두 개를 파드+서비스 수 축에 그리고, 170MB 기준선(170Mi ≈ 178.3MB)과 만나는 점을 찍는다.
# 1차 근거: coredns/deployment kubernetes/Scaling_CoreDNS.md —
#           "MB required (default settings) = (Pods + Services) / 1000 + 54",
#           "MB required (w/ autopath) = (Pods + Services) / 250 + 56",
#           상수 +54MB = 캐시 30MB + 운영 버퍼 5MB + 기본 프로세스 ~19MB, 실측표 끝 158,200 (154MB),
#           Kubernetes ~1.12 / CoreDNS 1.2.4·1.2.5 무부하 pre-submit 테스트 기반.
# 타입 스펙: type-line — 두 직선의 기울기 차이와 상한선과의 교점이 논지다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER, RULE, BAD, INFO, KR, MONO

W, H = 880, 588
d = D(W, H, "LEARNING COREDNS · 06-03 §4",
      "기본 식은 170MB 에서 116,000개와 만난다",
      "Scaling_CoreDNS.md 추정식은 십진 MB 단위다. 기본 식은 1,000개마다 1MB, autopath 식은 250개마다 1MB 씩 오른다. "
      "Deployment 상한 170Mi(≈178.3MB)를 170MB 선으로 근사 비교하면 기본 식은 116,000개, autopath 는 28,500개에서 만난다.",
      "주황 점이 기본 설정 식과 170MB 선이 만나는 자리입니다")

X0, X1, Y0, Y1 = 110, 830, 428, 140
NMAX, VMAX = 160000, 300


def fx(n):
    return X0 + n * (X1 - X0) / NMAX


def fy(v):
    return Y0 - v * (Y0 - Y1) / VMAX


for v in (0, 100, 200, 300):
    d.line(X0, fy(v), X1, fy(v), RULE, 0.6)
    d.t(X0 - 12, fy(v) + 4, str(v), 12, SOFT, MONO, "end")
for n, lab in ((0, "0"), (40000, "40k"), (80000, "80k"), (120000, "120k"), (160000, "160k")):
    d.t(fx(n), Y0 + 22, lab, 12, SOFT, MONO)
d.t(X0 - 12, Y1 - 16, "MB", 12, SOFT, MONO, "end")
d.t(X1, Y0 + 44, "파드 + 서비스 수", 12, SOFT, KR, "end")

d.line(X0, fy(170), X1, fy(170), BAD, 1.2, "6 4")
# 두 직선(autopath 28.5k · 기본 식 116k) 사이 빈 구간 위에 라벨을 두어 선 교차를 피한다
d.t(fx(76000), fy(170) - 10, "170MB 기준 (limit 170Mi ≈ 178.3MB)", 12, BAD, MONO, "middle")
d.line(X0, fy(70), X1, fy(70), SOFT, 1.0, "3 5")
d.t(X1, fy(70) - 8, "70MB 기준 (request 70Mi)", 12, SOFT, MONO, "end")

d.path(f"M {fx(0)} {fy(54)} L {fx(NMAX)} {fy(NMAX / 1000 + 54)}", INFO, 1.8)
n_top = (VMAX - 56) * 250
d.path(f"M {fx(0)} {fy(56)} L {fx(n_top)} {fy(VMAX)}", MUTED, 1.6, dash="6 4")

d.line(fx(158200), Y0, fx(158200), Y0 + 8, SOFT, 1.0)
d.t(fx(158200), Y0 - 8, "실측표 끝 158,200", 12, SOFT, KR, "end")

d.o.append(f'<circle cx="{fx(16000)}" cy="{fy(70)}" r="5" fill="{INFO}"/>')
d.t(fx(16000) + 10, fy(70) + 20, "예제 · 16,000개 → 70MB", 12, INFO, KR, "start")

d.o.append(f'<circle cx="{fx(28500)}" cy="{fy(170)}" r="5" fill="{MUTED}"/>')
d.t(fx(28500) + 14, fy(170) + 22, "autopath · 28,500개", 12, MUTED, KR, "start")

d.o.append(f'<circle cx="{fx(116000)}" cy="{fy(170)}" r="6" fill="{ACC}"/>')
d.t(fx(116000) + 10, fy(170) + 26, "116,000개 → 170MB", 13, ACC, KR, "start", 600)
d.t(fx(116000) + 10, fy(170) + 46, "기본 식 교점 · 170Mi 근사", 12, MUTED, KR, "start")

d.t(20, 498, "상수 +54MB = 캐시 30 + 버퍼 5 + 기본 프로세스 ~19", 13, MUTED, KR, "start")
d.t(20, 520, "K8s ~1.12 · CoreDNS 1.2.4·1.2.5 무부하 측정 근사 · 실측 필수", 12, SOFT, KR, "start")

d.legend(544, [("기본 설정 식", INFO), ("autopath 식", MUTED), ("상한 기준선", BAD), ("기본 식 교점", ACC)])
d.save("06-03.memory-line.svg")
