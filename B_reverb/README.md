# 成员 B：卷积混响与均衡

曹静雯 | v1 | 2026-12-08

本目录仅包含基于成员A实测冲激响应的正式实验及补充复核，不包含前期假冲激响应测试。作为12月11日首版成果提交审核，已完成12月18日核心技术内容。

## 成果
- 教室、走廊混响音频：均17.190313秒；原声14.185333秒。
- RT60（T10外推）：教室0.717826秒，走廊0.840679秒（长17.11%）。
- 无额外噪声的互相关对齐复核：教室重建SNR 1.0525 → 28.4647 dB；走廊1.6982 → 46.3045 dB。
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
```

依赖仓库已有 `common/constants.py` 中的 FS；不修改公共代码。各脚本的输入路径已统一到 `B_reverb/inputs/` 中的固定实验输入快照，数值算法未修改。复跑前备份 `real_v1/`，因为脚本会覆盖同名结果。

## 目录
- `inputs/`：格式化干声及A交付IR依赖快照（保留数据来源）。
- `real_v1/`：正式实验输出、原始数值、播放音频、高清图，`equalization/controlled_noise/` 单独保存受控加噪对照。
- `evidence/`：正式实验终端截图（Figure09–13）。
- 仓库 `figs/B/`：汇报图；`materials/B/`：四项实验六项素材及个人报告。部分高清图根据已上传原始数据重绘；原有数值结果不修改。

## 注意
T10是早期衰减外推；后段残余能量导致T30不可靠。SNR为已知IR离线恢复、参考原声幅度匹配的评价，不代表实际空气传输。走廊第三次IR仅用于质量复核和逐次RT60分析，不纳入代表性平均。设备型号、距离、音量及实际课件页码待A/M确认；第三房间尚未提供。

## 上传
本包仅含 B_reverb、figs/B、materials/B 三个目录，解压后合并到已有小组仓库根目录，不上传ZIP本身，不替换全组README、common或其他成员目录。提交信息建议 `[B] 提交正式卷积混响、RT60和均衡成果`。
