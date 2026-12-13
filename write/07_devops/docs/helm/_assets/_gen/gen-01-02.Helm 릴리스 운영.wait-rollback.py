# 타입 스펙: type-sequence
# 3절 배포 완료 확인과 자동 롤백 — --wait 대기 및 타임아웃 자동 롤백 시퀀스
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import Seq, INK, MUTED, SOFT, RULE, ACC, OK, BAD, INFO, PAPER, PAPER2, KR, MONO

W, H = 920, 624


class KrSeq(Seq):
    """한글 포함 라벨은 KR 12px, 명령·식별자는 MONO 11px 로 구분한다."""

    def lanes_fixed(self, items, y0=96, lane_w=192):
        self.LX = {}
        xs = [140, 460, 780]
        for (nm, sub), x in zip(items, xs):
            self.LX[nm] = x
            self.box(x - lane_w // 2, y0, lane_w, 44, PAPER2, RULE, 1.0, 6)
            self.t(x, y0 + 20, nm, 13, INK, MONO, "middle", 600)
            self.t(x, y0 + 36, sub, 11, MUTED, MONO, "middle")
        self.lane_top = y0 + 44
        return self.LX

    def msg_kr(self, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None, mx=None):
        x1, x2 = self.LX[a], self.LX[b]
        direction = 1 if x2 > x1 else -1
        self.path(f"M {x1 + 8 * direction} {y} L {x2 - 10 * direction} {y}", c, 1.5, m=mk, dash=dash)
        mx = mx or (x1 + x2) // 2
        has_kr = any('가' <= ch <= '힣' for ch in label)
        self.t(mx, y - 8, label, 12 if has_kr else 11, c, KR if has_kr else MONO, "middle", 600)
        if sub:
            sub_kr = any('가' <= ch <= '힣' for ch in sub)
            self.t(mx, y + 16, sub, 12 if sub_kr else 11, MUTED, KR if sub_kr else MONO, "middle")


d = KrSeq(W, H, "HELM · WAIT AND ROLLBACK SEQUENCE",
          "--wait 준비 대기와 타임아웃 자동 롤백 시퀀스",
          "별도 두 실행: 실행 A(--timeout 2m) 정상 완료와 실행 B(--timeout 5s, --rollback-on-failure) 타임아웃 자동 롤백 분기",
          lead="실행 A(--timeout 2m) 정상 완료 시 Rev 3 deployed · 실행 B(--timeout 5s, --rollback-on-failure) 초과 시 Rev 4 failed → Rev 5 복구")

# ── 참여자 레인 3개 ─────────────────────────────────────
d.lanes_fixed([
    ("Helm CLI", "hl-rel-app"),
    ("API Server", "Deployment"),
    ("Release Secret", "-n hl-rel"),
], y0=96, lane_w=192)
d.rails(552)

# ── 공통 구간: upgrade 적용 + 준비 감시 ─────────────────
d.msg_kr("Helm CLI", "API Server", "helm upgrade --wait", 176, INFO, "info", sub="실행별 --timeout 지정")
d.msg_kr("Helm CLI", "API Server", "watch Deployment", 224, MUTED, "ar", sub="파드 준비 상태 감시")

# ── ALT 결합 프래그먼트 (별도 두 실행: 정상 준비 vs 5s 타임아웃 롤백) ─
FX, FY, FW, FH = 64, 256, 792, 292
d.o.append(f'<rect x="{FX}" y="{FY}" width="{FW}" height="{FH}" rx="4" fill="#F5F5F30A" stroke="{RULE}" stroke-width="1"/>')
d.o.append(f'<rect x="{FX}" y="{FY}" width="44" height="18" rx="2" fill="{PAPER}" stroke="{RULE}" stroke-width="1"/>')
d.t(FX + 22, FY + 12, "ALT", 8, MUTED, MONO, "middle", 600)

# Region 1: 실행 A 정상 완료 (--timeout 2m) — 가드를 Helm CLI 레인(x=140) 오른쪽 여백에 배치
d.t(152, FY + 16, "[실행 A · --timeout 2m 이내 정상 준비]", 12, OK, KR, "start", 600)
d.msg_kr("API Server", "Helm CLI", "READY 2/2 · AVAILABLE 2", 304, OK, "ok", dash="4 3")
d.msg_kr("Helm CLI", "Release Secret", "v3 · status: deployed", 340, OK, "ok", sub="Upgrade complete", mx=620)

# ALT 구분선
DIV_Y = 372
d.line(FX + 8, DIV_Y, FX + FW - 8, DIV_Y, RULE, 1.0, "4 3")

# Region 2: 실행 B 타임아웃 + --rollback-on-failure — 가드를 Helm CLI 레인(x=140) 오른쪽 여백에 배치
d.t(152, DIV_Y + 20, "[실행 B · --timeout 5s 초과 · --rollback-on-failure]", 12, BAD, KR, "start", 600)
d.msg_kr("API Server", "Helm CLI", "InProgress · Pending termination: 1", 420, BAD, "bad", dash="4 3")
d.msg_kr("Helm CLI", "Release Secret", "v4 · status: failed", 456, BAD, "bad", sub="context deadline exceeded", mx=620)
d.msg_kr("Helm CLI", "API Server", "자동 롤백 · Rev 3 재적용", 496, ACC, "acc")
d.msg_kr("Helm CLI", "Release Secret", "v5 · status: deployed", 524, OK, "ok", sub="Rollback to 3", mx=620)

# ── 범례 ────────────────────────────────────────────────
LEG_Y = 572
d.legend(LEG_Y, [
    ("배포 요청", INFO),
    ("정상 완료 (deployed)", OK),
    ("타임아웃 · 실패", BAD),
    ("자동 롤백", ACC),
])

out_path = sys.argv[1] if len(sys.argv) > 1 else str(pathlib.Path(__file__).resolve().parent.parent / "01-02.Helm 릴리스 운영.wait-rollback.svg")
d.save(out_path)
print("ok gen-01-02.Helm 릴리스 운영.wait-rollback")
