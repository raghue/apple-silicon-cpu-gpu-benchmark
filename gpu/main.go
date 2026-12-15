package main

/*
#cgo CFLAGS: -x objective-c -fobjc-arc -I${SRCDIR}
#cgo LDFLAGS: -framework Foundation -framework Metal
#include "metal_bridge.h"
*/
import "C"

import (
	"errors"
	"flag"
	"fmt"
	"runtime"
	"sort"
	"time"
	"unsafe"
)

var sizes = []int{256, 512, 1024, 2048, 4096, 8192}

func matrices(n int) ([]float32, []float32) {
	a := make([]float32, n*n)
	b := make([]float32, n*n)
	for row := 0; row < n; row++ {
		for col := 0; col < n; col++ {
			i := row*n + col
			a[i] = float32(i%31-15) / 31
			b[i] = float32((i*7)%29-14) / 29
		}
	}
	return a, b
}

func median(values []time.Duration) time.Duration {
	sorted := append([]time.Duration(nil), values...)
	sort.Slice(sorted, func(i, j int) bool { return sorted[i] < sorted[j] })
	return sorted[len(sorted)/2]
}

func validate(a, b, c []float32, n int) error {
	const tolerance = 2e-4
	for row := 0; row < n; row++ {
		for col := 0; col < n; col++ {
			var sum float32
			for k := 0; k < n; k++ {
				sum += a[row*n+k] * b[k*n+col]
			}
			diff := c[row*n+col] - sum
			if diff > tolerance || diff < -tolerance {
				return fmt.Errorf("mismatch at [%d,%d]: got %g, want %g", row, col, c[row*n+col], sum)
			}
		}
	}
	return nil
}

func main() {
	iterations := flag.Int("iterations", 3, "benchmark iterations")
	warmups := flag.Int("warmups", 1, "warm-up iterations")
	flag.Parse()

	fmt.Printf("Metal GPU benchmark (logical CPUs=%d)\n", runtime.NumCPU())
	fmt.Printf("Warm-ups=%d, iterations=%d\n", *warmups, *iterations)

	for _, n := range sizes {
		a, b := matrices(n)
		ctx := C.MetalCreate(C.int(n))
		if ctx == nil {
			panic("failed to create Metal context")
		}
		initSeconds := C.MetalGetInitSeconds(ctx)
		c := make([]float32, n*n)

		run := func() (time.Duration, time.Duration) {
			var kernelSeconds C.double
			totalStart := time.Now()
			ok := C.MetalRound(
				ctx,
				(*C.float)(unsafe.Pointer(&a[0])),
				(*C.float)(unsafe.Pointer(&b[0])),
				(*C.float)(unsafe.Pointer(&c[0])),
				&kernelSeconds,
			)
			total := time.Since(totalStart)
			runtime.KeepAlive(a)
			runtime.KeepAlive(b)
			runtime.KeepAlive(c)
			if ok == 0 {
				panic(errors.New("Metal matrix multiplication failed"))
			}
			return total, time.Duration(float64(kernelSeconds) * float64(time.Second))
		}

		for i := 0; i < *warmups; i++ {
			_, _ = run()
		}

		totalRuns := make([]time.Duration, *iterations)
		kernelRuns := make([]time.Duration, *iterations)
		for i := 0; i < *iterations; i++ {
			totalRuns[i], kernelRuns[i] = run()
		}

		var totalAvg, kernelAvg time.Duration
		for i := 0; i < *iterations; i++ {
			totalAvg += totalRuns[i]
			kernelAvg += kernelRuns[i]
		}
		totalAvg /= time.Duration(*iterations)
		kernelAvg /= time.Duration(*iterations)
		gflops := 2 * float64(n) * float64(n) * float64(n) /
			(float64(kernelAvg) / float64(time.Second)) / 1e9

		fmt.Printf("N=%4d  total_avg=%10.3f ms  total_median=%10.3f ms  "+
			"kernel_avg=%10.3f ms  kernel_median=%10.3f ms  "+
			"GFLOPS=%8.2f  init=%8.3f ms  buffers=%.1f MiB\n",
			n,
			float64(totalAvg)/float64(time.Millisecond),
			float64(median(totalRuns))/float64(time.Millisecond),
			float64(kernelAvg)/float64(time.Millisecond),
			float64(median(kernelRuns))/float64(time.Millisecond),
			gflops,
			float64(initSeconds)*1000,
			float64(n*n*3*4)/(1024*1024))

		if n <= 1024 {
			if err := validate(a, b, c, n); err != nil {
				fmt.Printf("validation: FAIL: %v\n", err)
			} else {
				fmt.Println("validation: PASS")
			}
		}

		C.MetalDestroy(ctx)
		runtime.GC()
	}
}
