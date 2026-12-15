#!/usr/bin/env python3
"""
Generate visualization graphs from Apple Silicon CPU vs GPU benchmark results.
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np

# Benchmark data
matrix_sizes = [256, 512, 1024, 2048, 4096, 8192]
size_labels = ['256×256', '512×512', '1024×1024', '2048×2048', '4096×4096', '8192×8192']

# Execution times (ms)
cpu_times = [1.53, 9.34, 60.10, 413.30, 3298.33, 29562.92]
gpu_times = [0.29, 1.84, 14.98, 48.70, 281.86, 3042.45]

# GFLOPS
cpu_gflops = [21.90, 28.74, 35.73, 41.57, 41.67, 37.19]
gpu_gflops = [117.27, 146.31, 143.34, 352.76, 487.61, 361.39]

# Memory usage (MiB)
memory_usage = [0.8, 3.0, 12.0, 48.0, 192.0, 768.0]

# GPU overhead (ms)
gpu_overhead = [1.21, 0.98, 1.69, 5.46, 17.76, 189.48]
gpu_kernel = [0.29, 1.84, 14.98, 48.70, 281.86, 3042.45]

# Speedup ratio
speedup = [cpu_times[i] / gpu_times[i] for i in range(len(cpu_times))]

# Create figure with multiple subplots
fig = plt.figure(figsize=(16, 12))

# Color scheme
cpu_color = '#FF6B6B'
gpu_color = '#4ECDC4'
speedup_color = '#95E1D3'

# 1. Execution Time Comparison (Log Scale)
ax1 = plt.subplot(2, 3, 1)
x = np.arange(len(size_labels))
width = 0.35

bars1 = ax1.bar(x - width/2, cpu_times, width, label='CPU Parallel', color=cpu_color, alpha=0.8)
bars2 = ax1.bar(x + width/2, gpu_times, width, label='GPU Kernel', color=gpu_color, alpha=0.8)

ax1.set_xlabel('Matrix Size', fontsize=11, fontweight='bold')
ax1.set_ylabel('Execution Time (ms)', fontsize=11, fontweight='bold')
ax1.set_title('Execution Time Comparison (Log Scale)', fontsize=12, fontweight='bold')
ax1.set_xticks(x)
ax1.set_xticklabels(size_labels, rotation=45, ha='right')
ax1.set_yscale('log')
ax1.legend(fontsize=10)
ax1.grid(axis='y', alpha=0.3)

# Add value labels on bars
for bars in [bars1, bars2]:
    for bar in bars:
        height = bar.get_height()
        ax1.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.0f}',
                ha='center', va='bottom', fontsize=8)

# 2. GFLOPS Comparison
ax2 = plt.subplot(2, 3, 2)
bars3 = ax2.bar(x - width/2, cpu_gflops, width, label='CPU Parallel', color=cpu_color, alpha=0.8)
bars4 = ax2.bar(x + width/2, gpu_gflops, width, label='GPU Kernel', color=gpu_color, alpha=0.8)

ax2.set_xlabel('Matrix Size', fontsize=11, fontweight='bold')
ax2.set_ylabel('GFLOPS', fontsize=11, fontweight='bold')
ax2.set_title('Computational Efficiency (GFLOPS)', fontsize=12, fontweight='bold')
ax2.set_xticks(x)
ax2.set_xticklabels(size_labels, rotation=45, ha='right')
ax2.legend(fontsize=10)
ax2.grid(axis='y', alpha=0.3)

# Add value labels
for bars in [bars3, bars4]:
    for bar in bars:
        height = bar.get_height()
        ax2.text(bar.get_x() + bar.get_width()/2., height,
                f'{height:.0f}',
                ha='center', va='bottom', fontsize=8)

# 3. Speedup Ratio
ax3 = plt.subplot(2, 3, 3)
line = ax3.plot(size_labels, speedup, marker='o', linewidth=2.5, markersize=8, 
                color='#FF7675', label='GPU Speedup vs CPU')
ax3.fill_between(range(len(size_labels)), speedup, alpha=0.3, color='#FF7675')

ax3.set_xlabel('Matrix Size', fontsize=11, fontweight='bold')
ax3.set_ylabel('Speedup Ratio (×)', fontsize=11, fontweight='bold')
ax3.set_title('GPU Speedup over CPU Parallel', fontsize=12, fontweight='bold')
ax3.grid(True, alpha=0.3)
ax3.set_ylim(0, max(speedup) + 1)

# Add value labels
for i, (label, speed) in enumerate(zip(size_labels, speedup)):
    ax3.text(i, speed + 0.3, f'{speed:.1f}×', ha='center', fontsize=9, fontweight='bold')

# 4. Memory Usage
ax4 = plt.subplot(2, 3, 4)
bars5 = ax4.bar(size_labels, memory_usage, color='#A29BFE', alpha=0.8, edgecolor='black', linewidth=1.5)

ax4.set_xlabel('Matrix Size', fontsize=11, fontweight='bold')
ax4.set_ylabel('Memory Usage (MiB)', fontsize=11, fontweight='bold')
ax4.set_title('GPU Buffer Memory Allocation', fontsize=12, fontweight='bold')
ax4.set_xticklabels(size_labels, rotation=45, ha='right')
ax4.set_yscale('log')
ax4.grid(axis='y', alpha=0.3)

# Add value labels
for bar in bars5:
    height = bar.get_height()
    ax4.text(bar.get_x() + bar.get_width()/2., height,
            f'{height:.0f}',
            ha='center', va='bottom', fontsize=9, fontweight='bold')

# 5. GPU Overhead Analysis
ax5 = plt.subplot(2, 3, 5)
bars6 = ax5.bar(x - width/2, gpu_kernel, width, label='Kernel Time', color='#00B894', alpha=0.8)
bars7 = ax5.bar(x + width/2, gpu_overhead, width, label='Overhead', color='#FDCB6E', alpha=0.8)

ax5.set_xlabel('Matrix Size', fontsize=11, fontweight='bold')
ax5.set_ylabel('Time (ms)', fontsize=11, fontweight='bold')
ax5.set_title('GPU Kernel Time vs. Overhead', fontsize=12, fontweight='bold')
ax5.set_xticks(x)
ax5.set_xticklabels(size_labels, rotation=45, ha='right')
ax5.set_yscale('log')
ax5.legend(fontsize=10)
ax5.grid(axis='y', alpha=0.3)

# 6. Efficiency Ratio (GPU GFLOPS / CPU GFLOPS)
ax6 = plt.subplot(2, 3, 6)
efficiency_ratio = [gpu_gflops[i] / cpu_gflops[i] for i in range(len(cpu_gflops))]
line2 = ax6.plot(size_labels, efficiency_ratio, marker='s', linewidth=2.5, markersize=8,
                 color='#0984E3', label='GPU Efficiency Ratio')
ax6.fill_between(range(len(size_labels)), efficiency_ratio, alpha=0.3, color='#0984E3')

ax6.set_xlabel('Matrix Size', fontsize=11, fontweight='bold')
ax6.set_ylabel('Efficiency Ratio (×)', fontsize=11, fontweight='bold')
ax6.set_title('GPU vs CPU GFLOPS Efficiency Ratio', fontsize=12, fontweight='bold')
ax6.grid(True, alpha=0.3)
ax6.set_ylim(0, max(efficiency_ratio) + 1)

# Add value labels
for i, (label, ratio) in enumerate(zip(size_labels, efficiency_ratio)):
    ax6.text(i, ratio + 0.2, f'{ratio:.1f}×', ha='center', fontsize=9, fontweight='bold')

# Overall title
fig.suptitle('Apple Silicon CPU vs GPU Matrix Multiplication Benchmark Analysis', 
             fontsize=14, fontweight='bold', y=0.995)

plt.tight_layout()
plt.savefig('benchmark_analysis.png', dpi=150, bbox_inches='tight')
print("✓ Saved: benchmark_analysis.png")

# Create a second figure with additional analysis
fig2 = plt.figure(figsize=(14, 10))

# 1. Total Execution Time Comparison (Linear Scale)
ax7 = plt.subplot(2, 2, 1)
ax7.plot(size_labels, cpu_times, marker='o', linewidth=2.5, markersize=8, 
         label='CPU Parallel', color=cpu_color)
ax7.plot(size_labels, gpu_times, marker='s', linewidth=2.5, markersize=8,
         label='GPU Total', color=gpu_color)
ax7.set_xlabel('Matrix Size', fontsize=11, fontweight='bold')
ax7.set_ylabel('Execution Time (ms)', fontsize=11, fontweight='bold')
ax7.set_title('Total Execution Time Trend', fontsize=12, fontweight='bold')
ax7.legend(fontsize=10)
ax7.grid(True, alpha=0.3)
ax7.set_yscale('log')

# 2. Scaling Analysis
ax8 = plt.subplot(2, 2, 2)
cpu_scaling = [cpu_times[i] / cpu_times[0] for i in range(len(cpu_times))]
gpu_scaling = [gpu_times[i] / gpu_times[0] for i in range(len(gpu_times))]
expected_scaling = [(size / 256)**3 / 1000 for size in matrix_sizes]

ax8.plot(size_labels, cpu_scaling, marker='o', linewidth=2.5, markersize=8,
         label='CPU Scaling', color=cpu_color)
ax8.plot(size_labels, gpu_scaling, marker='s', linewidth=2.5, markersize=8,
         label='GPU Scaling', color=gpu_color)
ax8.plot(size_labels, expected_scaling, marker='^', linewidth=2, markersize=7,
         linestyle='--', label='O(N³) Theoretical', color='gray', alpha=0.7)
ax8.set_xlabel('Matrix Size', fontsize=11, fontweight='bold')
ax8.set_ylabel('Relative Scaling Factor', fontsize=11, fontweight='bold')
ax8.set_title('Performance Scaling Analysis', fontsize=12, fontweight='bold')
ax8.legend(fontsize=10)
ax8.grid(True, alpha=0.3)
ax8.set_yscale('log')

# 3. Performance per GB/s (Intensity Analysis)
ax9 = plt.subplot(2, 2, 3)
# Approximate memory bandwidth utilization
# Matrix mult: 2N^3 ops, needs 3N^2 reads from memory
memory_operations = [3 * size * size * 4 / 1024 / 1024 for size in matrix_sizes]  # MB transferred
compute_intensity = [2 * size * size * size / (3 * size * size * 4) for size in matrix_sizes]  # ops per byte

ax9.bar(x, compute_intensity, color='#DDA15E', alpha=0.8, edgecolor='black', linewidth=1.5)
ax9.set_xlabel('Matrix Size', fontsize=11, fontweight='bold')
ax9.set_ylabel('Operations per Byte', fontsize=11, fontweight='bold')
ax9.set_title('Compute Intensity (Ops/Byte)', fontsize=12, fontweight='bold')
ax9.set_xticks(x)
ax9.set_xticklabels(size_labels, rotation=45, ha='right')
ax9.grid(axis='y', alpha=0.3)

# Add value labels
for i, bar in enumerate(ax9.containers[0]):
    height = bar.get_height()
    ax9.text(bar.get_x() + bar.get_width()/2., height,
            f'{height:.0f}',
            ha='center', va='bottom', fontsize=9)

# 4. Performance Summary Table as Text
ax10 = plt.subplot(2, 2, 4)
ax10.axis('off')

# Create summary statistics
summary_text = """
╔═══════════════════════════════════════════════════════════╗
║          BENCHMARK SUMMARY STATISTICS                    ║
╚═══════════════════════════════════════════════════════════╝

