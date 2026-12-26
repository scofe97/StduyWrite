# 05-02 전체 요약 — 파드 설정(05-01) 우회 뒤 남는 저장소·커널·네트워크 세 경계를 보상 보안 계층으로 보인다.
# 본문 근거: 이 노트 §1 「etcd 암호화로 Secret 지키기」, §2 「런타임 샌드박스로 커널 나누기」, §3 「mTLS 로 파드 사이 통신 지키기」.
# 타입 스펙: type-layers — 저장소·커널·네트워크 세 방어 층이 각자 차단하는 위협과 남는 잔여 위험을 수직 계층으로 쌓아 보인다.
import sys; sys.path.insert(0, ".")
from dd import D, esc, ACC, MUTED, SOFT, INK, PAPER, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO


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


W, H = 880, 516
d = D12(W, H, "CKS STUDY GUIDE · 05-02",
        "데이터와 실행 경계 3층 방어",
        "파드 설정을 우회한 침해에 대비해 1절 etcd 암호화(저장소), 2절 런타임 샌드박스(커널), "
        "3절 mTLS·WireGuard(네트워크) 세 경계 층이 각자 차단하는 위협과 남는 잔여 위험을 보상 계층으로 보인다.",
        "세 경계는 순서가 아니라 서로 다른 층을 독립적으로 메워 잔여 위험을 줄입니다")

LX, LW = 24, 832

# 상단 위협 전제 띠
d.tone(LX, 96, LW, 36, WARN, 6, "12", 1.1)
d.t(W / 2, 119, "침해 전제: 파드 보안 설정(05-01) 우회 뒤 저장소 · 공유 커널 · 파드 통신 노출", 13, WARN, KR, "middle", 600)

layers = [
    ("§1 저장소", "etcd 정지 데이터 암호화", "EncryptionConfiguration · aescbc / kms",
     "etcd 파일·백업 평문 유출", "API 조회 권한 · 호스트 키", INFO),
    ("§2 커널", "런타임 샌드박스 격리", "RuntimeClass · gVisor(runsc) / Kata",
     "공유 커널 syscall 탈출", "저장소 · 네트워크 평문", INFO),
    ("§3 네트워크", "파드 전송 구간 암호화", "Istio mTLS STRICT · CNI WireGuard",
     "도청(mTLS·WG) · 가장(mTLS만)", "같은 노드 평문 · 신원(WG)", INFO),
]

BAND_H = 72
STRIDE = 84
Y0 = 148

for idx, (tag, name, mech, block, escape, c) in enumerate(layers):
    y = Y0 + idx * STRIDE
    d.box(LX, y, LW, BAND_H, PAPER2, INFO + "66", 1.1, 8)

    # 좌측 층 인덱스 태그
    d.tone(LX + 12, y + 20, 96, 32, c, 6, "18", 1.1)
    d.t(LX + 60, y + 41, tag, 12, INK, KR, "middle", 600)

    # 경계 이름과 구현 수단
    d.t(LX + 124, y + 30, name, 14, INK, KR, "start", 600)
    d.t(LX + 124, y + 54, mech, 12, MUTED, MONO, "start")

    # 수직 구분선
    d.line(LX + 416, y + 12, LX + 416, y + BAND_H - 12, RULE, 0.9)
    d.line(LX + 636, y + 12, LX + 636, y + BAND_H - 12, RULE, 0.9)

    # 차단 대상
    d.t(LX + 432, y + 28, "차단 위협", 12, OK, KR, "start", 600)
    d.t(LX + 432, y + 52, block, 12, INK, KR, "start")

    # 남은 한계
    d.t(LX + 652, y + 28, "남은 한계", 12, WARN, KR, "start", 600)
    d.t(LX + 652, y + 52, escape, 12, MUTED, KR, "start")

# 하단 잔여 위험 보완 (단일 focal: ACC, 보완책이 메우는 층 표기)
RES_Y = Y0 + 2 * STRIDE + BAND_H + 16
d.tone(LX, RES_Y, LW, 44, ACC, 6, "14", 1.4)
d.t(LX + 16, RES_Y + 27, "잔여 위험 보완", 13, ACC, KR, "start", 600)
d.t(LX + 132, RES_Y + 27, "§1 외부 KMS v2 · 최소 RBAC  |  §2 노드 스케줄링 제한  |  §3 사이드카 mTLS", 12, INK, KR, "start")

d.legend(468, [("경계 방어 층", INFO), ("차단 위협", OK), ("위협·남은 한계", WARN), ("잔여 위험 보완", ACC)])
d.save("05-02.chapter-overview.svg")
