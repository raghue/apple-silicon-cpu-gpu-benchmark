# 📊 Benchmark Visualizations

Complete visualization suite for Apple Silicon CPU vs GPU matrix multiplication benchmarks.

## 🎯 Quick Start

### View Graphs Immediately
```bash
# View static images (high-quality PNG)
open benchmark_analysis.png                  # Main 6-panel dashboard
open benchmark_detailed_analysis.png         # Scaling and intensity analysis
open benchmark_simple_comparison.png         # Simple comparison chart
```

### Interactive Dashboard (Recommended)
```bash
# Open in browser - no server required
open benchmark_dashboard.html

# Or serve locally with Python
python3 -m http.server 8000
# Visit: http://localhost:8000/benchmark_dashboard.html
```

## 📁 Visualization Files

| File | Size | Type | Purpose |
|------|------|------|---------|
| `benchmark_analysis.png` | 260 KB | PNG | 6-panel comprehensive analysis (1) |
| `benchmark_detailed_analysis.png` | 299 KB | PNG | Scaling analysis + statistics (2) |
| `benchmark_simple_comparison.png` | 69 KB | PNG | Simple execution time chart (3) |
| `benchmark_dashboard.html` | 18 KB | HTML | Interactive web dashboard (4) |
| `generate_graphs.py` | 12 KB | Python | Graph generation script |
| `VISUALIZATION_GUIDE.md` | 5.8 KB | Markdown | Complete interpretation guide |

## 🎨 What Each Visualization Shows

### 1️⃣ Main Analysis Dashboard (`benchmark_analysis.png`)
Six complementary visualizations:
- **Execution Time (Log Scale)**: CPU vs GPU performance comparison
- **GFLOPS Performance**: Computational efficiency metrics
- **GPU Speedup Ratio**: How much faster GPU is vs CPU
- **Memory Usage**: Buffer allocation for each matrix size
- **GPU Overhead Analysis**: Kernel time vs synchronization overhead
- **Efficiency Ratio**: GPU GFLOPS relative to CPU GFLOPS

### 2️⃣ Detailed Analysis (`benchmark_detailed_analysis.png`)
In-depth performance analysis:
- **Total Execution Time Trends**: CPU and GPU scaling patterns
- **Performance Scaling Analysis**: Actual vs theoretical O(N³) complexity
- **Compute Intensity**: Operations per byte (memory efficiency indicator)
- **Performance Summary**: Key statistics in tabular format

### 3️⃣ Simple Comparison (`benchmark_simple_comparison.png`)
Clean, presentation-ready chart:
- Bars for CPU and GPU execution time
- Speedup annotations showing GPU advantage
- Logarithmic scale to handle wide range

### 4️⃣ Interactive Dashboard (`benchmark_dashboard.html`)
Browser-based interactive visualizations:
- **6 Interactive Charts**: Hover for details, zoom, pan
- **Key Metrics Cards**: Peak speedup, optimal size, crossover point
- **Performance Table**: Complete benchmark data in table format
- **Responsive Design**: Works on desktop, tablet, mobile

## 📈 Data Visualized

All graphs show results for 6 matrix sizes:

| Size | CPU Time | GPU Time | Speedup | CPU GFLOPS | GPU GFLOPS | Memory |
|------|----------|----------|---------|-----------|-----------|--------|
| 256×256 | 1.53 ms | 0.29 ms | 5.3× | 21.90 | 117.27 | 0.8 MiB |
| 512×512 | 9.34 ms | 1.84 ms | 5.1× | 28.74 | 146.31 | 3.0 MiB |
| 1024×1024 | 60.10 ms | 14.98 ms | 4.0× | 35.73 | 143.34 | 12.0 MiB |
| 2048×2048 | 413.30 ms | 48.70 ms | 8.5× | 41.57 | 352.76 | 48.0 MiB |
| 4096×4096 | 3,298.33 ms | 281.86 ms | 11.7× | 41.67 | 487.61 | 192.0 MiB |
| 8192×8192 | 29,562.92 ms | 3,042.45 ms | 9.7× | 37.19 | 361.39 | 768.0 MiB |

