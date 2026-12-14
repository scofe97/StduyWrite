# 10-01 §5 — Many 가 되려면 스토리지 쪽이 받쳐 줘야 한다
# access mode 는 요구일 뿐이고 실제로 되느냐는 밑바탕 스토리지가 정한다. 그러니 모드 이름이
# 아니라 그것을 가능하게 하는 기전이 그림의 중심이어야 한다.
# 타입 스펙: type-dp-security-matrix.md — 행은 모드 둘, 열은 요구 · 그것을 가능하게 하는 기전 · 실제 예다. 모드 이름이 아니라
#           기전 열이 판정 축이라는 것이 논지다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, OK, MUTED, SOFT, PAPER2, KR, MONO
import ddx

d = D(920, 524, "KUBERNETES IN ACTION · 10-01",
      "RWX·ROX 의 여러 노드 마운트 조건",
      "RWX 는 동시 쓰기를 지원하는 파일 스토리지가 필요하고, ROX 는 dataSourceRef 로 소스 PVC 를 "
      "복제해 초기화한 뒤 여러 노드가 read-only 로 마운트한다.",
      "파일 스토리지 동시 쓰기 · dataSourceRef 복제 초기화")

def row(y0, label, mode, submode, how, examples, c, focal):
    ddx.band(d, y0, y0 + 172, label, x=20, w=880, focal=focal, bar=ACC if focal else None)
    ddx.node(d, 135, y0 + 94, mode, submode, 170, 76, c)
    d.box(280, y0 + 49, 380, 90, PAPER2, c, 1.1, 6)
    d.t(470, y0 + 82, how[0], 13, c, KR, "middle", 600)
    d.t(470, y0 + 108, how[1], 12, MUTED, KR)
    d.path(f"M 225 {y0+94} L 275 {y0+94}", c, 1.4, m="ok" if c is OK else "acc")
    d.box(675, y0 + 49, 215, 90, PAPER2, SOFT, 0.8, 6)
    d.t(782, y0 + 82, examples[0], 12, SOFT, KR)
    d.t(782, y0 + 108, examples[1], 12, SOFT, KR)

row(96, "ReadWriteMany", "RWX", "요구",
    ("파일 스토리지 동시 read/write", "여러 노드 동시 어태치·마운트"),
    ("NFS · GKE Filestore", "동시 쓰기 지원 스토리지 필요"), OK, False)

row(284, "ReadOnlyMany", "ROX", "요구",
    ("dataSourceRef 로 소스 PVC 복제", "초기화된 PV 를 read-only 마운트"),
    ("빈 PV 는 바로 사용 불가", "쓰기 방지는 강제 안 함"), ACC, True)

d.legend(480, [("동시 쓰기", OK), ("읽기 전용 · 복제 초기화", ACC)])
d.save("10-01-rwx-rox-mechanism.svg")
print("ok")
