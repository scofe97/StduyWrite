# 06-02 §2 — `--fork` 없이 `unshare --pid` 를 쓰면 둘째 fork 가 왜 ENOMEM 으로 실패하는가.
# 근거: pid_namespaces(7) "The first process created in a new namespace (... or the first child created by a
#       process after a call to unshare(2) using the CLONE_NEWPID flag) has the PID 1",
#       "If the "init" process of a PID namespace terminates, the kernel terminates all of the processes in the
#       namespace via a SIGKILL signal", "a subsequent fork(2) into this PID namespace fail with the error ENOMEM",
#       "These calls do not, however, change the PID namespace of the calling process"
#       (유래: unshare(2) CLONE_NEWPID "The calling process is not moved into the new namespace").
# 값: 2026-11-29 GCP VM(Ubuntu 24.04, 커널 7.0.0-1017-gcp)에서 `sudo unshare --pid bash script` 실측.
#     bash PID 5793, 첫째 자식 `sh -c 'echo $$'` 출력 1, 둘째 fork 에서 "fork: Cannot allocate memory", 종료 코드 254.
# 타입 스펙: type-sequence — 주체 셋 사이의 시간순 왕복. accent 는 둘째 fork 가 ENOMEM 으로 돌아오는 한 줄.
import sys; sys.path.insert(0, ".")
from dd import Seq, PAPER2, INK, MUTED, SOFT, RULE, ACC, OK, INFO, WARN, KR, MONO


def _kr(txt):
    return KR if any("가" <= c <= "힣" for c in str(txt)) else MONO


class SeqKR(Seq):
    def lanes(s, names, y0=104, lane_w=210):
        s.LX = {}
        n = len(names)
        span = (s.w - 48 - 24) - lane_w
        for i, (nm, sub) in enumerate(names):
            x = 24 + lane_w / 2 + (span * i / (n - 1) if n > 1 else 0)
            s.LX[nm] = x
            s.box(x - lane_w / 2, y0, lane_w, 44, PAPER2, RULE, 1.0)
            s.t(x, y0 + 20, nm, 13, INK, _kr(nm), "middle", 600)
            s.t(x, y0 + 37, sub, 12, MUTED, _kr(sub))
        s.lane_top = y0 + 44
        return s.LX

    def msg(s, a, b, label, y, c=MUTED, mk="ar", dash=None, sub=None):
        x1, x2 = s.LX[a], s.LX[b]
        dr = 1 if x2 > x1 else -1
        s.path(f"M {x1 + 10 * dr} {y} L {x2 - 12 * dr} {y}", c, 1.5, m=mk, dash=dash)
        mx = (x1 + x2) / 2
        s.t(mx, y - 10, label, 13, c, _kr(label), "middle", 600)
        if sub:
            s.t(mx, y + 18, sub, 12, MUTED, _kr(sub))

    def state(s, a, txt, y, c):
        x = s.LX[a]
        han = any("가" <= ch <= "힣" for ch in str(txt))
        w = len(txt) * (12.0 if han else 7.4) + 20
        s.o.append(f'<rect x="{x - w / 2}" y="{y - 11}" width="{w}" height="22" rx="4" '
                   f'fill="{c}22" stroke="{c}" stroke-width="1.1"/>')
        s.t(x, y + 5, txt, 12, c, _kr(txt))


d = SeqKR(880, 612, "LEARNING MODERN LINUX · 06-02 §2",
          "--fork 없이 unshare --pid 를 쓰면 둘째 fork 가 실패한다",
          "unshare 는 호출한 프로세스를 새 PID 네임스페이스로 옮기지 않고 자식만 그리로 보낸다. "
          "첫 자식이 PID 1 이 되어 끝나면 커널이 그 네임스페이스를 닫아 다음 fork 가 ENOMEM 으로 돌아온다.",
          "실측: 2026-11-29 GCP VM, Ubuntu 24.04 · sudo unshare --pid bash script")

d.lanes([("자식 프로세스", "새 PID 네임스페이스"),
         ("unshare → bash", "PID 5793"),
         ("커널", "pid_namespaces(7)")])
d.rails(524)

d.msg("unshare → bash", "커널", "unshare(CLONE_NEWPID)", 172, INFO,
      sub="pid_for_children 만 새것")
d.state("unshare → bash", "exec · PID 5793 그대로", 216, INFO)
d.msg("unshare → bash", "자식 프로세스", "fork #1", 264, INFO,
      sub="sh -c 'echo $$'")
d.state("자식 프로세스", "PID 1", 308, INFO)
d.state("자식 프로세스", "exit", 352, WARN)
d.state("커널", "남은 프로세스 SIGKILL", 352, WARN)
d.msg("unshare → bash", "커널", "fork #2", 404, MUTED)
d.msg("커널", "unshare → bash", "ENOMEM", 452, ACC, mk="acc",
      sub="Cannot allocate memory")
d.state("unshare → bash", "종료 코드 254", 496, ACC)

d.legend(560, [("정상", INFO), ("프로세스가 끝나는 자리", WARN), ("실패가 드러나는 자리", ACC)])
d.save("06-02.unshare-pid-fork.svg")
print("ok 06-02.unshare-pid-fork")
