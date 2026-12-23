# 02-01 §2 — kube-bench 결과의 WARN·FAIL 은 정적 파드 매니페스트를 고친 뒤 Job 을 다시 돌려 PASS 로 확인한다.
# 본문 근거: 이 노트 §2 「kube-bench 점검」. 값(1.2.11 WARN → PASS)은 2026-11-30 kind v1.35.0 에서 kube-bench v0.16.0 으로 확인했다.
# 타입 스펙: type-flowchart — WARN·FAIL 항목이 남았는가라는 판단 하나로 갈리고, 예 쪽은 재점검으로 되돌아간다.
import sys; sys.path.insert(0, ".")
from dd import D, ACC, MUTED, INK, PAPER2, RULE, OK, WARN, INFO, KR, MONO

W, H = 880, 880
d = D(W, H, "CKS STUDY GUIDE · 02-01 §2",
      "kube-bench 점검과 수정의 한 바퀴",
      "컨트롤 플레인용 kube-bench Job 을 실행해 로그의 WARN·FAIL 을 읽고, 정적 파드 매니페스트 수정 뒤 API 응답을 기다렸다가 "
      "Job 을 삭제·재적용해 항목 1.2.11 이 WARN 에서 PASS 로 바뀌는지 확인하는 6단계 순환 흐름도다.",
      "고친 항목이 PASS 로 바뀌었는지 같은 바퀴로 확인합니다")

CX = 456
BW, BH = 424, 68


def step(y, title, sub, mono_sub=False):
    d.box(CX - BW / 2, y, BW, BH, PAPER2, RULE, 1.0)
    d.t(CX, y + 28, title, 14, INK, KR, "middle", 600)
    d.t(CX, y + 50, sub, 13, MUTED, MONO if mono_sub else KR)


def tall(y, title, lines):
    d.box(CX - BW / 2, y, BW, 84, PAPER2, RULE, 1.0)
    d.t(CX, y + 26, title, 14, INK, KR, "middle", 600)
    for k, line in enumerate(lines):
        d.t(CX, y + 48 + k * 20, line, 12, MUTED, MONO)


# 1. 시작 캡슐 (컨트롤 플레인용 Job 실행)
SW, SH = 424, 56
d.o.append(f'<rect x="{CX - SW / 2}" y="100" width="{SW}" height="{SH}" rx="20" fill="{INFO}12" stroke="{INFO}" stroke-width="1.2"/>')
d.t(CX, 124, "1. 컨트롤 플레인용 Job 실행", 14, INFO, KR, "middle", 600)
d.t(CX, 144, "job-control-plane.yaml", 12, MUTED, MONO)
d.path(f"M {CX} 156 L {CX} 182", MUTED, 1.4, m="ar")

# 2. 로그 확인
step(184, "2. kube-bench 파드 로그 확인", "[WARN] 1.2.11 발견 (재점검 시 [PASS])")
d.path(f"M {CX} 252 L {CX} 278", MUTED, 1.4, m="ar")

# 판단 마름모 (유일한 ACC focal)
DW, DH = 320, 96
DY = 280
d.o.append(f'<path d="M {CX} {DY} L {CX + DW / 2} {DY + DH / 2} L {CX} {DY + DH} L {CX - DW / 2} {DY + DH / 2} Z" '
           f'fill="{ACC}12" stroke="{ACC}" stroke-width="1.4"/>')
d.t(CX, DY + 44, "고칠 WARN·FAIL 항목이", 14, ACC, KR, "middle", 600)
d.t(CX, DY + 64, "남았는가", 14, ACC, KR, "middle", 600)

# 없음 -> 종료
d.path(f"M {CX + DW / 2} {DY + DH / 2} L 694 {DY + DH / 2}", MUTED, 1.4, m="ar")
d.t(CX + DW / 2 + 16, DY + DH / 2 - 10, "없음", 13, MUTED, KR, "start")
d.o.append(f'<rect x="696" y="{DY + 24}" width="156" height="48" rx="20" fill="{OK}12" stroke="{OK}" stroke-width="1.2"/>')
d.t(774, DY + 53, "점검 종료", 14, OK, KR, "middle", 600)

# 있음 -> 아래
d.path(f"M {CX} {DY + DH} L {CX} 406", MUTED, 1.4, m="ar")
d.t(CX + 12, DY + DH + 22, "있음", 13, MUTED, KR, "start")

# 3. Remediations 확인
step(408, "3. Remediations 조치 확인", "1.2.11 → AlwaysPullImages 포함")
d.path(f"M {CX} 476 L {CX} 502", MUTED, 1.4, m="ar")

# 4. 매니페스트 수정 (판단 색 ACC 와 분리해 중립 INK 사용)
tall(504, "4. 정적 파드 매니페스트 수정",
     ["/etc/kubernetes/manifests/kube-apiserver.yaml", "--enable-admission-plugins=…,AlwaysPullImages"])
d.path(f"M {CX} 588 L {CX} 614", MUTED, 1.4, m="ar")

# 5. 재생성 · API 응답 대기
step(616, "5. kubelet 파드 재생성 · API 응답 대기", "kube-apiserver 재시작 뒤 kubectl 응답 확인")
d.path(f"M {CX} 684 L {CX} 710", MUTED, 1.4, m="ar")

# 6. Job 삭제 후 사본 재적용
tall(712, "6. Job 삭제 뒤 사본 재적용",
     ["kubectl delete job kube-bench", "kubectl apply -f job-control-plane.yaml"])

# U자 복귀 경로
d.path(f"M {CX - BW / 2} 754 L 96 754 L 96 218 L {CX - BW / 2 - 2} 218", WARN, 1.4, m="warn")
d.chip(96, 488, "다시 점검", WARN, 12)

d.legend(832, [("점검 시작", INFO), ("판단 지점", ACC), ("점검 종료", OK), ("재점검 경로", WARN)])
d.save("02-01.kube-bench-loop.svg")
