# 사실 출처: 07-01.Kubernetes 에 Jenkins 를 올리는 이유와 방법.md 「4. 빌드 캐시 관리와 Pod 보안 · Pod 격리 세 가지」와
#           jenkins/jenkins 차트 5.14.10 렌더 결과 (rendered-rbac.yaml)
# 타입 스펙: type-er
# 렌더에 쓴 값: `helm template jenkins jenkins/jenkins --version 5.14.10 -n jenkins -f values-07-01.yaml -f values-rbac.yaml`
#   values-rbac.yaml 은 `serviceAccountAgent.create: true` 한 줄이다. 이 값을 켜야 Agent 용 ServiceAccount(jenkins-agent)가 렌더된다.
# 상자 안 YAML 은 렌더 파일에서 글자 그대로 옮겼다. 줄인 곳은 `...` 한 줄이다.
#   줄인 것: 오브젝트 맨 앞의 `# Source:`·설명 주석, JCasC 의 연결과 무관한 키.
#   오브젝트의 라벨 다섯 줄은 그대로 두었다. 같은 렌더에 있는 Role jenkins-casc-reload 와 RoleBinding jenkins-watch-configmaps 는
#   ConfigMap 읽기용이라 뺐다. 줄 순서는 렌더 파일 순서 그대로다.
#   렌더 결과 파일이 있으면(JK0701_RENDER_RBAC 또는 /private/tmp/cc-jk0701helmfl/rendered-rbac.yaml) 실행 때 줄마다 대조한다.
# 화살표: 찾는 쪽 -> 찾아지는 쪽 (모두 이름·네임스페이스 참조).
"""07-01 §4 Controller RBAC 와 Agent ServiceAccount 의 필드 연결 — 도식 생성기.

실행: cd ~/runners-high/write/07_devops/docs/jenkins/_assets && python3 -B _gen/gen-07-01.agent-rbac-field-links.py
"""
import os
import pathlib
import sys
import unicodedata

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from dd import D, ACC, OK, WARN, INFO, MUTED, SOFT, INK, PAPER2, RULE, KR, MONO  # noqa: E402

LABELS = """  labels:
    "app.kubernetes.io/name": 'jenkins'
    "app.kubernetes.io/managed-by": "Helm"
    "app.kubernetes.io/instance": "jenkins"
    "app.kubernetes.io/component": "jenkins-controller"
    "helm.sh/chart": "jenkins-5.14.10\""""

RB = """apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: jenkins-schedule-agents
  namespace: jenkins
""" + LABELS + """
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: Role
  name: jenkins-schedule-agents
subjects:
- kind: ServiceAccount
  name: jenkins
  namespace: jenkins"""
ROLE = """apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: jenkins-schedule-agents
  namespace: jenkins
""" + LABELS + """
rules:
- apiGroups: [""]
  resources: ["pods", "pods/exec", "pods/log", "persistentvolumeclaims", "events"]
  verbs: ["get", "list", "watch"]
- apiGroups: [""]
  resources: ["pods", "pods/exec", "persistentvolumeclaims"]
  verbs: ["create", "delete", "deletecollection", "patch", "update"]"""
SA_C = """apiVersion: v1
kind: ServiceAccount
automountServiceAccountToken: true
metadata:
  name: jenkins
  namespace: jenkins
""" + LABELS
SA_A = """apiVersion: v1
kind: ServiceAccount
automountServiceAccountToken: true
metadata:
  name: jenkins-agent
  namespace: jenkins
""" + LABELS
CASC = """apiVersion: v1
kind: ConfigMap
metadata:
  name: "jenkins-jenkins-jcasc-config"
  ...
data:
  jcasc-default-config.yaml: |-
    jenkins:
      ...
      clouds:
      - kubernetes:
          ...
          templates:
            - name: "default"
              ...
              serviceAccount: "jenkins-agent"
              ..."""

RENDER = pathlib.Path(os.environ.get("JK0701_RENDER_RBAC", "/private/tmp/cc-jk0701helmfl/rendered-rbac.yaml"))


def rows_of(y):
    return y.split("\n")


def check_render(yaml, pick):
    docs = [x for x in RENDER.read_text(encoding="utf-8").split("\n---\n") if pick(x)]
    assert len(docs) == 1, len(docs)
    lines = docs[0].split("\n")
    pos = 0
    for r in rows_of(yaml):
        if r.strip() == "...":
            continue
        pos = lines.index(r, pos) + 1


