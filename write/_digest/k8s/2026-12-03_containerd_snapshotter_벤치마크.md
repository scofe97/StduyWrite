> 출처: kuberneteslab.dev 블로그(Hoon Jo) · 2026-12-03 · 큰 AI 이미지, containerd에서 overlayfs 외에 다른 좋은 선택지가 있지 않을까요? (https://kuberneteslab.dev/ko/blog/snapshotter-benchmark/, 2026-12-03 글) · 분야: k8s-keywords, os-keywords · 미검증

## 요점

한 줄: 압축 4.9~20.0GB 인 AI 이미지로 containerd 스냅샷터 7종을 재 보니 모든 항목에서 overlayfs 를 이긴 후보는 없었고, 후보마다 이기는 항목 뒤에 메모리·읽기 시간·실패 같은 비용이 따라붙었다는 측정 글입니다.

- 측정 대상: containerd 2.4.1 공식 바이너리의 스냅샷터 7종(overlayfs, erofs, devmapper, blockfile, zfs, btrfs, native)입니다. 1회 선별에서 btrfs 와 native 가 NeMo 를 받지 못해 빠지고 5종을 5회씩 쟀습니다.
- 이미지: CUDA 13.3.1(레이어 15개), vLLM 0.29.0(37개), NeMo 26.08(100개)입니다. 가중치는 들어 있지 않습니다.
- 실패한 조합은 모두 레이어 100개인 NeMo 에서 나왔습니다. btrfs 는 커밋 때마다 부모와 사용량을 비교해 느려졌고, native 는 레이어마다 부모 전체를 복사했고, zstd·lz4hc 로 압축한 erofs 는 컨테이너 생성에서 `mount options is too long` 이 났습니다.
- erofs·devmapper·blockfile 은 파드 8개를 띄운 뒤 kubelet 남은 메모리가 더 적었습니다. 커널 MemAvailable 은 같았으므로, 커널이 회수할 수 있는 페이지 캐시를 kubelet working set 이 사용 중으로 센 것입니다.
- devmapper 는 thin-pool 데이터 블록 크기와 read_ahead 에 따라 읽기 시간과 남은 메모리가 함께 움직였습니다. zfs 는 디스크를 34~46% 줄였지만 언팩 중 MemAvailable 이 최대 12.9GiB 줄었습니다.
- 언팩 시간에서는 스냅샷터보다 레이어 압축 방식의 영향이 컸습니다. gzip 을 zstd 로 바꾸자 overlayfs 언팩이 46~51% 짧아졌습니다.
- 글의 결론은 기본값 overlayfs 를 두고, 디스크처럼 특정 항목이 실제 부담인 노드에서만 그 노드의 이미지로 후보를 확인하라는 것입니다.
- 수치 1, 언팩 비용: NeMo 이미지 압축 20.0GB 를 같은 호스트 레지스트리에서 내려받는 데 243초, overlayfs 언팩에 128초가 더 걸렸습니다(원문 「이미지를 다 받은 뒤에도 노드에 남는 일」).
- 수치 2, 이미지 삭제: NeMo 이미지 1개를 지우는 데 overlayfs 10.6초, erofs 0.17초, blockfile 0.13초, devmapper 0.81초였습니다(원문 「측정 결과」).
- 수치 3, kubelet 남은 메모리: vLLM 이미지로 파드 8개를 만들고 import torch 를 마친 뒤, overlayfs 12.53GB 보다 erofs 가 2.16GB, devmapper 가 1.51GB, blockfile 이 4.31GB 적었습니다. 3회 중앙값이고 커널 MemAvailable 은 zfs 를 빼고 12.99~13.03GB 로 같았습니다(원문 「발견 2」).
- 수치 4, devmapper 읽기: thin-pool 데이터 블록 64KiB 에서 CUDA 라이브러리 4.56GB 를 읽는 데 3.84초로 overlayfs 1.46초의 2.6배였습니다. read_ahead 를 1,024KiB 로 키우면 kubelet 남은 메모리가 1.80~1.92GB 더 줄었습니다(원문 「발견 3」).
- 수치 5, zfs 메모리: lz4 압축으로 디스크 사용량이 34~46% 줄었고 노드 메모리 16GB 에서 언팩 중 MemAvailable 이 최대 12.9GiB 줄었습니다. `zfs_arc_max` 를 4GiB 로 두면 감소가 4.3~4.5GiB 로 줄었습니다(원문 「발견 4」).
- 보조 사실: blockfile 의 usedBytes 는 장치 용량의 2.7배였고, devmapper 의 capacityBytes 는 thin-pool 이 아니라 작업 디스크 용량이었습니다(원문 「발견 5」).



## 핵심 키워드

| 키워드 | 한 줄 | 이미 있음 |
| :--- | :--- | :--- |
| containerd 스냅샷터 | 압축된 레이어를 노드 디스크에 풀어 컨테이너 루트 파일시스템으로 마운트하는 구성 요소. 기본은 overlayfs | 언급만: [layer 변경분·whiteout §5 ChainID 의 한 문장](../../07_devops/docs/artifact/container/03-02.layer 변경분·whiteout.md) · [docker 시트 §개요 의 DriverStatus 이름](../../08_cloud/docs/cmd/container/01-01.docker.md) |
| overlayfs·layer·copy-up | 레이어를 읽기 전용 lowerdir 로 겹치고 쓰기는 upperdir 로 받는 구조. 아래층 파일을 고치면 위층으로 통째 복사 | 있음: [layer 변경분·whiteout §6 실행 중 컨테이너의 쓰기 계층](../../07_devops/docs/artifact/container/03-02.layer 변경분·whiteout.md) · [OverlayFS·idmapped §3 마운트 호출이 쌓이는 과정](../../02_os/docs/kernel/02-02.OverlayFS·idmapped mount — Netflix 사례.md) |
| erofs 스냅샷터 | 레이어를 읽기 전용 파일시스템 이미지로 변환해 저장. 작은 파일 읽기가 4분의 1로 줄지만 컨테이너마다 캐시가 중복됨 | |
| devmapper thin-pool | 스냅샷마다 thin 블록 장치를 만들고 풀의 데이터 블록 크기 단위로 읽기 요청이 나감 | |
| blockfile 스냅샷터 | 레이어를 scratch 파일 기반 블록 장치로 저장 | |
| zfs ARC·btrfs 스냅샷터·native | zfs 는 ARC 에 압축된 채 캐시하고, btrfs 는 서브볼륨 스냅샷으로 남기며, native 는 레이어마다 부모를 통째로 복사 | 언급만: [파일 시스템 유형 §5 의 ZFS·btrfs 표 행과 ARC 한 구절](../../02_os/book/systems-performance/08-02.파일 시스템 — 아키텍처·캐시·파일시스템 유형.md) · [CoW §8 의 btrfs reflink, 스냅샷터와 무관](../../02_os/book/learning-modern-linux/05-01.모든 것이 파일이라는 말은 손잡이가 하나라는 뜻이다.md) |
| 언팩 비용 | 이미지를 다 받은 뒤 압축을 풀고 파일시스템을 만드는 단계. NeMo 에서 다운로드 243초 뒤에 128초가 더 듦 | |
| zstd·gzip 레이어 압축 | 레이어 압축 방식. 해제 비용이 작은 zstd 로 바꾸면 언팩이 크게 짧아짐 | 언급만: [layer 변경분·whiteout §7 의 OCI tar+zstd 정의 한 줄](../../07_devops/docs/artifact/container/03-02.layer 변경분·whiteout.md) |
| 페이지 캐시 중복 | 컨테이너마다 따로 마운트하면 같은 파일을 읽어도 캐시가 더 늘어남. 실측은 erofs·devmapper 에서 읽은 양만큼, blockfile 에서 2배였고 overlayfs·zfs 에서는 늘지 않음 | 언급만: [파일 시스템 유형 §3 buffer·page·dentry·inode 캐시, 컨테이너 간 공유는 없음](../../02_os/book/systems-performance/08-02.파일 시스템 — 아키텍처·캐시·파일시스템 유형.md) |
| read_ahead | 순차 읽기에 대비해 커널이 장치에서 미리 읽는 크기. thin 장치는 데이터 블록의 2배로 잡힘 | 언급만: [디스크 방법론·튜닝 §5 튜닝 의 `read_ahead_kb` 한 줄](../../02_os/book/systems-performance/09-03.디스크 — 방법론·시각화·실험·튜닝.md) |
| MemAvailable | 회수할 수 있는 캐시까지 포함해 새로 쓸 수 있는 메모리를 추정한 /proc/meminfo 값 | 있음: [uptime·free §free 열과 /proc/meminfo 필드](../../02_os/docs/cmd/resource/uptime·free.md) · [자원마다 창이 따로 §2 free 여섯 열의 출처](../../02_os/book/learning-modern-linux/08-02.자원마다 창이 따로 나 있어 어느 창을 여느냐가 곧 진단이다.md) |
| working set·kubelet memory.available | kubelet 이 capacity 에서 working set 을 빼 계산하고 축출이 이 값을 따름. inactive_file 만 뺌 | 있음: [노드 압박 축출 §2 메모리 신호는 free -m 과 다릅니다](../../08_cloud/docs/kubernetes/scheduling/01-01.노드 압박 축출·디스크 관리.md) |
| imagefs·containerfs | kubelet 이 이미지와 컨테이너 쓰기 레이어를 구분해 관찰하는 역할 이름 | 있음: [노드 압박 축출 §3 디스크가 세 갈래인 이유](../../08_cloud/docs/kubernetes/scheduling/01-01.노드 압박 축출·디스크 관리.md) |
| 이미지 디스크 값 usedBytes·capacityBytes | /stats/summary 의 fs 필드. 스냅샷터에 따라 실제와 다르게 나옴 | 언급만: [자원 모니터링 파이프라인 Summary API 응답 필드 표, 스냅샷터별 차이는 없음](../../08_cloud/docs/kubernetes/operations/03-02.자원 모니터링 파이프라인.md) |
| memory.peak | cgroup 이 기록하는 메모리 사용량 최댓값. 컨테이너에 잡힌 페이지 캐시도 포함 | 있음: [cgroup v2 자원 제한 §3 memory.max 와 swap](../../07_devops/docs/artifact/container/04-02.cgroup v2 로 자원 직접 제한.md) |
| image_pull_progress_timeout | 받은 바이트가 5분 동안 늘지 않으면 CRI 가 pull 을 취소하는 설정. 언팩이 5분을 넘으면 걸림 | |
| SOCI·lazy loading | 이미지를 다 받기 전에 컨테이너를 띄우는 방식. 원문은 측정 범위 밖이라 클라우드 기능 이름만 댐 | |



## 경고

- ⚠ 측정 환경: MacBook Pro 위 VirtualBox VM 1대(arm64, 8 vCPU, 메모리 16GB)이고 디스크는 호스트 SSD 위 VDI 파일입니다. 장치 지연과 요청 크기에 따른 비용이 실제 서버와 다를 수 있습니다. GPU 와 추론 없이 import torch 까지만 쟀습니다.
- ⚠ 반복 횟수와 통계: 기본은 5회 중앙값이고 쿠버네티스와 페이지 캐시 측정은 3회, 축출 시연은 1회입니다. 통계 검정은 없고, 차이가 있다는 판단은 범위가 겹치지 않으면서 중앙값 차이가 시간 5%, 메모리 0.1GiB, 디스크 1% 이상인 경우입니다. 3회짜리 쿠버네티스 결과에는 이 기준을 적용하지 않았습니다.
- ⚠ zstd 실험: 같은 이미지의 레이어를 zstd 레벨 3 으로 다시 압축해 12월 4일에 3회씩 잰 예비 결과입니다. 5회 반복, 다른 스냅샷터, 병렬 언팩, containerd 2.5 의 Go 변환기는 들어 있지 않습니다.
- ⚠ 원문이 확인하지 못했다고 밝힌 것: erofs 압축 시 `mount options is too long` 이 나는 이유, 2.5 Go 변환기에서 CUDA·NeMo 언팩이 18% 길어진 이유, ARC 가 MemAvailable 에서 빠지는지입니다. 이 요약은 그 불확실성을 그대로 둡니다.
