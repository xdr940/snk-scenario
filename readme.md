# snk-scenario

snk-scenario是SNK的 **场景生成子系统**。根据 YAML 配置文件生成卫星星座、星间链路（ISL）、地面站（GS）、星地链路（GSL）等实体的 CZML 数据文件，用于在 Cesium 等三维地球平台上进行可视化展示与仿真推演，负责将抽象的星座/链路参数"翻译"为可直接加载的 CZML 场景文件。

---

## 目录

- [snk-scenario](#snk-scenario)
  - [目录](#目录)
  - [功能特性](#功能特性)
  - [目录结构](#目录结构)
  - [快速开始](#快速开始)
    - [1. 安装依赖：](#1-安装依赖)
    - [2. 设置环境变量](#2-设置环境变量)
    - [3. 构建单个场景](#3-构建单个场景)
    - [4. 批量生成场景](#4-批量生成场景)
    - [5. 场景数据输出](#5-场景数据输出)
  - [配置文件说明](#配置文件说明)
  - [许可证](#许可证)

---

## 功能特性

- **卫星星座生成**：支持从种子卫星（`seed_satellite`）、SGP 参数（`sgp`）或 TLE 种子（`seed_tle`）三种方式生成 Walker / 自定义构型的星座 TLE 与 CZML。
- **星间链路（ISL）生成**：区分 **轨内链路（intra-plane ISL, iISL）** 与 **轨间链路（inter-plane ISL, sISL）**，支持拓扑 motif 定义与链路可用性（reliable / 故障）调度。
- **地面站（GS）生成**：支持 `Buildings`、`Ships`、`Vehicles` 三种类型，自动完成经纬度到 ECEF 笛卡尔坐标的转换。
- **星地链路（GSL）生成**：基于可见性（elevation / access range）计算星地可见弧段，生成带时间间隔的链路。
- **移动平台（MS）与移动链路（MSL）**：支持移动卫星（`mSats`）与飞行器（`mAcfs`）等移动节点及对应链路。
- **模块化流水线**：`INIT → SATs → ISLs → GSes → GSLs` 分阶段执行，中间结果以 `lump.json` 统一记录。
- **多星座 / 多层支持**：单份配置可同时定义多个 `LAYER`，每个 layer 独立配置轨道、传感器、ISL、GSL 等参数。

---

## 目录结构

```
snk-scenario/
├── LICENSE                # MIT 许可证
├── readme.md              # 本文档
├── requirements.txt       # Python 依赖清单
├── run.sh                 # 一键批量执行脚本
├── configs/
│   ├── defaults/          # 地面站默认 JSON 定义
│   │   ├── gses1.json
│   │   └── gses2.json
│   └── toys/              # 示例场景配置（toy1~toy4）
│       ├── toy1.yaml
│       ├── toy2.yaml
│       ├── toy3.yaml
│       └── toy4.yaml
├── entity/                # 实体类与 CZML 模板
│   ├── __init__.py
│   ├── templates.py       # 各类实体的 CZML 模板
│   ├── objectives.py      # 实体类定义（ISL/GSL/GroundStation/MobileStation 等）
│   └── lumps.py           # lump 汇总数据结构
└── scripts/               # 处理流水线脚本
    ├── INIT.py            # 初始化输出目录与 lump.json
    ├── SATs.py            # 星座（卫星）生成
    ├── ISLs.py            # 星间链路生成
    ├── GSes.py            # 地面站生成
    └── GSLs.py            # 星地链路生成
```



---

## 快速开始

### 1. 安装依赖：

```bash
pip install -r requirements.txt
```

> 注意1 ：`torch==2.7.1+cu118` 需要 CUDA 11.8 环境，如无 GPU 可替换为 CPU 版本; 另外，snk-scenario的完整运行需要先安装snklib（python库），详情见 [snklib](https://github.com/xdr940/snklib)。

### 2. 设置环境变量

`run.sh` 中通过 `PYTHONPATH` 指定项目根目录，使 `scripts/` 能导入 `entity` 与 `snklib`：

```bash
export ROOT_DIR="/path/to/snk-scenario-dev/"
export PYTHONPATH="$ROOT_DIR:$PYTHONPATH"
```

### 3. 构建单个场景

按流水线顺序编辑`run.sh`文件执行（以 `toy1.yaml` 为例）：

```bash
# /bin/bash
# run.sh

ROOT_DIR="/path/to/snk-scenario-dev/"
export PYTHONPATH="$ROOT_DIR:$PYTHONPATH"


configs=(

"./configs/toys/toy1.yaml"
# "./configs/toys/toy2.yaml"
# "./configs/toys/toy3.yaml"
# "./configs/toys/toy4.yaml"

)
for config_path in  "${configs[@]}";do
	echo "config file:" $config_path
    python scripts/INIT.py  configs/toys/toy1.yaml
    python scripts/SATs.py  configs/toys/toy1.yaml
    python scripts/ISLs.py  configs/toys/toy1.yaml

done

```

### 4. 批量生成场景

```bash
bash run.sh
```

`run.sh` 会依次处理 `toy1~toy4` 四个示例场景配置。

> 说明：`run.sh` 中的 `scripts_space/` 目录名需与实际的 `scripts/` 目录保持一致（可按需修改脚本中的路径）。






### 5. 场景数据输出

运行完成后，`dump_path` 目录下会生成：

| 文件 | 说明 |
|------|------|
| `config.yaml` | 当前场景配置副本 |
| `lump.json` | 各阶段汇总数据（星座/传感器/ISL/GSL 等） |
| `<layer>_tle.txt` | 星座 TLE 星历文件 |
| `<layer>_sats.czml` | 卫星 CZML |
| `<layer>_isls.czml` | 星间链路 CZML |
| `gses.czml` | 地面站 CZML |
| `<layer>_gsls.czml` | 星地链路 CZML |

这些产生的场景数据 CZML 文件可通过snk-visualizer 导入，详情见[snk-visualizer](https://github.com/xdr940/snk-visualizer)

---


## 配置文件说明

**场景配置（`configs/toys/*.yaml`）**



| 字段 | 说明 |
|------|------|
| `root` | 项目根目录 |
| `dump_path` | 输出目录（保存生成的 CZML 等文件） |
| `start_time` / `end_time` | 场景起止时间（ISO 8601 格式） |
| `time_step` | 时间步长（秒） |
| `random_seed` | 随机种子 |
| `constellations` | 星座定义（可含多个 `LAYER`） |
| `gses` | 地面站配置文件路径 |

**星座层**

| 字段 | 说明 |
|------|------|
| `enable` | 是否启用该层 |
| `layer_idx` | 层索引 |
| `num_orbits` | 轨道面数 |
| `num_sats_per_orbit` | 每轨卫星数 |
| `phase_factor` | 相位因子（Walker 构型） |
| `raan_increment` | RAAN 增量 |
| `seed_satellite` | 种子卫星轨道参数（高度、倾角、近地点、平近点角、RAAN、偏心率） |
| `sat_model.gltf` | 卫星 3D 模型路径 |
| `sensor` | 传感器（rgba 颜色、elevation 仰角） |
| `ISL` | 星间链路配置（见下） |
| `GSL` | 星地链路配置（enable、起止时间、rgba） |

**ISL 配置**

| 字段 | 说明 |
|------|------|
| `enable` | 是否启用 ISL |
| `circuit` | 是否环形闭合 |
| `motif` | 拓扑 motif（`gtemp`、`p1` 定义轨内/轨间连接模式） |
| `iISL` | 轨内链路（rgba、可用性 `scheme`） |
| `sISL` | 轨间链路（rgba、可用性 `scheme`） |

**地面站配置（`configs/defaults/*.json`）**

每个地面站对象：

| 字段 | 说明 |
|------|------|
| `name` | 名称 |
| `id` | 唯一标识 |
| `type` | 类型（`Buildings` / `Ships` / `Vehicles`） |
| `location` | 经纬度 `[lat, lon]` |
| `gsl` | 关联的链路层 `{ "layer": ["LAYER0"] }` |

---






## 许可证

本项目采用 [MIT License](LICENSE)。

Copyright (c) 2026 wxt