if RENDER.exists():
    check_render(RB, lambda x: "\nkind: RoleBinding\n" in x and "\n  name: jenkins-schedule-agents\n  namespace" in x)
    check_render(ROLE, lambda x: "\nkind: Role\n" in x and "\n  name: jenkins-schedule-agents\n" in x)
    check_render(SA_C, lambda x: "templates/service-account.yaml" in x)
    check_render(SA_A, lambda x: "templates/service-account-agent.yaml" in x)
    check_render(CASC, lambda x: 'name: "jenkins-jenkins-jcasc-config"' in x)
    print("렌더 대조 통과")
else:
    print("렌더 파일 없음 — 대조 생략")

HL_INSET, TEXT_X, ROW = 8, 18, 22
HL_H, HEAD, BOT = ROW - 4, ROW + 10, 11
HL_SW, HL_STROKE_MIX, HL_FILL_ALPHA, ARROW_SW = 1.0, 0.55, "18", 1.4
FS, CW, CWK = 11, 6.6, 11.0


def mix(c, bg, t):
    a = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
    b = [int(bg[i:i + 2], 16) for i in (1, 3, 5)]
    return "#" + "".join(f"{round(x * t + y * (1 - t)):02X}" for x, y in zip(a, b))


def tw(s):
    return sum(CWK if unicodedata.east_asian_width(ch) in "WF" else CW for ch in s)


def width(yaml, kind):
    return int(max(max(tw(r) for r in rows_of(yaml)), tw(kind) * 1.1) + 2 * TEXT_X)


def height(yaml):
    return HEAD + len(rows_of(yaml)) * ROW + BOT


def rc(by, n):
    return by + HEAD + (n - 1) * ROW + ROW // 2


def row_eq(yaml, text, nth=1):
    hits = [i for i, r in enumerate(rows_of(yaml), 1) if r.strip() == text]
    return hits[nth - 1]


C_REF, C_NAME, C_NS, C_SA = (mix(c, PAPER2, HL_STROKE_MIX) for c in (INFO, OK, WARN, ACC))

PX, TOP = 28, 108
# 폭이 넓은 Role 은 한 줄을 혼자 쓴다. 1행 RoleBinding | SA jenkins, 2행 Role, 3행 SA jenkins-agent | 기본 JCasC
RBW = width(RB, "RoleBinding · jenkins-schedule-agents")
ROLEW = width(ROLE, "Role · jenkins-schedule-agents")
GAP = 90
RX = PX + RBW + GAP
SCW = width(SA_C, "ServiceAccount · jenkins")
SAW = width(SA_A, "ServiceAccount · jenkins-agent")
CAW = width(CASC, "ConfigMap (기본 JCasC)")
CAX = PX + SAW + GAP
W = max(RX + SCW, PX + ROLEW, CAX + CAW) + 28
assert W <= 1000, W
RBY = SCY = TOP
ROLEY = TOP + max(height(RB), height(SA_C)) + 48
SAY = CAY = ROLEY + height(ROLE) + 48
H = SAY + max(height(SA_A), height(CASC)) + 100
H = (H + 3) // 4 * 4

d = D(W, H, "JENKINS · 07-01 §4 · AGENT RBAC",
      "RoleBinding 은 Controller ServiceAccount 에만 닿는다",
      "렌더된 RoleBinding 의 roleRef 가 Role 의 이름을, subjects 가 Controller ServiceAccount jenkins 의 이름과 네임스페이스를 찾는 "
      "필드 연결도. Agent 용 ServiceAccount jenkins-agent 는 기본 JCasC 의 serviceAccount 만 찾고 RoleBinding 의 subjects 에는 없다.",
      lead="화살표는 찾는 쪽에서 찾아지는 쪽으로 향합니다. jenkins-agent 로 향하는 RoleBinding 선은 없습니다")

MK = {}
for _c, _n in ((C_REF, "ref"), (C_NAME, "name"), (C_NS, "ns"), (C_SA, "sa")):
    MK[_c] = "r_" + _n
    d.o.insert(d.o.index("</defs>"), f'<marker id="r_{_n}" viewBox="0 0 8 8" refX="7" refY="4" markerWidth="6.5" markerHeight="6.5" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="{_c}"/></marker>')


def hl(bx, cy, bw, col):
    d.o.append(f'<rect x="{bx + HL_INSET}" y="{cy - HL_H / 2}" width="{bw - 2 * HL_INSET}" height="{HL_H}" rx="3" fill="{col}{HL_FILL_ALPHA}" stroke="{col}" stroke-width="{HL_SW}"/>')


