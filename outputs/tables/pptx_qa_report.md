# PPTX 自动化质量审计报告 (nature-paper2ppt QA Gate)

- **目标文件**：`切尔诺贝利Cs137_地统计学期末汇报.pptx`
- **总页数**：15 页 (画布尺寸 13.333 × 7.500 in)
- **审美与排版契约**：Nature / Paul Tol 语义色板 + 结论式主标题 + 5 种交替视觉版式 + 300 DPI 带 `a,b,c` 标签科研图

| 页码 | 版式类型 | 图形数 | 图片数 | 越界检查 | 文本容量检查 | 状态 |
|---:|---|---:|---:|---|---|---|
| P01 | Opener / Hero Cover | 10 | 1 | 通过 (0 越界) | 通过 (精炼) | **PASS** |
| P02 | Timeline + Historical Grid | 26 | 0 | 通过 (0 越界) | 通过 (精炼) | **PASS** |
| P03 | Figure-Left + Physical Mechanism | 22 | 1 | 通过 (0 越界) | 通过 (精炼) | **PASS** |
| P04 | Map + Data Audit Table | 14 | 1 | 通过 (0 越界) | 通过 (精炼) | **PASS** |
| P05 | 4-Panel EDA + Stat Rail | 17 | 1 | 通过 (0 越界) | 通过 (精炼) | **PASS** |
| P06 | 4-Panel Drift + Theory Contrast | 17 | 1 | 通过 (0 越界) | 通过 (精炼) | **PASS** |
| P07 | Hero Polar Comparison (75% visual) | 14 | 1 | 通过 (0 越界) | 通过 (精炼) | **PASS** |
| P08 | Process-Wide 4-Step Variogram | 14 | 2 | 通过 (0 越界) | 通过 (精炼) | **PASS** |
| P09 | Method Matrix Table + Dual Cards | 16 | 0 | 通过 (0 越界) | 通过 (精炼) | **PASS** |
| P10 | Hero 6-Panel Surface Comparison | 13 | 1 | 通过 (0 越界) | 通过 (精炼) | **PASS** |
| P11 | Side-by-Side Zoom Ablation | 13 | 1 | 通过 (0 越界) | 通过 (精炼) | **PASS** |
| P12 | Full-Width 3-Panel Risk & Uncertainty | 17 | 1 | 通过 (0 越界) | 通过 (精炼) | **PASS** |
| P13 | Quantitative Bar + CV Table | 17 | 1 | 通过 (0 越界) | 通过 (精炼) | **PASS** |
| P14 | Synthesis + Scatter Evidence | 16 | 1 | 通过 (0 越界) | 通过 (精炼) | **PASS** |
| P15 | References + Closing Banner | 13 | 0 | 通过 (0 越界) | 通过 (精炼) | **PASS** |

## 审计总结：发现高危越界/溢出缺陷 0 处（全部 15 页通过交付门禁）
