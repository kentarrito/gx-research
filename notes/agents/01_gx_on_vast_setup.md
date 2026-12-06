# GX on Vast.ai — setup recipe (verified 2026-12-01)

Docs: https://gx.readthedocs.io/en/latest/Install.html . Repo is on **Bitbucket**: `git clone https://bitbucket.org/gyrokinetics/gx`
(no GitHub mirror assumed). Tested commit `3865a537` ("Merged in next (pull request #76)").

## Host
- Vast offer: 1x RTX 3090 24 GB, ~$0.20/h, verified, reliability 0.998, direct SSH. Any CUDA GPU with 24+ GB is fine for the benchmarks
  (nonlinear CBC low-res used ~2 GB; the linear case ~1 GB). `CUDAARCH`: 86 (3090/A6000), 89 (4090), 80 (A100).
- Image `nvidia/cuda:12.4.1-devel-ubuntu22.04` (needs `nvcc` => a *devel* image; runtime images don't work). The docs say
  "NVIDIA HPC SDK <= 23.11" but CUDA 12.4 + apt cuTENSOR/NCCL built fine. HPC SDK not needed.
- Disk 60 GB was ample for the build + the runs below (not measured exactly; the largest output was a 25 MB `.out.nc`).

## Create the instance (vastai CLI)
```bash
# local machine: venv with pip is needed (system python has no pip): python3 -m venv --without-pip ~/.venv-vast; get-pip.py; pip install vastai
vastai set api-key "$VAST_API_KEY"
vastai create ssh-key "$(cat ~/.ssh/id_ed25519.pub)"        # contents, not path; must precede instance creation
vastai search offers 'num_gpus=1 verified=true rentable=true direct_port_count>=1 disk_space>=60 gpu_name in [RTX_4090,RTX_3090,RTX_A6000,RTX_A5000] reliability>0.98 inet_down>=300' -o dph_total
vastai create instance OFFER_ID --image nvidia/cuda:12.4.1-devel-ubuntu22.04 --disk 60 --label kentarrito-gx --ssh --direct   # label MUST start with kentarrito- (shared Vast account)
vastai show instance ID --raw     # actual_status=running, public_ipaddr, ports['22/tcp'][0].HostPort  -> ssh -p PORT root@IP
vastai destroy instance ID        # stops billing; wipes the disk
```
Instance became `running` ~1 min after create; SSH worked ~10 s later.
Record hand-made instances in the registry `~/notes/kentarrito/vast_instances.md` (row on create, "Destroyed" on destroy; no IP/port).
The agent loop's own `kentarrito-gx-agent-*` instances are not listed per instance: the loop creates and destroys them (`agentloop/vast.py`).

## Build (`scripts/setup_gx_vast.sh ARCH`; apt install + build took a few minutes in total, `make -j8` on 8 cores)
0. (2026-12-02) before apt: `apt-mark unhold libnccl2 libnccl-dev` and install with `--allow-change-held-packages` (see gotcha 9).
1. apt: `git make g++ gfortran pkg-config openmpi-bin libopenmpi-dev libhdf5-openmpi-dev libnetcdf-mpi-dev libnetcdf-dev libgsl-dev python3-pip python3-dev python-is-python3 libcutensor-dev libcutensor2 libnccl2 libnccl-dev`
   (cuTENSOR 2.2.0 and NCCL 2.21.5 come from the NVIDIA apt repo that ships in the CUDA image; no manual repo setup).
2. `pip3 install numpy scipy matplotlib netCDF4 tomli`
3. `sed` `Makefiles/Makefile.ubuntu` -> `Makefiles/Makefile.vast`: `CUDAARCH=86`, `CFLAGS = -fPIC --std=c++17`.
   Ubuntu makefile paths (`/usr/lib/x86_64-linux-gnu/netcdf/mpi`, `hdf5/openmpi`) match the apt packages as is.
4. `export GK_SYSTEM=vast PATH=/usr/local/cuda/bin:$PATH; make -j8` -> `./gx` (~300 MB).

## Run
`cd <case dir>; /workspace/gx/gx input.in` (single GPU, no mpirun needed). Outputs next to the input: `.out.nc`, `.big.nc` (fields/moments),
`.restart.nc`, `.eik.out`/`.eiknc.nc` (geometry). Run anything > a few minutes with `nohup`, and poll with short ssh calls
(the SEIMEI Vast runbook, `SEIMEI_plasma/notes/ai/10_vast_ai_from_ec2.md`, reports ssh/tool calls that wait ~10 min get killed).
