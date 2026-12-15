# Apple Silicon CPU vs. Metal Matrix Multiplication Benchmark

This workspace contains two native Go benchmarks:

- `cpu/`: float32 matrix multiplication using a single goroutine and a parallel implementation using `GOMAXPROCS(0)` worker goroutines.
- `gpu/`: float32 matrix multiplication implemented in Apple's Metal Shading Language and invoked from Go through Objective-C/cgo.

Both programs use row-major matrices and the same deterministic input values.

## Requirements

- Apple Silicon macOS
- Go 1.23 or newer
- Xcode command-line tools
- Metal support

Verify Go and the Metal toolchain:

```bash
go version
xcrun --find clang
```

## Build

From this directory:

```bash
go build -o bin/cpu ./cpu
go build -o bin/gpu ./gpu
```

The GPU executable is macOS-native Objective-C/cgo. It must be built and run on macOS with Apple Silicon.

## Run

Run one implementation:

```bash
go run ./cpu -iterations 3 -warmups 1
go run ./gpu -iterations 3 -warmups 1
```

Run both benchmarks:

```bash
chmod +x benchmark.sh
./benchmark.sh
```

Environment variables can reduce the run:

```bash
ITERATIONS=1 WARMUPS=0 ./benchmark.sh
```

Matrix sizes are fixed at 256, 512, 1024, 2048, 4096, and 8192 square matrices. Each CPU and GPU program reports average and median wall time. CPU GFLOPS is based on wall time. GPU GFLOPS is based on Metal command-buffer GPU kernel time.

## Measured sample

This 12-logical-core Apple Silicon host used one warm-up-free iteration (`ITERATIONS=1 WARMUPS=0`) for the smoke run.

| N | CPU single (ms) | CPU parallel (ms) | CPU parallel GFLOPS | GPU total (ms) | GPU kernel (ms) | GPU GFLOPS | GPU vs. parallel CPU |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 256 | 10.538 | 2.123 | 15.81 | 1.518 | 0.277 | 120.92 | 1.40x |
| 512 | 45.819 | 9.389 | 28.59 | 2.723 | 1.902 | 141.14 | 3.45x |
| 1024 | 326.306 | 56.782 | 37.82 | 15.769 | 14.343 | 149.73 | 3.60x |
| 2048 | 2574.379 | 416.147 | 41.28 | 54.154 | 49.735 | 345.43 | 7.69x |
| 4096 | 20294.584 | 3295.181 | 41.71 | 312.557 | 271.842 | 505.58 | 10.54x |

The CPU and GPU programs use three matrices (A, B, and C), or approximately `3 * N * N * 4` bytes. GPU storage is reported by the GPU program as 192 MiB at 4096. CPU 4096 uses the same 192 MiB for A, B, and C. Worker result allocations can add temporary runtime memory.

GPU initialization, including device selection, library compilation, pipeline creation, and buffer allocation, is separated from kernel time. In the warm-up-free smoke run it was approximately 118.574 ms for 256 and less than 0.44 ms for subsequent matrix sizes. GPU total time includes copying A and B into shared Metal buffers, encoding and committing the command, synchronization, and copying C back.

## Validation

The GPU program validates 256, 512, and 1024 matrices against a scalar CPU reference using float32 absolute tolerance `2e-4`. CPU validation similarly checks 256 matrices against the scalar result. Inputs are generated deterministically, so separate programs receive identical A and B matrices.

## Why GPU performance improves

For a square `N x N` multiplication, the kernel performs approximately `2N^3` floating-point operations. A larger matrix gives each GPU core enough independent dot-product work to hide dispatch, memory, and synchronization overhead. It also keeps thousands of GPU threads occupied. CPU cache pressure and memory bandwidth become increasingly limiting for the naive row-times-column loop, while the GPU spreads the `N^2` output elements across many parallel execution units.

At 256 x 256 in this smoke run, GPU total execution was already faster than the 12-worker CPU implementation. However, initialization and synchronization can dominate at small sizes, so an application may need to reuse one Metal context and pipeline across several operations to realize the crossover. A practical crossover on this host is approximately 256 x 256, with GPU advantages becoming substantial at 1024 x 1024 and above.
