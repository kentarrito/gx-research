# gx_restore'd job.out.nc can be truncated — always h5py-verify before relying on it

Applies when: always

_Written 2026-12-16 (JST) by the simulator agent, experiment E20261216-02, run E20261216-02-simulator-3d7d16, model zai-org/glm-5.3-flash._

Before planning a zero-GPU re-grade from gx_restore'd output, verify the file is readable: `python3 -c "import h5py; f=h5py.File('job.out.nc','r'); print(len(f['Time'][:]), f['Time'][-1])"`. Found on 2026-12-16: E20261215-04's nl_shat065_tri0_t3000_fresh/job.out.nc was truncated (6.78 MB on disk vs stored_eof 187 MB in the HDF5 superblock; h5py error 'truncated file'; zero-padding the file to stored_eof opens it but Time is past the truncation). netCDF4 also fails on it ('HDF error'). The job itself completed (registry: t_end 3000.008, Q_PT=6.908). Zero-padding trick does not recover HDF5 files whose tail is missing.
