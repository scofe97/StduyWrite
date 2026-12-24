# 03-01.chapter-overview — 네 단계 지도
# 타입 스펙: type-process.md — 단계 머리 + 한 줄 체인. 칸마다 같은 의미 슬롯(절 번호 · 이름 ·
#           한 줄 요약 · 꼬리표)이 같은 자리에 반복된다(semantic-patterns 의 "Stage framework
#           with semantic slots"). 화살표는 데이터가 아니라 읽는 순서를 나른다.
import sys
sys.path.insert(0, ".")
import dd, ddx
from dd import D, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, PAPER2, KR, MONO

W, H = 1000, 520
d = D(W, H, "03-01 · CONTAINER BIRTH",
      "컨테이너를 분해했다가 손으로 다시 조립하는 순서",
      "왜 컨테이너가 필요했는지에서 시작해, 그것을 만드는 커널 프리미티브까지 내려간 뒤 손으로 배선한다.",
      lead="왜 필요했나 → 무엇으로 만드나 → 직접 해 보면 무엇이 남나")
ddx.band(d, 104, 448, "03-01 전체 지도 · 진화에서 배선까지")
ddx.stage_chain(
    d, 316,
    ["§1 진화", "§2 계보", "§3·§4 프리미티브", "§5 맨손 배선"],
    [("스택 수", "1개 → N개", "포트 충돌", None),
     ("계보", "engine · runtime", "OCI 가 묶음", None),
     ("두 축", "cgroup · namespace", "runc 가 만듦", ACC),
     ("손 배선", "netns·veth·br0", "CNI 의 이유", INFO)],
    ["구현·표준", "분해하면", "직접 하면"],
    sizes=(14, 13, 13),
)
d.legend(464, [("이 편의 한가운데", ACC), ("실습·CNI 연결 (§5)", INFO)])
d.save("03-01.chapter-overview.svg")
print("ok 03-01.chapter-overview")
