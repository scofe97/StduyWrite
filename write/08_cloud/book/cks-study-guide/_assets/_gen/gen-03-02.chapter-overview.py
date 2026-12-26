# 03-02 전체 요약 — 파드의 ServiceAccount 최소 권한·토큰 수명(1절)과 kubeadm 버전 업그레이드(2절)의 자리를 한눈에 보인다.
# 본문 근거: 이 노트 §1 「ServiceAccount 권한」과 §2 「버전 체계와 kubeadm 업그레이드」.
# 타입 스펙: type-architecture — 두 절의 경계(파드 신원·권한 제어 vs 클러스터 버전 유지)를 구획으로 나눠 배치한다.
import sys; sys.path.insert(0, ".")
from dd import D, esc, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO


class D12(D):
    """공용 dd.py 수정 없이 폭 920 이하에서 lead·legend 한글을 12px 이상으로 유지한다."""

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
            x += int(w) + 52


W, H = 920, 540
d = D12(W, H, "CKS STUDY GUIDE · 03-02",
        "파드 권한과 클러스터 업그레이드 지도",
        "1절은 파드와 ServiceAccount 의 투사 마운트 또는 해제에서 시작해 kube-apiserver 의 토큰 인증과 최소 권한 RBAC 대조, "
        "토큰 수명·무효화를 다루고, 2절은 패키지 저장소 전환 뒤 컨트롤 플레인에서 워커 순서로 버전 차이를 지켜 kubeadm 업그레이드를 진행한다.",
        "1절은 파드의 API 권한과 토큰 수명을 좁히고, 2절은 클러스터 버전을 순서대로 올립니다")


def node(x, y, w, h, title, lines, c=None, tc=INK):
    if c:
        d.tone(x, y, w, h, c, 8, "12", 1.4)
    else:
        d.box(x, y, w, h, PAPER2, RULE, 1.0, 8)
    d.t(x + w / 2, y + 26, title, 14, tc, KR, "middle", 600)
    for j, (txt, fam) in enumerate(lines):
        sz = 13 if fam == KR or any("가" <= ch <= "힣" for ch in txt) else 12
        d.t(x + w / 2, y + 50 + j * 20, txt, sz, MUTED, fam)


# 1절 구획 — ServiceAccount 권한
d.box(20, 92, 880, 244, INFO + "06", INFO + "55", 1.0, 8)
d.t(36, 114, "1. ServiceAccount 권한 · 파드 신원", 13, INFO, KR, "start", 600)

node(36, 128, 244, 84, "시작: 파드 · SA", [("투사 마운트 또는 해제", KR)])
node(344, 128, 200, 84, "kube-apiserver", [("토큰 인증 · 인가 판정", KR)], INFO)
node(612, 128, 272, 84, "최소 권한 RBAC", [("ClusterRole·RoleBinding", MONO), ("단일 네임스페이스", KR)], ACC, ACC)
node(36, 252, 244, 68, "토큰 수명·폐기", [("파드·Secret 삭제 · SA 재생성", KR)], WARN)

d.arrow([(280, 170), (342, 170)], INFO, "info", 1.6)
d.t(312, 158, "1 인증", 13, INFO, KR, "middle", 600)
d.arrow([(544, 170), (610, 170)], ACC, "acc", 1.6)
d.t(578, 158, "2 대조", 13, ACC, KR, "middle", 600)
d.arrow([(156, 252), (156, 214)], WARN, "warn", 1.5, "5 4")
d.t(172, 236, "무효화", 13, WARN, KR, "start", 600)

# 2절 구획 — 버전 체계와 kubeadm 업그레이드
d.box(20, 356, 880, 124, OK + "06", OK + "55", 1.0, 8)
d.t(36, 378, "2. 버전 체계와 kubeadm 업그레이드 · 마이너 +1씩", 13, OK, KR, "start", 600)

node(36, 392, 216, 72, "시작: 패키지 저장소 전환", [("pkgs.k8s.io v1.37", MONO)], OK)
node(316, 392, 216, 72, "컨트롤 플레인 노드", [("upgrade apply · kubelet", MONO)], OK)
node(644, 392, 240, 72, "워커 노드", [("upgrade node · drain · kubelet", MONO)], OK)

d.arrow([(252, 428), (314, 428)], OK, "ok", 1.6)
d.t(284, 416, "1 준비", 13, OK, KR, "middle", 600)
d.arrow([(532, 428), (642, 428)], OK, "ok", 1.6)
d.t(588, 416, "2 버전 차 준수", 13, OK, KR, "middle", 600)

d.legend(496, [("파드 최소 권한", ACC), ("API 인증·검증", INFO), ("수명·무효화", WARN), ("버전 업그레이드", OK)])
d.save("03-02.chapter-overview.svg")
