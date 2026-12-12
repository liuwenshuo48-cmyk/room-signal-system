# 成员 B：卷积混响与均衡

曹静雯 | v2 | 2026-12-12

本目录仅包含基于成员A实测冲激响应的正式实验及补充复核，不包含前期假冲激响应测试。作为12月11日首版成果提交审核，已完成12月18日核心技术内容。

## 成果
- 教室、走廊混响音频：均17.190313秒；原声14.185333秒。
- RT60（T10外推）：教室0.717826秒，走廊0.840679秒（长17.11%）。
- 最终四组统一SNR见下表；旧CSV和参数扫描图仅保留为历史实验记录。
- 正则化参数扫描和20 dB人工白噪声对照为基于实测IR的正式均衡实验补充，人工噪声不属于实测环境噪声。

## 运行方式
在小组仓库根目录，使用 Python 3.10+（原实验3.11.9），安装仓库已有依赖：

```bash
python -m pip install -r requirements.txt
python B_reverb/check_real_ir.py
python B_reverb/reverb_real.py
python B_reverb/spectrum_real.py
python B_reverb/rt60_real.py
python B_reverb/equalization_real.py
python B_reverb/check_alignment.py
python B_reverb/evaluate_snr_final.py
```

依赖仓库已有 `common/constants.py` 中的 FS；不修改公共代码。各脚本的输入路径已统一到 `B_reverb/inputs/` 中的固定实验输入快照，数值算法未修改。复跑前备份 `real_v1/`，因为脚本会覆盖同名结果。

## 目录
- `inputs/`：格式化干声及A交付IR依赖快照（保留数据来源）。
- `real_v1/`：正式实验输出、原始数值、播放音频、高清图，`equalization/controlled_noise/` 单独保存受控加噪对照。
- `evidence/`：正式实验终端截图（Figure09–14）。
- 仓库 `figs/B/`：汇报图；`materials/B/`：四项实验六项素材及个人报告。部分高清图根据已上传原始数据重绘；原有数值结果不修改。

## 注意
T10是早期衰减外推；后段残余能量导致T30不可靠。SNR为已知IR离线恢复、参考原声幅度匹配的评价，不代表实际空气传输。走廊第三次IR仅用于质量复核和逐次RT60分析，不纳入代表性平均。设备型号、距离、音量及实际课件页码待A/M确认；第三房间尚未提供。

## 上传
本包仅含 B_reverb、figs/B、materials/B 三个目录，解压后合并到已有小组仓库根目录，不上传ZIP本身，不替换全组README、common或其他成员目录。提交信息建议 `[B] 提交正式卷积混响、RT60和均衡成果`。

## 2026-12-12 终版 SNR（统一口径）

| 条件 | 均衡前 (dB) | 均衡后 (dB) | 提升 (dB) |
|---|---:|---:|---:|
| 教室（无额外噪声） | 1.0525 | 28.4647 | 27.4122 |
| 教室（20 dB人工加噪） | 1.0433 | 13.9557 | 12.9125 |
| 走廊（无额外噪声） | 1.6982 | 46.3045 | 44.6062 |
| 走廊（20 dB人工加噪） | 1.6827 | 15.1342 | 13.4516 |

四组均衡前后均以48 kHz原始干声为参考，分别在±100 ms内最大绝对互相关对齐、零填充至参考长度，并进行最小二乘幅度匹配（允许符号反转），按10log10(参考能量/重建误差能量)计算重建SNR。均衡前读取浮点NPY，均衡后读取已有PCM WAV。此为已知同一实测IR的离线卷积和逆滤波恢复，不代表空气传输实测性能；20 dB为人工白噪声输入条件。原声用于参数选择，未重新优化参数。

终版结果：`real_v1/snr_final/final_snr_comparison.csv`；图：`real_v1/snr_final/final_snr_comparison.png`；协议：`real_v1/snr_final/evaluation_protocol.txt`。旧 `equalization_summary.csv`、`equalization_full_results.csv`、`alignment_check.csv` 和原参数扫描/频谱图保留用于追溯，不作为终版均衡前后SNR对比。