Peak Performance:
  • CPU GFLOPS:     41.67 GFLOPS @ 4096×4096
  • GPU GFLOPS:    487.61 GFLOPS @ 4096×4096
  • GPU Efficiency: 11.7× better

Extreme Scale (8192×8192):
  • CPU Time:       29,562.92 ms (~29.6 seconds)
  • GPU Time:        3,042.45 ms (~3.0 seconds)
  • Speedup:        9.7×

Memory Analysis:
  • Max Allocation:  768 MiB (8192×8192)
  • Constant Ratio:  3N² × 4 bytes (CPU & GPU identical)
  • Per-matrix:      256 MiB @ 8192

Optimal Operating Point:
  • Matrix Size:     4096×4096
  • GPU Speedup:     11.0×
  • GPU GFLOPS:      487.61 GFLOPS
  • Overhead %:      6.3%

Practical Crossover:
  • Min Size for GPU: ~256×256 (1.4× faster)
  • Sweet Spot:       1024-4096 (4-11× faster)
  • Scaling Break:    8192+ (memory bandwidth limited)
"""

ax10.text(0.05, 0.95, summary_text, transform=ax10.transAxes,
         fontsize=9, verticalalignment='top', family='monospace',
         bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.3))

fig2.suptitle('Apple Silicon Benchmark - Detailed Performance Analysis', 
             fontsize=14, fontweight='bold', y=0.995)

plt.tight_layout()
plt.savefig('benchmark_detailed_analysis.png', dpi=150, bbox_inches='tight')
print("✓ Saved: benchmark_detailed_analysis.png")

# Create a simple comparison chart
fig3, ax = plt.subplots(figsize=(12, 7))

x_pos = np.arange(len(size_labels))
width = 0.35

# Create the bar chart
bars1 = ax.bar(x_pos - width/2, cpu_times, width, label='CPU Parallel', 
               color='#FF6B6B', alpha=0.85, edgecolor='black', linewidth=1.2)
bars2 = ax.bar(x_pos + width/2, gpu_times, width, label='GPU Kernel', 
               color='#4ECDC4', alpha=0.85, edgecolor='black', linewidth=1.2)

ax.set_xlabel('Matrix Size', fontsize=13, fontweight='bold')
ax.set_ylabel('Execution Time (ms)', fontsize=13, fontweight='bold')
ax.set_title('GPU vs CPU Performance: Execution Time Comparison', 
             fontsize=14, fontweight='bold', pad=20)
ax.set_xticks(x_pos)
ax.set_xticklabels(size_labels, fontsize=11)
ax.set_yscale('log')
ax.legend(fontsize=12, loc='upper left')
ax.grid(axis='y', alpha=0.3, linestyle='--')

# Add speedup annotations
for i, (cpu, gpu, speed) in enumerate(zip(cpu_times, gpu_times, speedup)):
    ax.text(i, max(cpu, gpu) * 2, f'{speed:.1f}×', ha='center', 
           fontsize=11, fontweight='bold', 
           bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.7))

plt.tight_layout()
plt.savefig('benchmark_simple_comparison.png', dpi=150, bbox_inches='tight')
print("✓ Saved: benchmark_simple_comparison.png")

print("\n✓ All graphs generated successfully!")
print("\nGenerated files:")
print("  1. benchmark_analysis.png - Comprehensive 6-panel analysis")
print("  2. benchmark_detailed_analysis.png - Detailed scaling and intensity analysis")
print("  3. benchmark_simple_comparison.png - Simple execution time comparison")
