# 03-01.cgroup-subsystems — 자원마다 다른 컨트롤러, v2 에서 갈린 운명
# 본문 요구: §3 은 자원 네 종류와 컨트롤러 이름을 목록으로 적고, v1→v2 대응과 CPU 지분·상한(cpu.weight·cpu.max)을 다룬다.
# 타입 스펙: type-dp-security-matrix.md — 행이 자원, 마지막 열이 판정 축(v2 에서 어떻게 됐나)이라 focal_col 로 그 열을 세운다.
import sys
sys.path.insert(0, ".")
import ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER2, KR, MONO

W, H = 1000, 620
X0, GAP, ROW_H, HDR_Y = 32, 12, 84, 140
COLS = [(164, "자원"), (284, "무엇을 정하는가"), (228, "cgroup v1"), (224, "cgroup v2 — 현재 기본")]

ROWS = [
    ([("CPU", "프로세서 시간"),
      ("지분 보장 · 사용량 상한", "v2: cpu.weight · cpu.max"),
      ("cpu + cpuacct", "제한과 계량이 분리"),
      ("cpu", "지분·상한·계량 통합")], INFO),
    ([("Memory", "메모리"),
      ("상한·회수 불가 시 OOM 종료", "v2: memory.max 상한"),
      ("memory", "이름 동일"),
      ("memory", "역할 동일")], OK),
    ([("Disk I/O", "블록 장치"),
      ("블록 I/O 대역폭 분배", "devices 와 역할 분리"),
      ("blkio", "장치 접근은 devices"),
      ("io", "이름 변경")], WARN),
    ([("Network", "나가는 패킷"),
      ("패킷에 표식 부착", "속도 제어는 tc 담당"),
      ("net_cls · net_prio", "표식과 우선순위"),
      ("없음 · eBPF 대체", "v2 컨트롤러 제외")], BAD),
]

d = D(W, H, "CGROUP SUBSYSTEMS · V1 - V2",
      "cgroup 서브시스템 — 자원마다 다른 컨트롤러, v2 에서 갈린 운명",
      "자원 네 종류를 행으로 두고 cgroup v1 컨트롤러와 v2 의 대응을 나란히 놓은 대조표. "
      "CPU 는 지분(cpu.weight)과 상한(cpu.max)을 함께 제어하며, 네트워크 행만 v2 에 대응 컨트롤러가 없다.",
      lead="cgroup 은 자원 종류별로 컨트롤러가 나뉩니다 · v2 로 오며 통합·개명·소멸이 갈렸습니다")

ddx.matrix(d, X0, COLS, ROWS, HDR_Y, row_h=ROW_H, gap=GAP, focal_col=3, sizes=(13, 13))

BOTTOM = HDR_Y + 24 + len(ROWS) * (ROW_H + GAP)
d.legend(BOTTOM + 16, [("통합됨", INFO), ("그대로", OK), ("이름 바뀜", WARN), ("v2 에 없음", BAD)])
d.save("03-01.cgroup-subsystems.svg")
print("ok cgroup-subsystems")
