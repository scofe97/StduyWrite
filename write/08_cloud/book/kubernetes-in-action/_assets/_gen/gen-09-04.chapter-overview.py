# 09-04 개요 — 시크릿·메타데이터의 볼륨 투영·권한·통합 경로
# 본문: 흐름 뼈대 절의 3단계 — 소스 선언(1·3절) → 권한·fsGroup(2절) → projected 통합(4절)
# 타입 스펙: type-architecture.md — 3종 API 소스(ConfigMap 은 09-03 편)가 개별 볼륨 또는 projected 볼륨을 거쳐 컨테이너 파일시스템으로 투영되는 구조도.
# 연결선은 직각만 쓰며 모든 좌표는 4의 배수다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, INFO, OK, WARN, MUTED, SOFT, INK, PAPER, PAPER2, RULE, KR, MONO

W, H = 960, 524
d = D(W, H, "KUBERNETES IN ACTION · 09-04",
      "시크릿·메타데이터의 볼륨 투영·권한·통합 경로",
      "세 소스는 개별 볼륨이나 projected 볼륨으로 마운트된다. "
      "fsGroup 이 제한된 파일의 그룹 소유권을 맞춘다.",
      "1·3절 소스 → 개별(1·3절)·projected(4절) 분기 → 2절 권한")

# 왼쪽 열: API 소스 3종
SOURCES = [
    ("ConfigMap", "09-03 · 설정 파일", 148),
    ("Secret", "1절 · 인증서·키 (tmpfs)", 236),
    ("Downward API", "3절 · 파드 메타데이터", 324),
]
for title, sub, y in SOURCES:
    d.box(24, y, 212, 68, PAPER2, INFO, 1.1, 6)
    d.t(130, y + 28, title, 14, INFO, MONO, "middle", 600)
    d.t(130, y + 52, sub, 13, MUTED, KR)
    cy = y + 34
    d.path(f"M 240 {cy} L 276 {cy}", MUTED, 1.4)

# 수직 버스 → 중앙 두 경로
d.path("M 276 182 L 276 358", MUTED, 1.4)
d.path("M 276 204 L 316 204", MUTED, 1.4, m="ar")
d.path("M 276 340 L 316 340", ACC, 1.4, m="acc")

# 중앙 위: 개별 볼륨 마운트
d.box(324, 148, 260, 112, PAPER2, OK, 1.1, 6)
d.t(454, 178, "개별 볼륨 마운트 (1·3절)", 14, OK, KR, "middle", 600)
d.t(454, 206, "secret 볼륨 · tmpfs 저장", 13, INK, KR)
d.t(454, 234, "downwardAPI 볼륨 · 파일 투영", 13, MUTED, KR)

# 중앙 아래: projected 볼륨 (focal 1곳)
d.o.append(f'<rect x="324" y="284" width="260" height="108" rx="6" '
           f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
d.t(454, 314, "projected 볼륨 (4절)", 14, ACC, KR, "middle", 600)
d.t(454, 342, "여러 소스 → 한 디렉터리", 13, INK, KR)
d.t(454, 370, "갱신 유지 · kube-api-access", 13, MUTED, KR)

# 중앙 → 오른쪽 수직 버스
d.path("M 588 204 L 624 204 L 624 340 L 588 340", MUTED, 1.4)
d.path("M 624 272 L 664 272", ACC, 1.5, m="acc")

# 오른쪽 열: 컨테이너 파일시스템
d.box(672, 148, 264, 244, PAPER, OK, 1.1, 8)
d.t(804, 180, "컨테이너 파일시스템", 14, OK, KR, "middle", 600)

d.box(692, 204, 224, 72, PAPER2, OK, 1.0, 6)
d.t(804, 232, "투영 파일 · 자동 갱신", 13, OK, KR, "middle", 600)
d.t(804, 258, "kubelet 주기 · 캐시 지연 반영", 12, MUTED, KR)

d.box(692, 296, 224, 76, PAPER2, WARN, 1.1, 6)
d.t(804, 326, "권한 · 그룹 소유권 (2절)", 13, WARN, KR, "middle", 600)
d.t(804, 352, "defaultMode · fsGroup", 12, MUTED, MONO)

# 하단 요약 바
d.box(24, 420, 912, 36, PAPER2, RULE, 0.9, 6)
d.t(480, 443, "5절 (흐름 밖): persistentVolumeClaim · ephemeral · csi — 다음 장 지속 스토리지", 13, MUTED, KR)

d.legend(480, [("API 소스", INFO), ("projected 통합", ACC), ("볼륨·컨테이너 투영", OK), ("권한·fsGroup", WARN)])
d.save("09-04.chapter-overview.svg")
print("ok")
