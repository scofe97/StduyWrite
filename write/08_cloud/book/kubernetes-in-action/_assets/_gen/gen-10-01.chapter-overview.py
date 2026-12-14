# 10-01 전체 지도 — PV·PVC·StorageClass 에서 CSI attach·mount 까지
# 본문 흐름: 추상화·청구(1절) → 프로비저닝(2·3절) → 마운트·재사용(4절) → 동시 접근 제한(5절) → 삭제·회수(6절) → 드라이버 실행(7절)
# 타입 스펙: type-process.md — 6단계가 위에서 아래로 이어지며, 각 단계는 왼쪽에 단계·역할, 오른쪽에 본문 핵심 용어·제약을 놓는다.
# 모든 좌표는 4의 배수이며, focal 은 드라이버 실행(7절) 단계 1곳이다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, INFO, OK, WARN, MUTED, SOFT, INK, KR, MONO
import ddx

W, H = 920, 748
d = D(W, H, "KUBERNETES IN ACTION · 10-01",
      "지속 스토리지 요청에서 CSI attach·mount 까지",
      "파드가 PVC 로 스토리지를 요구하면 프로비저닝·마운트·동시 접근 제한·삭제 회수·드라이버 실행의 6단계를 거친다.",
      "추상화·청구 → 프로비저닝 → 마운트·재사용 → 동시 접근 제한 → 삭제·회수 → 드라이버 실행")

STAGES = [
    ("1. 추상화·청구  (1절)",
     "개발자 요구(PVC)와 스토리지 실체(PV) 분리",
     "Pod → PVC → StorageClass → PV",
     "persistentVolumeClaim 볼륨 참조",
     INFO, False, "info"),
    ("2. 프로비저닝  (2·3절)",
     "PVC 요청 시 프로비저너가 PV 생성·바인딩",
     "Immediate · WaitForFirstConsumer",
     "동적·정적 프로비저닝 · 기본 클래스",
     OK, False, "ok"),
    ("3. 마운트·재사용  (4절)",
     "파드에 PVC 마운트 · 마지막 파드 삭제 시 detach",
     "persistentVolumeClaim · detach",
     "파드 삭제 뒤에도 PVC·PV 유지",
     OK, False, "ok"),
    ("4. 동시 접근 제한  (5절)",
     "파드·노드 단위 동시 사용과 복제 초기화",
     "RWOP · RWO · RWX · ROX",
     "dataSourceRef 복제 · 쓰기 강제 안 함",
     WARN, False, "warn"),
    ("5. 삭제·회수  (6절)",
     "PVC 삭제 뒤 Released PV 보존 또는 삭제",
     "Retain · Delete",
     "동적 기본 Delete · 수동 기본 Retain",
     WARN, False, "warn"),
    ("6. 드라이버 실행  (7절)",
     "컨트롤러 attach 와 노드 에이전트 mount 분담",
     "ControllerPublishVolume · NodeStage/Publish",
     "attachRequired: true 에서 RWO 검사",
     ACC, True, "acc"),
]

y0, h, gap = 104, 72, 28
for i, (title, sub, terms, note, c, focal, m) in enumerate(STAGES):
    yy = y0 + i * (h + gap)
    ddx.band(d, yy, yy + h, "", x=24, w=872, focal=focal, bar=c)
    d.t(48, yy + 28, title, 14, c, KR, "start", 600)
    d.t(48, yy + 52, sub, 13, MUTED, KR, "start")
    d.t(872, yy + 28, terms, 13, INK, MONO, "end", 600)
    d.t(872, yy + 52, note, 12, c if focal else SOFT, KR, "end")
    if i < len(STAGES) - 1:
        ay1 = yy + h + 4
        ay2 = yy + h + gap - 4
        d.path(f"M 460 {ay1} L 460 {ay2}", c, 1.4, m=m)

d.legend(704, [("추상화·청구", INFO), ("프로비저닝·마운트", OK), ("접근·회수 정책", WARN), ("드라이버 실행", ACC)])
d.save("10-01.chapter-overview.svg")
print("ok")
