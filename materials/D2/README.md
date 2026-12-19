# D2 回声仿真与误码率

小组结课汇报交付，2026 年 12 月 8 日。

## 报告与汇报

- [第二次联调最终对照与分析](06_second_online_comparison/README.md) 汇总 C 两条单路记录、D1 四条逐路记录及完整帧仿真。附 [PPT 用图](06_second_online_comparison/ppt_comparison.zh-CN.png) 和 [中文对照表](06_second_online_comparison/comparison.zh-CN.csv)。
- [报告第 4.5 节](report_4_5.md) 包含方法、对照结果和实录复核，可并入总报告。
- [PPT 第 12–13 页用图及两分钟讲稿](talk_notes.md) 包含图件选择、口播和答问。

## 实验材料

| 实验 | 材料 |
|---|---|
| 白噪声基线和教室对照 | [说明](01_bpsk_baseline/summary.md) · [图](01_bpsk_baseline/result_D2_ber_room_awgn_v1.png) · [CSV](01_bpsk_baseline/result_D2_ber_room_awgn_v1.csv) |
| 固定相位校正 | [说明](02_phase_diagnostic/summary.md) · [I/Q 判决点图](02_phase_diagnostic/result_D2_phase_diagnostic_v1.png) · [CSV](02_phase_diagnostic/result_D2_phase_diagnostic_v1.csv) |
| 信噪比与符号速率扫描 | [说明](03_ber_sweeps/summary.md) · [信噪比图](03_ber_sweeps/result_D2_ber_vs_snr_v1.png) · [速率图](03_ber_sweeps/result_D2_ber_vs_baud_v1.png) · [CSV](03_ber_sweeps/result_D2_ber_sweeps_v1.csv) |
| 保护间隔与频域均衡 | [说明和对比表](04_echo_mitigation/summary.md) · [对比图](04_echo_mitigation/result_D2_echo_mitigation_v1.png) · [CSV](04_echo_mitigation/result_D2_echo_mitigation_v1.csv) |
| 归档录音复核 | [说明](05_recording_check/summary.md) · [CSV](05_recording_check/result_D2_recording_check_v1.csv) |
| 第二次联调仿真与实录对照 | [分析](06_second_online_comparison/README.md) · [16:9 图](06_second_online_comparison/ppt_comparison.zh-CN.png) · [六条逐路记录](06_second_online_comparison/comparison.zh-CN.csv) |

各仿真图随附 300 dpi PNG 和 PDF。各实验的说明页另有参数、复现命令和报告草稿。录音复核用表格记录前导检测、CRC 与可计算的载荷误码。

## 一键复现

在小组仓库根目录使用已安装 [项目依赖](../../requirements.txt) 的 Python 3.10 或更新版本。在本机 PowerShell 运行以下命令。

~~~powershell
& .\.venv\Scripts\python.exe -X utf8 -m D2_isi.run_all
~~~

[一键脚本](../../D2_isi/run_all.py) 依次生成五组实验的 5 份 CSV 和 5 张图，每张图同时输出 PNG、PDF。成功后在仓库同级的 D2_reproduced 下生成独立的 run 目录。传入 --output-dir 可选用其他输出父目录。整个流程使用归档数据在本地运行。

第二次联调的补充对照用完整通信帧独立复现，使用下列命令，输出到 06_second_online_comparison。

~~~powershell
& .\.venv\Scripts\python.exe -B -X utf8 -m D2_isi.second_online_comparison
~~~

## 输入来源

- [A 的教室冲激响应](inputs/classroom_pos1_new_take1_aligned_ir.npy) 来自 A_Role_FINAL_v3_COMPLETE_2026-12-04，教室位置 1、试次 1。文件为 48 kHz、144,240 点的实数组，主峰索引 240（5 ms）。SHA-256 为 339d8d42dd495464e2b4de60736ec8e3ff3cbbf8e7931a273497781960cc64ea。一键脚本在运行前校验此文件。
- 实录复核使用 C 的 [原始录音清单](../../data/raw/C/recordings_manifest.csv) 下的 0.3 m 和 2.0 m 样本，以及 [OUC 发送参考](../C/06_tools/tx/1204_C_OUC_v1.json)。教室模型和宿舍录音分别支持仿真对照与接收流程复核。
