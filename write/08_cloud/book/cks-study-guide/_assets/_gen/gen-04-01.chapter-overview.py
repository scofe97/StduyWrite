# 04-01 전체 요약 — 노드를 굳히는 일은 공격 표면을 줄이는 네 층(1~4절)으로 나뉜다.
# 본문 근거: 이 노트 「학습 목표」와 §1~§4 본문.
# 검증 근거: ubuntu:24.04 컨테이너와 kind v1.35.0 노드에서 systemctl · apt purge · usermod · chown · chmod · ss · ufw ·
#            apparmor_parser · seccomp Localhost 프로파일을 실행해 동작을 확인했다.
# 타입 스펙: type-layers — 네 층마다 줄이는 대상과 쓰는 도구를 나란히 두고, 층 사이 화살표는 1~4절 방어 순서를 뜻한다.
import sys; sys.path.insert(0, ".")
from dd import D, esc, ACC, MUTED, SOFT, INK, PAPER2, RULE, OK, WARN, BAD, INFO, KR, MONO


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


W, H = 880, 356
d = D12(W, H, "CKS STUDY GUIDE · 04-01 OVERVIEW",
        "노드를 굳히는 네 층",
        "패키지와 서비스(1절), 계정과 권한(2절), 포트와 방화벽(3절), 커널 도구(4절)의 네 층이 각각 무엇을 줄이고 "
        "어떤 도구를 쓰는지 작업 순서(1절에서 4절)대로 나란히 보인 도식이다.",
        "1~3층에서 호스트 노출을 줄이고 4층 커널 도구로 침해 뒤 피해를 좁힙니다")

d.t(12, 98, "작업 순서 (1절 → 4절)", 12, MUTED, KR, "start", 600)

BW, BH, GAP, X0, Y0 = 196, 176, 24, 12, 112
layers = [
    ("1 패키지·서비스", "쓰지 않는 프로그램", "systemctl", "apt purge", INFO),
    ("2 계정·권한", "불필요한 로그인·쓰기", "usermod · chown", "chmod", INFO),
    ("3 포트·방화벽", "외부 노출 포트", "ss · lsof", "ufw", INFO),
    ("4 커널 도구", "침해 뒤 커널 행위", "AppArmor · seccomp", "sysctl", ACC),
]
for i, (name, target, c1, c2, c) in enumerate(layers):
    x = X0 + i * (BW + GAP)
    d.tone(x, Y0, BW, BH, c, 6, "14", 1.4 if c == ACC else 1.1)
    d.t(x + BW / 2, Y0 + 30, name, 14, ACC if c == ACC else INK, KR, "middle", 600)
    d.line(x + 14, Y0 + 44, x + BW - 14, Y0 + 44, RULE, 0.8)
    d.t(x + 14, Y0 + 68, "줄이는 대상", 12, MUTED, KR, "start")
    d.t(x + 14, Y0 + 90, target, 12, INK, KR, "start")
    d.t(x + 14, Y0 + 120, "쓰는 도구", 12, MUTED, KR, "start")
    d.t(x + 14, Y0 + 142, c1, 12, INK, MONO, "start")
    d.t(x + 14, Y0 + 162, c2, 12, INK, MONO, "start")
    if i < 3:
        d.path(f"M {x + BW + 2} {Y0 + 88} L {x + BW + GAP - 2} {Y0 + 88}", MUTED, 1.4, m="ar")

d.legend(308, [("호스트 공격 표면 축소", INFO), ("커널 마지막 방어선", ACC)])
d.save("04-01.chapter-overview.svg")
