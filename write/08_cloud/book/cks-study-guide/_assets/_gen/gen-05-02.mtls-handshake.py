# 05-02 §3 — mTLS 는 TLS 에 클라이언트 인증서 확인을 더해 양쪽이 서로의 신원과 개인 키 소유를 확인한다.
# 본문 근거: 이 노트 ## 3. 「mTLS 로 파드 사이 통신 지키기」.
# 검증 근거: 별도 실행 없음. 순서는 책의 mTLS 설명과 같은 책 container-security/11-01 의 TLS 핸드셰이크 도식
#            (서버가 요구하면 클라이언트 인증서 교환이 더해진다)을 따랐고, Istio 의 mTLS 모드는 PeerAuthentication 공식 레퍼런스로 대조.
# 타입 스펙: type-sequence — 두 파드의 사이드카 프록시 사이 메시지가 시간순으로 오가고, 검증이 각 레인에서 일어난다.
import sys; sys.path.insert(0, ".")
from dd import Seq, esc, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO


class Seq12(Seq):
    """공용 dd.py 수정 없이 폭 880 에서 lead·lane·legend 한글을 12px 이상 KR 스택으로 유지한다."""

    def __init__(s, w, h, eyebrow, title, desc, lead=None):
        super().__init__(w, h, eyebrow, title, desc, lead=None)
        if lead:
            s.o.append(f'<text x="12" y="74" font-family="{KR}" font-size="12" fill="{MUTED}">{esc(lead)}</text>')

    def lanes(s, names, y0=100, lane_w=244):
        s.LX = {}
        n = len(names)
        span = (s.w - 48 - 24) - lane_w
        for i, (nm, sub) in enumerate(names):
            x = 24 + lane_w / 2 + (span * i / (n - 1) if n > 1 else 0)
            s.LX[nm] = x
            s.box(x - lane_w / 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            s.t(x, y0 + 21, nm, 13, INK, KR, "middle", 600)
            s.t(x, y0 + 40, sub, 12, MUTED, KR)
        s.lane_top = y0 + 48
        return s.LX

    def legend(s, y, items):
        s.line(12, y, s.w - 48, y, RULE, 0.8)
        s.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 92
        for lab, c in items:
            s.o.append(f'<rect x="{x}" y="{y + 12}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            s.t(x + 22, y + 22, lab, 12, MUTED, KR, "start")
            w = sum(12 if "가" <= ch <= "힣" else 7.5 for ch in lab)
            x += int(w) + 40


W, H = 880, 676
d = Seq12(W, H, "CKS STUDY GUIDE · 05-02 §3",
          "mTLS 로 서로 확인하는 순서",
          "파드 A 의 사이드카가 파드 B 의 사이드카에 연결하면 B 가 자기 인증서·서명을 보내고 A 의 인증서를 요구해 "
          "양쪽이 CA 서명과 개인 키 소유를 서로 검증한 뒤 암호화 통신을 여는 순서를 그린 시퀀스 도식이다.",
          "서비스 메시에서는 파드 옆 사이드카 프록시가 서로의 인증서와 개인 키 소유를 확인합니다")
LX = d.lanes([("파드 A (사이드카)", "클라이언트 · 인증서·개인 키 보유"),
              ("파드 B (사이드카)", "서버 · 인증서·개인 키 보유")], 100, 244)
d.rails(612)
A, B = LX["파드 A (사이드카)"], LX["파드 B (사이드카)"]


def msg(x1, x2, y, label, c=MUTED, mk="ar", dash=None, sub=None):
    dr = 1 if x2 > x1 else -1
    d.path(f"M {x1 + 10 * dr} {y} L {x2 - 12 * dr} {y}", c, 1.5, m=mk, dash=dash)
    d.t((x1 + x2) / 2, y - 10, label, 13, c, KR, "middle", 600)
    if sub:
        d.t((x1 + x2) / 2, y + 20, sub, 12, MUTED, KR)


def check(x, y, label, c=INFO):
    w = 204
    d.o.append(f'<rect x="{x - w / 2}" y="{y - 14}" width="{w}" height="28" rx="4" fill="{PAPER}"/>')
    d.o.append(f'<rect x="{x - w / 2}" y="{y - 14}" width="{w}" height="28" rx="4" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
    d.t(x, y + 5, label, 12, INK, KR, "middle", 600)


msg(A, B, 192, "시작: 1 연결 요청")
msg(B, A, 256, "2 B 인증서 + 서명 전달", MUTED, "ar", "5 4", "TLS 기본 · B 공개키·개인 키 소유 증명")
msg(B, A, 320, "3 A 인증서 요구", ACC, "acc", "5 4", "mTLS 추가 · 클라이언트 인증 요청")
check(A, 384, "4 CA 서명·키 소유 검증")
msg(A, B, 448, "5 A 인증서 + 서명 제출", ACC, "acc", None, "mTLS 추가 · A 공개키·개인 키 소유 증명")
check(B, 512, "6 CA 서명·키 소유 검증")
msg(A, B, 576, "7 암호화 통신 시작", OK, "ok", None, "양쪽 신원 확인 완료")

d.legend(628, [("TLS 기본 단계", MUTED), ("mTLS 추가 인증", ACC), ("CA·키 소유 검증", INFO), ("양방향 확인 완료", OK)])
d.save("05-02.mtls-handshake.svg")
