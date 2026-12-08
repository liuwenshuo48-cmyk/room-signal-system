# C / D1 / D2 双路离线联调

[English](JOINT_INTEGRATION.md)

在仓库根目录使用现有虚拟环境运行：

```powershell
.\.venv\Scripts\python.exe -X utf8 -m C_modem.joint_integration --output-dir "materials/C/12_joint_integration_packaged"
```

默认使用 D2 已上传的教室 IR，另设单位信道对照。完整六条 IR 实验需先在本地解压 A 的 `A_Role_FINAL_v3_COMPLETE_2026-12-04.zip`，再指定解压目录：

```powershell
.\.venv\Scripts\python.exe -X utf8 -m C_modem.joint_integration --ir-dir "E:\信号与系统\work\A_role_review_20261204_v3\A_Role_Final_Submission"
```

输入必须是已核验的 48 kHz 实数冲激响应，NPY 文件本身不存储采样率。六条输入的哈希记录于 `materials/C/12_joint_integration/results.json`；C 的交付中不重复复制 A 的数据。

链路复用 C 的发包、D1 的公共混合和滤波及稳健接收器、D2 的公共卷积、加噪和均衡函数。D1 的带宽参数是完整带宽：同步检测 2300 Hz，数据段 250 Hz。脚本检查单位信道下两路结果与 D1 原接收器一致，不改动其他成员的核心实现。

完整实验为七个信道（单位信道加六条实测 IR）、三种噪声条件（无附加噪声、30 dB、15 dB）、无噪声一次或加噪三次、两种方法、两个载波，共 **196 条逐路评估**。固定消息及噪声种子便于配对比较，并不是独立房间采样；改善前后使用同一条加噪波形。接收器不额外获得相位、时延或数据包位置。只有均衡器使用已知 IR。公共卷积函数会截断至输入长度，因此在输入末尾补零以保留卷积尾部。SNR 按完整补零波形计算，包含静音。

`trials.csv` 保留失败；未同步或无完整可比较载荷时 BER 留空。短消息的 CRC 通过比例不代表长序列误码率。`summary.md` / `summary.zh-CN.md` 给出配对汇总，`results.json` 记录参数及输入哈希。重跑会覆盖同名结果；要保留另一批次请指定新的 `--output-dir`。

这是一份供团队核对的离线联调结果，不能替代双路空气实测、未知 IR 均衡验证、队友复核或 M 验收。D2 的带保护间隔符号格式没有直接套入现有无保护间隔的数据包。
