#!/usr/bin/env python3
# 타입 스펙: type-sequence
# 해결 B(keepalived + VRRP) 장애 감지, VIP 승격 전환, 그리고 VRRP 차단 시 스플릿 브레인 분기
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from dd import Seq, PAPER, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, WARN, BAD, INFO, MONO, KR


def has_kr(txt):
    return any('가' <= ch <= '힣' for ch in str(txt))


def text_w(txt, size):
    return sum(size if '가' <= ch <= '힣' else size * 0.62 for ch in str(txt))


class KrSeq(Seq):
    """Seq 서브클래스: 한글은 KR 13px, 기술 토큰은 MONO 12px 로 분리해 dd.py 수정 없이 계약 준수."""

    def lanes13(self, names, y0=98, lane_w=192):
        self.LX = {}
        n = len(names)
        span = (self.w - 48 - 24) - lane_w
        for i, (nm, sub) in enumerate(names):
            x = 24 + lane_w / 2 + (span * i / (n - 1) if n > 1 else 0)
            self.LX[nm] = x
            self.box(x - lane_w / 2, y0, lane_w, 48, PAPER2, RULE, 1.0)
            self.t(x, y0 + 21, nm, 13, INK, KR if has_kr(nm) else MONO, "middle", 600)
            self.t(x, y0 + 40, sub, 13 if has_kr(sub) else 12, MUTED, KR if has_kr(sub) else MONO)
        self.lane_top = y0 + 48
        return self.LX

    def msg13(self, a, b, label, y, c=MUTED, mk="ar", dash=None, lx=None):
        x1, x2 = self.LX[a], self.LX[b]
        d_dir = 1 if x2 > x1 else -1
        self.path(f"M {x1 + 10 * d_dir} {y} L {x2 - 12 * d_dir} {y}", c, 1.6, m=mk, dash=dash)
        mx = lx if lx is not None else (x1 + x2) / 2
        sz = 13 if has_kr(label) else 12
        w = text_w(label, sz) + 12
        self.o.append(f'<rect x="{mx - w / 2:.1f}" y="{y - 23}" width="{w:.1f}" height="18" rx="2" fill="{PAPER}"/>')
        self.t(mx, y - 9, label, sz, c, KR if has_kr(label) else MONO, "middle", 600)

    def state13(self, a, txt, y, c):
        x = self.LX[a]
        sz = 13 if has_kr(txt) else 12
        w = text_w(txt, sz) + 20
        self.o.append(f'<rect x="{x - w / 2:.1f}" y="{y - 12}" width="{w:.1f}" height="24" rx="9" '
                      f'fill="{PAPER}" stroke="{c}" stroke-width="1.1"/>')
        self.t(x, y + 5, txt, sz, c, KR if has_kr(txt) else MONO, "middle", 600)

    def legend13(self, y, items):
        self.line(12, y, self.w - 48, y, RULE, 0.8)
        self.t(12, y + 22, "LEGEND", 8, SOFT, MONO, "start")
        x = 96
        for lab, c in items:
            self.o.append(f'<rect x="{x}" y="{y + 11}" width="14" height="12" rx="2" fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
            self.t(x + 22, y + 22, lab, 13, MUTED, KR, "start")
            x += 44 + int(text_w(lab, 13))


s = KrSeq(1000, 636,
          "KUBERNETES · API HA · VRRP SEQUENCE",
          "keepalived VRRP 장애 감지와 VIP 전환 흐름",
          "MASTER 장애 시 check 실패(interval×fall, 우선순위 하락) 또는 노드 다운(VRRP 광고 타임아웃)으로 BACKUP 이 VIP 를 승격하는 순서와 VRRP 차단 시 스플릿 브레인 분기.",
          lead=None)
s.t(12, 74, "프로세스 장애: interval×fall · 노드 다운: VRRP 광고 타임아웃 뒤 BACKUP 승격, VRRP 차단 시 중복 바인딩.", 13, MUTED, KR, "start")

# 기존 <defs> 안에 비동기 개방 화살표 마커 삽입
defs_end = s.o.index("</defs>")
s.o.insert(defs_end, f'<marker id="open-info" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="7" markerHeight="7" orient="auto">'
                     f'<polyline points="0 1, 7 4, 0 7" fill="none" stroke="{INFO}" stroke-width="1.4"/></marker>')

# 1. 참여자 4 레인
LX = s.lanes13([
    ("클라이언트", "kubectl · kubelet"),
    ("master-1", "초기 MASTER"),
    ("master-2", "초기 BACKUP"),
    ("apiserver", "컨트롤 플레인 ×3"),
], y0=98, lane_w=192)

# 2. ALT 결합 프래그먼트 프레임 (클라이언트·master-1·master-2 참여 레인 전체 포함 → 겹침 0)
FX, FY, FW, FH = 44, 328, 704, 224
s.o.append(f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" '
           f'fill="#F5F5F308" stroke="{RULE}" stroke-width="1.0"/>')
s.o.append(f'<rect x="{FX + 2}" y="{FY + 2}" width="44" height="18" rx="2" '
           f'fill="{PAPER}" stroke="{RULE}" stroke-width="0.9"/>')
s.t(FX + 24, FY + 15, "ALT", 9, MUTED, MONO, "middle", 600)

# ALT 구분선 (정상 전환 vs 스플릿 브레인)
DIV_Y = 480
s.line(FX + 8, DIV_Y, FX + FW - 8, DIV_Y, RULE, 1.0, "4 3")

# 3. 라이프라인 레일
s.rails(564)

# 4. 1단계: 정상 동작 (API VIP -> master-1 -> apiserver, VRRP 광고)
s.msg13("클라이언트", "master-1", "1 API VIP :6443", 184, OK, "ok")
s.msg13("master-1", "apiserver", "HAProxy 분산 :6443", 184, OK, "ok", lx=(LX["master-2"] + LX["apiserver"]) / 2)
s.msg13("master-1", "master-2", "VRRP 광고 (정상)", 224, INFO, "open-info", dash="5 4")

# 5. 2단계: master-1 장애 감지 (프로세스 장애 vs 노드 다운)
s.state13("master-1", "2 check 실패 · 노드 다운", 272, BAD)
_dt_txt = "프로세스 장애: interval×fall · 노드 다운: 광고 타임아웃"
_dt_x = (LX["master-1"] + LX["master-2"]) / 2
_dt_w = text_w(_dt_txt, 13) + 16
s.o.append(f'<rect x="{_dt_x - _dt_w / 2:.1f}" y="296" width="{_dt_w:.1f}" height="20" rx="2" fill="{PAPER}"/>')
s.t(_dt_x, 311, _dt_txt, 13, MUTED, KR, "middle")

# 6. ALT 영역 1: [정상 전환 · BACKUP 승격] (클라이언트 레일 x=120 오른쪽 x=136 배치)
s.t(136, FY + 16, "[정상 전환 · BACKUP 승격]", 13, OK, KR, "start", 600)
s.state13("master-2", "3 MASTER 승격 · VIP 획득", 374, ACC)
s.msg13("master-2", "클라이언트", "GARP 알림 · VIP 전환 완료", 420, ACC, "acc", lx=(LX["클라이언트"] + LX["master-1"]) / 2)
s.msg13("클라이언트", "master-2", "API VIP :6443 재연결", 456, OK, "ok", lx=(LX["클라이언트"] + LX["master-1"]) / 2)

# 7. ALT 영역 2: [예외 · 노드 사이 VRRP 차단]
s.t(136, DIV_Y + 20, "[4 예외 · VRRP 차단 시 스플릿 브레인]", 13, WARN, KR, "start", 600)
s.state13("master-1", "VIP 유지", 530, WARN)
s.state13("master-2", "VIP 동시 승격", 530, WARN)

# 8. 범례
s.legend13(586, [
    ("정상 분산", OK),
    ("VRRP 광고", INFO),
    ("장애 감지", BAD),
    ("VIP 전환", ACC),
    ("스플릿 브레인", WARN),
])

out_path = Path(__file__).resolve().parent.parent / "01-05.keepalived-failover.svg"
s.save(str(out_path))
print(f"saved {out_path.name}")
