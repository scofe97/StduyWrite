# 09-03 개요 — ConfigMap 수정이 심링크 체인과 subPath 실파일에 닿는 경로
# 본문: 흐름 뼈대 절의 2단계 — 소스 선언(1절) → 마운트 가림·subPath(2절) → 2단 심링크 원자적 갱신(3절)
# 타입 스펙: type-architecture.md — ConfigMap 이 볼륨 디렉터리(kubelet atomic writer)를 거쳐 컨테이너 경로 두 곳으로 이어지는 구조도. 본문 kind 실측 값(app.conf·타임스탬프 디렉터리·/etc/live·/etc/frozen)을 상자에 그대로 적는다.
# 왼쪽→오른쪽 한 줄 흐름이고 행(R1·R2·R3)을 볼륨 열과 컨테이너 열이 공유한다. 연결선은 수평만 쓰며 모든 좌표는 4의 배수다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, INFO, OK, WARN, MUTED, INK, PAPER, PAPER2, RULE, KR, MONO

W, H = 960, 468
d = D(W, H, "KUBERNETES IN ACTION · 09-03",
      "configMap 볼륨의 파일 투영과 갱신 경로",
      "ConfigMap 을 고치면 ..data 가 새 디렉터리로 전환되고, 심링크를 거치는 /etc/live 만 새 값을 받는다.",
      "ConfigMap 수정 → 새 디렉터리 기록 → ..data 전환(3절) → 일반 마운트는 갱신, subPath(2절)는 옛 값")

BY, BH = 116, 272          # 세 열 공통 상자 위치·높이
R1, R2, R3 = BY + 56, BY + 128, BY + 200   # 행 stride 72
RH = 56                    # 행 높이

# 열 1: ConfigMap (1절)
d.box(24, BY, 200, BH, PAPER, INFO, 1.1, 8)
d.t(124, BY + 28, "ConfigMap · 1절", 14, INFO, KR, "middle", 600)
d.box(40, R2, 168, RH, PAPER2, INFO, 1.0, 6)
d.t(124, R2 + 24, "app.conf", 13, INK, MONO, "middle", 600)
d.t(124, R2 + 44, "before → after 로 수정", 13, MUTED, KR)

# 열 2: 볼륨 디렉터리 (3절)
d.box(288, BY, 304, BH, PAPER, RULE, 1.1, 8)
d.t(440, BY + 28, "볼륨 디렉터리 · 3절", 14, INK, KR, "middle", 600)
# R1: ..data (focal 1곳)
d.o.append(f'<rect x="304" y="{R1}" width="272" height="{RH}" rx="6" '
           f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
d.t(318, R1 + 24, "..data", 13, ACC, MONO, "start", 600)
d.t(318, R1 + 44, "새 디렉터리로 전환", 13, INK, KR, "start")
# R2: 새 디렉터리 (after)
d.box(304, R2, 272, RH, PAPER2, RULE, 1.0, 6)
d.t(318, R2 + 24, "..2026_08_14_17_07_32.2118119027", 12, INK, MONO, "start")
d.t(318, R2 + 44, "after · 새로 쓴 디렉터리", 13, MUTED, KR, "start")
# R3: 옛 디렉터리 (before)
d.box(304, R3, 272, RH, PAPER2, RULE, 1.0, 6)
d.t(318, R3 + 24, "..2026_08_14_17_06_20.3002930748", 12, INK, MONO, "start")
d.t(318, R3 + 44, "before · 옛 디렉터리", 13, MUTED, KR, "start")

# 열 3: 컨테이너 (2절)
d.box(656, BY, 280, BH, PAPER, OK, 1.1, 8)
d.t(796, BY + 28, "컨테이너 파일시스템 · 2절", 14, OK, KR, "middle", 600)
d.tone(672, R1, 248, RH, OK, 6, "14", 1.1)
d.t(686, R1 + 24, "/etc/live/app.conf", 13, INK, MONO, "start", 600)
d.t(686, R1 + 44, "심링크 경유 · after 로 갱신", 13, OK, KR, "start")
d.tone(672, R3, 248, RH, WARN, 6, "14", 1.1)
d.t(686, R3 + 24, "/etc/frozen/app.conf", 13, INK, MONO, "start", 600)
d.t(686, R3 + 44, "subPath 실파일 · before 그대로", 13, WARN, KR, "start")

# 연결선: 모두 수평
d.path(f"M 212 {R2 + 28} L 300 {R2 + 28}", INFO, 1.4, m="info")  # ConfigMap 행 → 새 디렉터리 행
d.path(f"M 584 {R1 + 28} L 668 {R1 + 28}", ACC, 1.5, m="acc")    # ..data → /etc/live
d.path(f"M 584 {R3 + 28} L 668 {R3 + 28}", WARN, 1.4, m="warn")  # 옛 디렉터리 → /etc/frozen

d.legend(BY + BH + 36, [("ConfigMap", INFO), ("..data 전환", ACC),
                         ("갱신됨", OK), ("갱신 안 됨", WARN)])
d.save("09-03.chapter-overview.svg")
print("ok")