## 💡 Key Insights from Visualizations

### Performance Scaling
- GPU advantage increases with matrix size, peaking at 4096×4096
- Both CPU and GPU follow O(N³) complexity as expected
- Memory bandwidth becomes limiting factor at extreme scales (8192+)

### Efficiency
- GPU peaks at 487.61 GFLOPS (4096×4096)
- CPU plateaus at ~41 GFLOPS
- 11.7× efficiency gain at optimal size

### Overhead Analysis
- GPU overhead highest at small sizes (81% at 256×256)
- Becomes negligible at large sizes (6% at 4096+)
- Justifies persistent Metal contexts in production

### Practical Recommendations
- 🟢 **GPU Recommended**: 512×512 and larger
- 🟡 **GPU Optional**: 256×256 (small advantage)
- 🔴 **CPU Acceptable**: Only for tiny matrices (<256×256)

## 🛠️ Regenerating Graphs

After running new benchmarks, regenerate visualizations:

```bash
# Requires matplotlib and numpy
pip3 install matplotlib numpy

# Generate graphs
python3 generate_graphs.py

# Output: benchmark_analysis.png, benchmark_detailed_analysis.png, benchmark_simple_comparison.png
```

## 📋 Integration Guide

### For Reports/Documents
1. Use **`benchmark_simple_comparison.png`** for quick reference
2. Use **`benchmark_analysis.png`** for detailed analysis
3. See **`EXECUTIVE_REPORT.md`** for context

### For Presentations
1. Use **`benchmark_dashboard.html`** for live demos
2. Use **`benchmark_analysis.png`** for slides
3. Reference **`VISUALIZATION_GUIDE.md`** for talking points

### For Web
1. Host **`benchmark_dashboard.html`** on any web server
2. No backend required (all static files)
3. Fully responsive and mobile-friendly

### For Automation
1. Use `generate_graphs.py` to regenerate after new benchmarks
2. Customize colors/styling in the Python script
3. Export tables from interactive dashboard

## 🔍 Chart Details

### Color Scheme
- **CPU Performance**: Coral Red (#FF6B6B)
- **GPU Performance**: Turquoise (#4ECDC4)
- **Speedup**: Dark Red (#FF7675)
- **Memory**: Purple (#A29BFE)
- **Kernel/Efficiency**: Cyan/Blue shades

### Scales
- **Execution Time**: Logarithmic (handles 0.29ms to 29,562ms range)
- **GFLOPS**: Linear (shows efficiency trends)
- **Speedup**: Linear (shows ratio improvement)
- **Memory**: Logarithmic (handles scaling)
- **Overhead**: Logarithmic (time analysis)

### Annotations
- Value labels on bars
- Speedup multipliers on comparison chart
- Summary statistics integrated into images

## 🚀 Use Cases

**Executive Summary**: Use `benchmark_simple_comparison.png` + summary statistics
**Technical Report**: Use `benchmark_analysis.png` + `EXECUTIVE_REPORT.md`
**Live Presentation**: Use `benchmark_dashboard.html`
**Academic Paper**: Use all PNG images + detailed analysis
**Internal Documentation**: Use interactive dashboard + VISUALIZATION_GUIDE.md
**Blog Post**: Use simple comparison + screenshots from dashboard

## ⚙️ Technical Specifications

- **Hardware**: 12-logical-core Apple Silicon with Metal GPU
- **Test Framework**: Go 1.23+ benchmark
- **Methodology**: 1 iteration, 0 warmups, deterministic inputs
- **Validation**: Float32 absolute tolerance 2×10⁻⁴
- **Resolution**: PNG graphs at 150 DPI (high-quality print)
- **Dashboard**: Chart.js 3.9.1, responsive CSS Grid

## 📞 Support

For questions about visualizations, see:
1. `VISUALIZATION_GUIDE.md` - Interpretation and insights
2. `EXECUTIVE_REPORT.md` - Business-focused analysis
3. Graph source code in `generate_graphs.py`

---

**Generated**: December 14, 2024  
**Benchmark Date**: December 14, 2024  
**Hardware**: Apple Silicon (12-core) with Metal GPU
