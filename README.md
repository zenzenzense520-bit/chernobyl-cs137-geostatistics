# Chernobyl Cs-137 Geostatistics (1987 UKCEH 60 km Radial Zone)

1986 年切尔诺贝利核事故 60 km 径向监测网 Cs-137 土壤沉降空间结构辨析、多模型克里金插值（OK / UK / KED / IK）与超标风险概率制图开源复现工程。

## 1. 项目结构

- `src/chernobyl/`：核心地统计学算法与绘图流水线
  - `config.py`：全局参数、阈值（1 与 15 Ci/km²）与网格配置
  - `data.py`：UKCEH 1987 极坐标数据读取、局部等距平面坐标转换与数据质量审计
  - `variography.py`：实验半变异函数、球状/指数/高斯理论模型拟合、15° 步长几何各向异性椭圆估计
  - `kriging.py`：普通克里金（OK）、一阶趋势泛克里金（UK）、离源距离对数衰减外部漂移克里金（KED）、简单克里金（SK）与对数正态无偏反变换
  - `methods.py`：“4 种克里金 + 2 种确定性（IDW / RBF 薄板样条）”统一调用接口
  - `validation.py`：严格五折样本外交叉验证（5-Fold CV）与解析分块矩阵求逆留一法（LOOCV）
  - `plotting/`：12 幅高分辨率学术诊断图与结果图绘制模块
  - `pipeline.py`：端到端一键执行入口
- `scripts/`
  - `run_analysis.sh`：一键运行地统计学分析与出图
  - `build_ppt.py`：自动生成 15 页 16:9 期末汇报 PPT（`.pptx`）
  - `build_docs.py`：自动生成 8 分 35 秒逐句卡秒演讲稿（`.md` / `.docx`）与期末专题论文（`.docx`）
- `data/raw/ukceh_chernobyl_1987/`：UKCEH / NERC EIDC 官方数据集 CSV 与元数据（DOI: `10.5285/a408ac9d-763e-4f4c-ba72-73bc2d1f596d`）
- `outputs/`：交叉验证指标表（`tables/cross_validation.md`）与全量定量摘要（`analysis_summary.json`）

## 2. 快速复现

```bash
uv sync
PYTHONPATH=src uv run python -m chernobyl.pipeline
uv run python scripts/build_ppt.py
uv run python scripts/build_docs.py
```
