[English](README.md) | 简体中文

# C原始声学录音

本批包含2026-12-04采集的25条未修改麦克风WAV及25份采集元数据：单声道、48 kHz、PCM16、每条15秒。音频包含手机OUC信号及前后环境声音，保留实际文件名和采集历史。

recordings_manifest.csv关联原文件、元数据、原音频内容摘要、用户报告条件及当前基线结果。24条条件已知；首次1204_C_d03_v1.wav精确距离未知，仅报告不超过1米，不能按文件名归入量定0.3米组。音量为近似滑块档位，原批/追加和失败均保留。

约50%音量下0.3/1/2米成功6/6、4/6、0/6；1米约30/50/70%成功3/3、4/6、3/3。1米/50%为两比较共用。条件载荷BER不等于帧成功率，不可用BER记空/null而非零。完整方法、质量和记录见C_modem/results/field_trials及materials/C/11_research_release。

使用materials/C/06_tools/tx/1204_C_OUC_v1.json发送参考。例如在仓库根目录：

```powershell
python -m C_modem.rx data/raw/C/1204_C_d03_v2.wav --reference materials/C/06_tools/tx/1204_C_OUC_v1.json --source acoustic --distance-m 0.3 --volume-percent 50
```

本次只是明确列出的C批次；根忽略规则保留，未来原始文件仍默认忽略，没有放开整个raw目录。每WAV约1.44 MB，小于团队10 MB阈值。12月4日交接ZIP仍是不含本次原音频追加的日期快照。
