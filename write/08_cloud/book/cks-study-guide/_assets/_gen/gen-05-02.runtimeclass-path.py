# 05-02 §2 — 파드의 runtimeClassName 을 API 서버가 검증하고, 배치된 노드의 kubelet 이 handler 를 CRI 로 넘겨 gVisor 격리 경계를 연다.
# 본문 근거: 이 노트 ## 2. 「런타임 샌드박스로 커널 나누기」.
# 검증 근거: kind v1.35.0 에서 RuntimeClass(handler: runsc)와 runtimeClassName 을 쓴 파드 매니페스트가 서버 dry-run 을 통과.
#            runsc 가 설정되지 않은 노드에서는 파드가 FailedCreatePodSandBox 이벤트
#            (no runtime for "runsc" is configured)로 멈추는 것을 확인. gVisor 자체는 이 기기에서 돌리지 못해 공식 문서로 대조.
# 공식 근거: kubernetes.io 「Runtime Class」, gvisor.dev 「Containerd Quick Start」.
# 타입 스펙: type-swimlane — 클러스터 API 레인과 워커 노드(기동·실행 격리) 레인으로 나눈다.
import sys; sys.path.insert(0, ".")
from dd import D, esc, ACC, MUTED, SOFT, INK, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO


class D12(D):
    """공용 dd.py 수정 없이 폭 880 에서 lead·legend 한글을 12px 이상으로 유지한다."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            w = sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += int(w) + 48


W, H = 880, 616
d = D12(W, H, "CKS STUDY GUIDE · 05-02 §2",
        "파드에서 gVisor 샌드박스까지",
        "API 서버가 파드의 runtimeClassName 으로 RuntimeClass 존재를 확인하고, 배치된 워커 노드의 kubelet 이 "
        "handler 를 읽어 containerd 에 넘기면 gVisor 가 컨테이너의 시스템 콜을 가로채 제한된 호출만 호스트 커널로 보내는 흐름을 그린 도식이다.",
        "API 서버는 클래스 존재를 검증하고, 노드 kubelet 이 handler 를 CRI 로 넘겨 gVisor 격리 경계를 엽니다")

BW, BH, GAP, X0 = 192, 72, 124, 28
PITCH = BW + GAP
LANE_X, LANE_W = 12, 856
API_Y, API_H = 96, 124
NODE_Y, NODE_H = 280, 272


def col(i):
    return X0 + i * PITCH


def lane(y, h, name, c=SOFT):
    d.o.append(f'<rect x="{LANE_X}" y="{y}" width="{LANE_W}" height="{h}" rx="8" fill="{c}0A" stroke="{c}" stroke-width="0.9"/>')
    d.t(LANE_X + 12, y + 22, name, 12, MUTED, KR, "start", 600)


def box(i, by, title, sub, c, mono=True):
    x = col(i)
    d.tone(x, by, BW, BH, c, 6, "14", 1.4 if c == ACC else 1.1)
    d.t(x + BW / 2, by + 28, title, 13, INK, KR, "middle", 600)
    d.t(x + BW / 2, by + 54, sub, 11 if mono else 12, MUTED, MONO if mono else KR)


def right(i, by, label, c=MUTED, mk="ar", sw=1.4):
    my = by + BH / 2
    x1, x2 = col(i) + BW + 2, col(i + 1) - 2
    d.path(f"M {x1} {my} L {x2} {my}", c, sw, m=mk)
    d.t((x1 + x2) / 2, my - 10, label, 12, INK if c == MUTED else c, KR, "middle", 600)


# 1. 클러스터 API 레인
lane(API_Y, API_H, "클러스터 API · 시작: kubectl apply -f pod.yaml")
API_BY = API_Y + 40
box(0, API_BY, "파드", "runtimeClassName: gvisor", INFO)
box(1, API_BY, "RuntimeClass", "handler: runsc", INFO)
right(0, API_BY, "1 존재 확인")

# 2. 워커 노드 레인 (상단 기동 행 + 하단 실행 중 syscall 경계 행)
lane(NODE_Y, NODE_H, "워커 노드 · 파드 기동과 실행 중 syscall 경계")
BOOT_BY = NODE_Y + 40
RUN_BY = NODE_Y + 184

# 레인 넘기기: RuntimeClass(Col 1) → kubelet(Col 1) 직하강 (레인 제목과 비겹침)
cx1, cx2 = col(1) + BW / 2, col(2) + BW / 2
d.path(f"M {cx1} {API_BY + BH + 2} L {cx1} {BOOT_BY - 2}", MUTED, 1.4, m="ar")
d.t(cx1 + 14, (API_Y + API_H + NODE_Y) / 2 + 4, "2 배치된 노드의 kubelet 이 handler 조회", 12, MUTED, KR, "start", 600)

box(1, BOOT_BY, "kubelet", "handler 를 CRI 로 전달", SOFT, False)
box(2, BOOT_BY, "containerd", "runtimes.runsc", SOFT)
right(1, BOOT_BY, "3 CRI 호출")

# containerd(Col 2) → gVisor(Col 1) 직각 기동 연결
MID_Y = BOOT_BY + BH + 40
d.path(f"M {cx2} {BOOT_BY + BH + 2} L {cx2} {MID_Y} L {cx1} {MID_Y} L {cx1} {RUN_BY - 2}", MUTED, 1.4, m="ar")
d.t((cx1 + cx2) / 2, MID_Y - 10, "4 runsc 로 샌드박스·컨테이너 기동", 12, MUTED, KR, "middle", 600)

# 실행 중 syscall 경계 행
box(0, RUN_BY, "컨테이너", "애플리케이션 프로세스", INFO, False)
box(1, RUN_BY, "gVisor (runsc)", "사용자 공간 대리 커널", ACC, False)
box(2, RUN_BY, "호스트 커널", "컨테이너 직접 호출 차단", SOFT, False)
right(0, RUN_BY, "5 syscall 가로챔")
right(1, RUN_BY, "6 제한된 syscall", ACC, "acc", 1.8)

d.legend(568, [("파드·API 오브젝트", INFO), ("노드 런타임·커널", SOFT), ("gVisor 격리 경계", ACC)])
d.save("05-02.runtimeclass-path.svg")
