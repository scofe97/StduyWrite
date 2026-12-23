# 03-02 전체 요약 — 파드의 ServiceAccount 최소 권한·토큰 수명(1절)과 kubeadm 버전 업그레이드(2절)의 자리를 한눈에 보인다.
# 본문 근거: 이 노트 §1 「ServiceAccount 권한」과 §2 「버전 체계와 kubeadm 업그레이드」.
# 타입 스펙: type-architecture — 두 절의 경계(파드 신원·권한 제어 vs 클러스터 버전 유지)를 구획으로 나눠 배치한다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO

W, H = 960, 448
d = D(W, H, "CKS STUDY GUIDE · 03-02",
      "파드 권한과 클러스터 업그레이드 지도",
      "1절은 파드의 ServiceAccount 투사 토큰과 토큰 무효화, kube-apiserver 의 최소 권한 RBAC 검증을 다루고, "
      "2절은 패키지 저장소 전환 뒤 컨트롤 플레인에서 워커 순서로 kubeadm 업그레이드를 진행한다.",
      "1절은 파드의 API 권한과 토큰 수명을 좁히고, 2절은 클러스터 버전을 순서대로 올립니다")


def node(x, y, w, h, title, lines, c=None, tc=INK):
    if c:
        d.tone(x, y, w, h, c, 8, "12", 1.4)
    else:
        d.box(x, y, w, h, PAPER2, RULE, 1.0, 8)
    d.t(x + w / 2, y + 26, title, 14, tc, KR, "middle", 600)
    for j, (txt, fam) in enumerate(lines):
        sz = 13 if fam == KR or any("가" <= ch <= "힣" for ch in txt) else 12
        d.t(x + w / 2, y + 48 + j * 20, txt, sz, MUTED, fam)


# 1절 구획 — ServiceAccount 권한
d.box(20, 92, 920, 144, INFO + "06", INFO + "55", 1.0, 8)
d.t(36, 114, "1. ServiceAccount 권한 · 파드 신원", 13, INFO, KR, "start", 600)

node(36, 128, 176, 92, "토큰 수명·폐기", [("파드·Secret 삭제", KR), ("SA 재생성", KR)], WARN)
node(268, 128, 176, 92, "파드 · SA", [("투사 토큰 마운트", KR), ("자동 마운트 해제", KR)])
node(504, 128, 160, 92, "kube-apiserver", [("토큰 인증", KR), ("인가 판정", KR)], INFO)
node(724, 128, 200, 92, "최소 권한 RBAC", [("ClusterRole·RoleBinding", MONO), ("단일 네임스페이스", KR)], ACC, ACC)

d.arrow([(212, 174), (266, 174)], WARN, "warn", 1.5, "5 4")
d.t(239, 162, "무효화", 13, WARN, KR, "middle", 600)
d.arrow([(444, 174), (502, 174)], INFO, "info", 1.6)
d.t(473, 162, "1 인증", 13, INFO, KR, "middle", 600)
d.arrow([(664, 174), (722, 174)], ACC, "acc", 1.6)
d.t(693, 162, "2 대조", 13, ACC, KR, "middle", 600)

# 2절 구획 — 버전 체계와 kubeadm 업그레이드
d.box(20, 256, 920, 128, OK + "06", OK + "55", 1.0, 8)
d.t(36, 278, "2. 버전 체계와 kubeadm 업그레이드 · 마이너 +1씩", 13, OK, KR, "start", 600)

node(36, 292, 220, 76, "패키지 저장소 전환", [("pkgs.k8s.io v1.37", MONO)], OK)
node(320, 292, 264, 76, "컨트롤 플레인 노드", [("upgrade apply · kubelet", MONO)], OK)
node(656, 292, 268, 76, "워커 노드", [("upgrade node · drain · kubelet", MONO)], OK)

d.arrow([(256, 330), (318, 330)], OK, "ok", 1.6)
d.t(287, 318, "1 준비", 13, OK, KR, "middle", 600)
d.arrow([(584, 330), (654, 330)], OK, "ok", 1.6)
d.t(619, 318, "2 스큐 준수", 13, OK, KR, "middle", 600)

d.legend(404, [("파드 최소 권한", ACC), ("API 인증·검증", INFO), ("수명·무효화", WARN), ("버전 업그레이드", OK)])
d.save("03-02.chapter-overview.svg")
