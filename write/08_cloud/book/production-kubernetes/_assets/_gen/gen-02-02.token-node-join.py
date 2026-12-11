# 02-02 §1 「부트스트랩 유틸리티와 토큰 기반 노드 조인」 — 부트스트랩 토큰이 kubelet 인증서가 되기까지.
# 책(2장 What to Install)은 "kubeadm 이 부트스트랩 토큰을 만들고, 이 토큰이 승인된 머신만 클러스터에 붙게 한다" 까지만 적는다.
# 아래 단계와 값은 kubeadm join 공식 문서(v1.34 reference/setup-tools/kubeadm/kubeadm-join)와
# kubelet TLS bootstrapping 문서(reference/access-authn-authz/kubelet-tls-bootstrapping) 기준이다.
#   - 토큰 abcdef.1234567890abcdef · CA 해시 sha256:1234..cdef 는 kubeadm-join 문서의 예시 값이다.
#   - signerName kubernetes.io/kube-apiserver-client-kubelet 은 TLS bootstrapping 문서의 CSR 필드 값이다.
#   - 요청자 system:bootstrap:<토큰 ID> 는 kubeadm-join 문서의 `kubectl get csr` 출력 형식이다(토큰 ID = 토큰 앞 6자).
#   - kubelet.conf(부트스트랩 중에는 bootstrap-kubelet.conf)는 kubeadm implementation-details 문서의 이름이다.
# 방향: 화살표는 요청·응답의 방향이다(시간은 위에서 아래). 응답은 점선, 호출은 실선.
# 타입 스펙: type-sequence
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dd import (Seq, KR, MONO, INK, MUTED, SOFT, RULE, PAPER2, OK, INFO, ACC)


def fam(txt):
    return KR if any('가' <= ch <= '힣' for ch in str(txt)) else MONO


def est(txt, size=11):
    return sum(size * 1.0 if '가' <= ch <= '힣' else size * 0.62 for ch in str(txt))


class KSeq(Seq):
    """Seq 는 한글을 mono 로 내보내므로 라벨마다 글꼴을 갈라 쓴다. 본체 좌표 규칙은 그대로다."""

    def lanes4(s, names, xs, y0=104, lane_w=196):
        s.LX = {}
        for (nm, sub), x in zip(names, xs):
            s.LX[nm] = x
            s.box(x - lane_w / 2, y0, lane_w, 44, PAPER2, RULE, 1.0)
            s.t(x, y0 + 20, nm, 12, INK, KR, "middle", 600)
            s.t(x, y0 + 37, sub, 11, MUTED, fam(sub))
        s.lane_top = y0 + 44
        return s.LX

    def msg(s, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None):
        x1, x2 = s.LX[a], s.LX[b]
        d = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 10 * d} {y} L {x2 - 12 * d} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) / 2
        s.t(mx, y - 9, label, 11, c, fam(label), "middle", 600)
        if sub:
            s.t(mx, y + 17, sub, 11, MUTED, KR)

    def selfmsg(s, a, label, y, c=MUTED, sub=None):
        x = s.LX[a]
        s.path(f"M {x + 10} {y - 10} L {x + 58} {y - 10} L {x + 58} {y + 10} L {x + 13} {y + 10}", c, 1.4, m="ar")
        s.t(x + 68, y - 4, label, 11, c, fam(label), "start", 600)
        if sub:
            s.t(x + 68, y + 13, sub, 11, MUTED, KR, "start")

    def chip(s, a, txt, y, c):
        x = s.LX[a]
        w = est(txt) + 18
        s.o.append(f'<rect x="{x - w / 2}" y="{y - 10}" width="{w}" height="20" rx="4" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
        s.t(x, y + 4, txt, 11, c, fam(txt))


W, H = 1000, 732
s = KSeq(W, H, "TOKEN JOIN · 02-02",
         "부트스트랩 토큰으로 노드가 kubelet 인증서를 받는 순서",
         "새 노드가 부트스트랩 토큰으로 클러스터 정보를 확인하고 CSR 을 내면, 컨트롤러가 승인·서명해 "
         "kubelet 클라이언트 인증서가 돌아온다.",
         lead="토큰으로 확인 → CSR 제출 → 승인·서명 → 인증서 발급")

N, A, C = "새 노드", "API 서버", "컨트롤러 매니저"
s.lanes4([(N, "kubeadm · kubelet"), (A, "kube-apiserver"), (C, "kube-controller-manager")],
         [122, 512, 878], y0=104, lane_w=196)
s.rails(664)

s.msg(N, A, "kubeadm join 1.2.3.4:6443 --token abcdef.…", 196, c=INFO, sub="--discovery-token-ca-cert-hash sha256:1234..cdef")
s.t((s.LX[N] + s.LX[A]) / 2, 230, "토큰과 CA 해시를 넘겨 클러스터 정보 조회", 11, MUTED, KR, "middle")
s.msg(A, N, "클러스터 정보 + CA 인증서", 268, c=OK, dash="5 4", sub="받은 CA 가 명령의 해시와 같은지 확인")
s.msg(N, A, "CSR 제출", 340, c=INFO, sub="signerName: kubernetes.io/kube-apiserver-client-kubelet")
s.chip(A, "Pending · 요청자 system:bootstrap:abcdef", 388, INFO)
s.msg(C, A, "CSR 승인 · 서명", 452, c=MUTED, sub="kubeadm 이 자동 승인으로 설정")
s.chip(A, "Approved, Issued", 500, OK)
s.msg(A, N, "서명된 kubelet 클라이언트 인증서", 564, c=ACC, mk="acc", dash="5 4", sub="이후 이 인증서로 API 서버에 접속")
s.selfmsg(N, "kubelet.conf", 636, c=MUTED, sub="bootstrap-kubelet.conf 에서 전환")

s.legend(670, [("노드의 요청", INFO), ("API 서버의 응답", OK), ("컨트롤러의 승인", MUTED), ("발급된 인증서", ACC)])
s.save("02-02.token-node-join.svg")
print("ok 02-02.token-node-join")
