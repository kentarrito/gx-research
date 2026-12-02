#!/usr/bin/env bash
# Build GX on a Vast.ai instance created with image nvidia/cuda:12.4.1-devel-ubuntu22.04.
# Usage (on the instance): [GX_COMMIT=<sha>] bash setup_gx_vast.sh [CUDAARCH]   (86 = RTX 3090/A6000, 89 = RTX 4090, 80 = A100)
set -euo pipefail
ARCH=${1:-86}
export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y git make g++ gfortran pkg-config openmpi-bin libopenmpi-dev libhdf5-openmpi-dev \
  libnetcdf-mpi-dev libnetcdf-dev libgsl-dev python3-pip python3-dev python-is-python3 \
  libcutensor-dev libcutensor2 libnccl2 libnccl-dev   # cuTENSOR/NCCL come from the NVIDIA apt repo in the CUDA image
pip3 install -q numpy scipy matplotlib netCDF4 tomli
mkdir -p /workspace && cd /workspace
[ -d gx ] || git clone https://bitbucket.org/gyrokinetics/gx
cd gx
[ -n "${GX_COMMIT:-}" ] && git checkout -q "$GX_COMMIT"
sed -e "s/^CUDAARCH=75/CUDAARCH=${ARCH}/" -e "s/^CFLAGS = -fPIC$/CFLAGS = -fPIC --std=c++17/" \
  Makefiles/Makefile.ubuntu > Makefiles/Makefile.vast
export GK_SYSTEM=vast PATH=/usr/local/cuda/bin:$PATH
make -j"$(nproc)"
ls -la gx
