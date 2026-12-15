package main

import (
	"flag"
	"fmt"
	"runtime"
	"sort"
	"sync"
	"time"
)

var sizes = []int{256, 512, 1024, 2048, 4096, 8192}

func matrices(n int) ([]float32, []float32) {
	a := make([]float32, n*n)
	b := make([]float32, n*n)
	for row := 0; row < n; row++ {
		for col := 0; col < n; col++ {
			i := row*n + col
			a[i] = float32((i%31 - 15)) / 31
			b[i] = float32(((i*7)%29 - 14)) / 29
		}
	}
	return a, b
}

func multiplySingle(a, b []float32, n int) []float32 {
	c := make([]float32, n*n)
	for row := 0; row < n; row++ {
		offset := row * n
		for k := 0; k < n; k++ {
			aik := a[offset+k]
			for col := 0; col < n; col++ {
				c[offset+col] += aik * b[k*n+col]
			}
		}
	}
	return c
}

func multiplyParallel(a, b []float32, n int) []float32 {
	c := make([]float32, n*n)
	workers := runtime.GOMAXPROCS(0)
	var wg sync.WaitGroup
	rowsPerWorker := (n + workers - 1) / workers
	for worker := 0; worker < workers; worker++ {
		start := worker * rowsPerWorker
		if start >= n {
			break
		}
		end := start + rowsPerWorker
		if end > n {
			end = n
		}
		wg.Add(1)
		go func(start, end int) {
			defer wg.Done()
			for row := start; row < end; row++ {
				offset := row * n
				for k := 0; k < n; k++ {
					aik := a[offset+k]
					for col := 0; col < n; col++ {
						c[offset+col] += aik * b[k*n+col]
					}
				}
			}
		}(start, end)
	}
	wg.Wait()
	return c
}

func median(values []time.Duration) time.Duration {
	sorted := append([]time.Duration(nil), values...)
	sort.Slice(sorted, func(i, j int) bool { return sorted[i] < sorted[j] })
	return sorted[len(sorted)/2]
}

func benchmark(name string, n, iterations, warmups int, fn func([]float32, []float32, int) []float32, a, b []float32) time.Duration {
	for i := 0; i < warmups; i++ {
		_ = fn(a, b, n)
	}
	runs := make([]time.Duration, iterations)
	var result []float32
	for i := 0; i < iterations; i++ {
		start := time.Now()
		result = fn(a, b, n)
		runs[i] = time.Since(start)
		runtime.KeepAlive(result)
	}
	var total time.Duration
	for _, run := range runs {
		total += run
	}
	fmt.Printf("%-16s %4d  avg=%10.3f ms  median=%10.3f ms  GFLOPS=%8.2f\n",
		name, n, float64(total)/float64(iterations)/float64(time.Millisecond),
		float64(median(runs))/float64(time.Millisecond),
		2*float64(n)*float64(n)*float64(n)/(total.Seconds()/float64(iterations))/1e9)
	return total / time.Duration(iterations)
}

func validate(a, b, c []float32, n int) error {
	const tolerance = 1e-4
	for row := 0; row < n; row++ {
		for col := 0; col < n; col++ {
			var sum float32
			for k := 0; k < n; k++ {
				sum += a[row*n+k] * b[k*n+col]
			}
			if diff := c[row*n+col] - sum; diff > tolerance || diff < -tolerance {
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

	fmt.Printf("CPU benchmark (GOMAXPROCS=%d, logical CPUs=%d)\n", runtime.GOMAXPROCS(0), runtime.NumCPU())
	fmt.Printf("Warm-ups=%d, iterations=%d\n", *warmups, *iterations)
	fmt.Printf("Estimated matrix allocation: 3 x N x N x 4 bytes\n")
	fmt.Println()
	fmt.Printf("%-16s %-4s %-16s %-16s %-12s\n", "Implementation", "N", "Average", "Median", "GFLOPS")

	for _, n := range sizes {
		a, b := matrices(n)
		single := benchmark("single-thread", n, *iterations, *warmups, multiplySingle, a, b)
		parallel := benchmark("parallel", n, *iterations, *warmups, multiplyParallel, a, b)
		fmt.Printf("  memory estimate: %.1f MiB (A+B+C plus result allocations)\n", float64(n*n*3*4)/(1024*1024))
		_ = single
		_ = parallel

		if n <= 256 {
			if err := validate(a, b, multiplyParallel(a, b, n), n); err != nil {
				fmt.Println("validation:", err)
			} else {
				fmt.Printf("validation at %d: PASS\n", n)
			}
		}
		runtime.GC()
	}
}
