# 06-02 §4 — 기본 Corefile 핵심 11줄(및 1.7.0 제거 이력 upstream)의 역할과 제거 조건.
# 본문 근거: 이 노트 §4 「기본 Corefile 11줄」, 결정 치트시트.
# 원서 근거: 원서 6장 p.18 Example 6-11(Kubernetes Corefile) 및 p.19-21 줄별 해설.
# 현행 근거: 1.7.0 릴리스 노트(upstream 제거), CoreDNS v1.15.0 README(reload SHA512, loadbalance A·AAAA·MX, cache 5초 하한, pods insecure),
#            kubeadm v1.37.2 manifests.go(cache disable).
# 타입 스펙: type-dp-security-matrix — 행×열 격자에서 어느 조합이 되고 안 되는가가 논지다.
#           좌표는 스펙 §2 Layout formulas 를 쓰되 이 저장소 D() 머리글만큼 32 내린다. 색은 다크 스킨 계약.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, BAD, WARN, INFO, KR, MONO

LEFT_PAD, RIGHT_PAD = 20, 28
COMP_COL_W, COMP_ROLE_GAP = 276, 16
ROLE_COL_W, ROLE_COL_GAP = 264, 12
HEADER_H, ROW_H, ROW_STRIDE = 52, 36, 40
HEADER_Y = 104

cols = [("왜 거기 있나", "줄의 사연"), ("지울 수 있는 조건", "없으면 무엇이 깨지나")]
active_lines = [
    ("errors", "오류를 로그로", ("없으면 흔적 없음", "keep"), ("유지 · 추적 필수", "keep")),
    ("health", "kubelet 감시용", ("/health 프로브", "keep"), ("유지 · 프로브용", "keep")),
    ("kubernetes …", "클러스터 존 권한", ("Service·Slice·NS 응답", "keep"), ("유지 · 본체", "keep")),
    ("pods insecure", "kube-dns 하위 호환", ("명세 외 파드 IP 호환", "compat"), ("미사용 확인 후 제거", "drop")),
    ("fallthrough …", "모르는 PTR 넘김", ("CIDR 누락 안전장치", "keep"), ("CIDR 전부 적을 때", "cond")),
    ("prometheus :9153", "메트릭 노출", (":9153 이면 모든 주소", "keep"), ("메트릭 안 볼 때", "cond")),
    ("forward . …", "나머지를 상류로", ("미처리 질의 전달", "keep"), ("외부·미열거 PTR 없을 때", "cond")),
    ("cache 30", "응답을 메모리에", ("외부용 · 내부 실익 작음", "focal"), ("조건부 · kubeadm disable", "cond")),
    ("loop", "질의 루프 탐지", ("간헐 실패 방지", "keep"), ("유지 · 루프 방어", "keep")),
    ("reload", "설정 자동 반영", ("SHA512 체크섬 확인", "keep"), ("유지 · 문법 오류 주의", "keep")),
    ("loadbalance", "A·AAAA·MX 섞음", ("첫 IP 편중 방지", "keep"), ("헤드리스·외부 다중 응답 없음", "cond")),
]
legacy_line = ("upstream", "1.7.0 제거 이력", ("기본화 후 옵션 삭제", "drop"), ("반드시 제거 · 기동 오류", "drop"))

n_cols, n_rows = len(cols), len(active_lines)
W = LEFT_PAD + COMP_COL_W + COMP_ROLE_GAP + n_cols * ROLE_COL_W + (n_cols - 1) * ROLE_COL_GAP + RIGHT_PAD


def row_y(k):
    return 172 + k * ROW_STRIDE


def col_x(j):
    return LEFT_PAD + COMP_COL_W + COMP_ROLE_GAP + j * (ROLE_COL_W + ROLE_COL_GAP)


SEP_Y = row_y(n_rows - 1) + ROW_H + 14
LEGACY_Y = SEP_Y + 26
LEGEND_Y = LEGACY_Y + ROW_H + 20
H = LEGEND_Y + 44

d = D(W, H, "LEARNING COREDNS · 06-02 §4",
      "기본 Corefile 11줄과 지울 수 있는 조건",
      "위 11행이 현행 기본 Corefile 의 핵심 지시어이고, 점선 아래 1행은 1.7.0 에서 제거된 과거 옵션이다. "
      "지울 수 있는 줄과 지우면 안 되는 줄이 사연에 따라 갈린다.",
      "주황 행은 외부 질의에만 효과가 크고 kubeadm 이 클러스터 도메인을 제외하는 자리입니다")

d.box(LEFT_PAD, HEADER_Y, COMP_COL_W, HEADER_H, PAPER2, RULE, 0.8, 6)
d.t(LEFT_PAD + COMP_COL_W / 2, HEADER_Y + 24, "Corefile 의 줄", 12, INK, KR, "middle", 600)
d.t(LEFT_PAD + COMP_COL_W / 2, HEADER_Y + 42, "행마다 지시어 하나", 12, MUTED)
for j, (nm, sub) in enumerate(cols):
    x = col_x(j)
    d.box(x, HEADER_Y, ROLE_COL_W, HEADER_H, PAPER2, RULE, 1.4, 6)
    d.t(x + ROLE_COL_W / 2, HEADER_Y + 22, nm, 13, INK, KR, "middle", 600)
    d.t(x + ROLE_COL_W / 2, HEADER_Y + 40, sub, 12, SOFT, KR)

STYLE = {"keep": (OK, "16"), "cond": (WARN, "16"), "drop": (BAD, "16"),
         "compat": (INFO, "16"), "focal": (ACC, "14")}


def draw_row(y, nm, hint, c1, c2, focal=False):
    if focal:
        d.tone(LEFT_PAD, y, COMP_COL_W, ROW_H, ACC, 4, "12", 1.4)
    else:
        d.box(LEFT_PAD, y, COMP_COL_W, ROW_H, PAPER2, RULE, 0.8, 4)
    d.t(LEFT_PAD + 12, y + 23, nm, 12, ACC if focal else INK, MONO, "start", 600)
    d.t(LEFT_PAD + COMP_COL_W - 12, y + 23, hint, 12, MUTED, KR, "end")
    for j, (val, lvl) in enumerate((c1, c2)):
        x = col_x(j)
        col, op = STYLE[lvl]
        d.o.append(f'<rect x="{x}" y="{y}" width="{ROLE_COL_W}" height="{ROW_H}" rx="4" '
                   f'fill="{col}{op}" stroke="{col}" stroke-opacity="0.55" stroke-width="0.9"/>')
        d.t(x + ROLE_COL_W / 2, y + 23, val, 12, col, KR)


for k, (nm, hint, c1, c2) in enumerate(active_lines):
    draw_row(row_y(k), nm, hint, c1, c2, focal=(nm == "cache 30"))

d.line(LEFT_PAD, SEP_Y, W - RIGHT_PAD, SEP_Y, RULE, 0.9, dash="4 4")
d.t(LEFT_PAD, SEP_Y + 18, "과거 옵션 (1.7.0 제거)", 12, SOFT, KR, "start", 600)
draw_row(LEGACY_Y, *legacy_line, focal=False)

d.legend(LEGEND_Y, [("유지", OK), ("조건부", WARN), ("제거", BAD), ("하위 호환", INFO), ("개선 대상", ACC)])
d.save("06-02.corefile-lines.svg")