def res(bx, by, bw, kind, yaml, marks):
    rows = rows_of(yaml)
    h = height(yaml)
    assert h == HEAD + len(rows) * ROW + BOT
    d.box(bx, by, bw, h, PAPER2, RULE, 1.0, 6)
    d.t(bx + TEXT_X, by + 21, kind, 12, INK, MONO, "start", 600)
    for n, txt in enumerate(rows, 1):
        cy = rc(by, n)
        col = marks.get(n)
        if col:
            hl(bx, cy, bw, col)
        ind = len(txt) - len(txt.lstrip())
        d.t(round(bx + TEXT_X + ind * CW, 1), cy + 4, txt.lstrip(), FS, INK if col else MUTED, MONO, "start")


def link(pts, col):
    d.arrow(pts, col, MK[col], ARROW_SW)


rb_ref, rb_nm, rb_ns = row_eq(RB, "name: jenkins-schedule-agents", 2), row_eq(RB, "name: jenkins"), row_eq(RB, "namespace: jenkins", 2)
ro_nm = row_eq(ROLE, "name: jenkins-schedule-agents")
sc_nm, sc_ns = row_eq(SA_C, "name: jenkins"), row_eq(SA_C, "namespace: jenkins")
sa_nm = row_eq(SA_A, "name: jenkins-agent")
ca_sa = row_eq(CASC, 'serviceAccount: "jenkins-agent"')

res(PX, RBY, RBW, "RoleBinding · jenkins-schedule-agents", RB, {rb_ref: C_REF, rb_nm: C_NAME, rb_ns: C_NS})
res(PX, ROLEY, ROLEW, "Role · jenkins-schedule-agents", ROLE, {ro_nm: C_REF})
res(RX, SCY, SCW, "ServiceAccount · jenkins", SA_C, {sc_nm: C_NAME, sc_ns: C_NS})
res(PX, SAY, SAW, "ServiceAccount · jenkins-agent", SA_A, {sa_nm: C_SA})
res(CAX, CAY, CAW, "ConfigMap (기본 JCasC)", CASC, {ca_sa: C_SA})

PR = PX + RBW
# RoleBinding.roleRef.name -> Role.metadata.name : 같은 열이라 왼쪽 여백으로 돌아 내려간다
XL = PX - 14
link([(PX + HL_INSET, rc(RBY, rb_ref)), (XL, rc(RBY, rb_ref)), (XL, rc(ROLEY, ro_nm)), (PX + HL_INSET - 2, rc(ROLEY, ro_nm))], C_REF)
# subjects[].name / namespace -> ServiceAccount jenkins
X1, X2 = PR + 30, PR + 56
link([(PR - HL_INSET, rc(RBY, rb_nm)), (X1, rc(RBY, rb_nm)), (X1, rc(SCY, sc_nm)), (RX + HL_INSET - 2, rc(SCY, sc_nm))], C_NAME)
link([(PR - HL_INSET, rc(RBY, rb_ns)), (X2, rc(RBY, rb_ns)), (X2, rc(SCY, sc_ns)), (RX + HL_INSET - 2, rc(SCY, sc_ns))], C_NS)
# JCasC 의 serviceAccount -> Agent ServiceAccount : 왼쪽으로 가서 ServiceAccount 상자 오른쪽 가장자리에 닿는다
XC = CAX - 20
link([(CAX + HL_INSET, rc(CAY, ca_sa)), (XC, rc(CAY, ca_sa)), (XC, rc(SAY, sa_nm)), (PX + SAW - HL_INSET + 2, rc(SAY, sa_nm))], C_SA)

NX = PX + ROLEW + 30
d.t(NX, ROLEY + 40, "렌더에 쓴 값:", 11, SOFT, KR, "start")
d.t(NX, ROLEY + 62, "serviceAccountAgent.create: true", 11, SOFT, MONO, "start")
d.t(NX, ROLEY + 84, "차트 5.14.10", 11, SOFT, KR, "start")
d.t(NX, ROLEY + 112, "... 은 렌더 결과에서 줄인 줄", 11, SOFT, KR, "start")

LY = H - 50
d.line(12, LY, W - 12, LY, RULE, 0.8)
d.t(12, LY + 22, "LEGEND", 8, SOFT, MONO, "start")
lx = 72
for lab, c in (("roleRef → Role 이름", C_REF), ("subjects 이름", C_NAME), ("subjects 네임스페이스", C_NS), ("Agent serviceAccount", C_SA)):
    d.o.append(f'<rect x="{lx}" y="{LY + 12}" width="14" height="12" rx="2" fill="{c}{HL_FILL_ALPHA}" stroke="{c}" stroke-width="1.1"/>')
    d.t(lx + 20, LY + 22, lab, 11, MUTED, KR, "start")
    lx += int(32 + tw(lab) * 0.95)
assert lx < W, lx
d.save("07-01.agent-rbac-field-links.svg")
print("ok", W, H, RBW, ROLEW)
