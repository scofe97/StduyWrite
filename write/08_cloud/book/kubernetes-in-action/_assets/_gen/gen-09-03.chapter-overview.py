# 09-03 개요 — configMap 볼륨의 파일 투영과 갱신 경로
# 본문: 흐름 뼈대 절의 2단계 — 소스 선언(1절) → 마운트 가림·subPath(2절) → 2단 심링크 원자적 갱신(3절)
# 타입 스펙: type-architecture.md — ConfigMap 이 마운트 가림·subPath 와 2단 심링크 갱신을 거쳐 컨테이너 파일시스템으로 투영되는 구조도.
# 연결선은 직각만 쓰며 모든 좌표는 4의 배수다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, INFO, OK, WARN, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO

W, H = 960, 524
d = D(W, H, "KUBERNETES IN ACTION · 09-03",
      "configMap 볼륨의 파일 투영과 갱신 경로",
      "ConfigMap 은 configMap 볼륨으로 마운트된다. 마운트는 기존 파일을 가리고 subPath 가 이를 완화한다. "
      "2단 심링크가 원자적 갱신을 보장한다.",
      "1절 ConfigMap → 마운트 가림·subPath(2절) · 2단 심링크 갱신(3절) → 컨테이너 파일")

# 왼쪽 열: API 소스 1종
d.box(24, 236, 212, 68, PAPER2, INFO, 1.1, 6)
d.t(130, 264, "ConfigMap", 14, INFO, MONO, "middle", 600)
d.t(130, 288, "1절 · 설정 파일", 13, MUTED, KR)
d.path("M 240 270 L 276 270", MUTED, 1.4)

# 수직 버스 → 중앙 두 경로
d.path("M 276 204 L 276 340", MUTED, 1.4)
d.path("M 276 204 L 316 204", MUTED, 1.4, m="ar")
d.path("M 276 340 L 316 340", ACC, 1.4, m="acc")

# 중앙 위: 마운트 가림과 subPath
d.box(324, 148, 260, 112, PAPER2, OK, 1.1, 6)
d.t(454, 178, "마운트 가림과 subPath (2절)", 14, OK, KR, "middle", 600)
d.t(454, 206, "디렉터리 마운트는 기존 파일을 가림", 13, INK, KR)
d.t(454, 234, "subPath · 단일 파일 (갱신 불가)", 13, MUTED, KR)

# 중앙 아래: 2단 심링크 (focal 1곳)
d.o.append(f'<rect x="324" y="284" width="260" height="108" rx="6" '
           f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
d.t(454, 314, "2단 심링크 갱신 (3절)", 14, ACC, KR, "middle", 600)
d.t(454, 342, "..data 전환 · 원자적 갱신", 13, INK, KR)
d.t(454, 370, "subPath 는 체인 밖 · 갱신 끊김", 13, MUTED, KR)

# 중앙 → 오른쪽 수직 버스
d.path("M 588 204 L 624 204 L 624 340 L 588 340", MUTED, 1.4)
d.path("M 624 272 L 664 272", ACC, 1.5, m="acc")

# 오른쪽 열: 컨테이너 파일시스템
d.box(672, 148, 264, 244, PAPER, OK, 1.1, 8)
d.t(804, 180, "컨테이너 파일시스템", 14, OK, KR, "middle", 600)

d.box(692, 204, 224, 72, PAPER2, OK, 1.0, 6)
d.t(804, 232, "투영 파일 · 자동 갱신", 13, OK, KR, "middle", 600)
d.t(804, 258, "kubelet 주기 · 캐시 지연 반영", 12, MUTED, KR)

d.box(692, 296, 224, 76, PAPER2, ACC, 1.1, 6)
d.t(804, 326, "심링크 체인 (3절)", 13, ACC, KR, "middle", 600)
d.t(804, 352, "파일 → ..data → 새 디렉터리", 12, MUTED, KR)

# 하단 요약 바
d.box(24, 420, 912, 36, PAPER2, RULE, 0.9, 6)
d.t(480, 443, "뒤 편 09-04: Secret · Downward API · projected 볼륨 · 권한·fsGroup", 13, MUTED, KR)

d.legend(480, [("API 소스", INFO), ("심링크 갱신", ACC), ("볼륨·컨테이너 투영", OK)])
d.save("09-03.chapter-overview.svg")
print("ok")
