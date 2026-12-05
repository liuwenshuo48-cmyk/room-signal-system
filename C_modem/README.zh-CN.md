[English](README.md) | 简体中文

# 成员C：声学调制、同步与评估

**版本：**2026-12-04，科研呈现v2。默认文档为英文，本中文版包含一致的当前事实。双语范围仅限C；团队主README及A、B、D1、D2的工作文件不在本次修改范围内。

## 从这里开始

- `DELIVERY_CHECKLIST.zh-CN.md`：12月8日验收及尚待完成的正式交接。
- `../materials/C/11_research_release/README.zh-CN.md`：科研图、图注、方法及双语报告。
- `../materials/C/06_tools/README.zh-CN.md`：手机播放、电脑录音和试验记录。
- `../materials/C/08_distance/summary.zh-CN.md`及`09_volume/summary.zh-CN.md`：全部原批和追加实测。

## 已核实的状态

| 工作 | 证据与当前状态 |
|---|---|
| 12月8日技术要求 | 本地完成：模拟调制解调、相位响应及公共调制解调初版 |
| 数字软件通路 | UTF-8、组帧、CRC及相干BPSK；32组、32768比特零错误 |
| 自动同步 | 前导检测及固定相位校正；90组预设仿真通过，7类无效输入被拒绝 |
| 真实短文字传输 | 手机播放、电脑录音，0.3米成功恢复OUC |
| 约50%音量距离组 | 0.3米6/6成功，1米4/6，2米0/6 |
| 1米音量组 | 约30%为3/3，50%为4/6，70%为3/3 |
| 数据清单 | 24条已知条件独立录音，另有首次距离未精确确定的一条 |
| 正式交付 | 尚未提交推送、完成团队交接并由M验收；本地完成不等于外部验收 |

1米/50%的6条由两组比较共用，不能重复计数。所有原始失败均在账本中保留；仅选后三条的成功表是明确的子集，不替代全部六次结论。

## 使用项目环境复跑

在仓库根目录PowerShell执行：

```powershell
.\.venv\Scripts\python.exe -m C_modem.check_bpsk
.\.venv\Scripts\python.exe -m C_modem.check_frames
.\.venv\Scripts\python.exe -m C_modem.check_sync
.\.venv\Scripts\python.exe -m C_modem.check_field_tools
```

测试不会打开麦克风。依赖沿用团队requirements.txt；环境、缓存和临时文件均应放在指定E盘工作区。

| 实验 | 复跑模块 | 结果 |
|---|---|---|
| 双音完整相位周期 | `C_modem.phase_experiment` | `materials/C/01_phase/` |
| UTF-8文字及PCM16文件往返 | `C_modem.text_loopback` | `02_text_loopback/` |
| 延迟、相位、白噪声同步仿真 | `C_modem.sync_demo`、`C_modem.check_sync` | `03_sync/` |
| 440 Hz模拟、相位、频偏实验 | `C_modem.analog_experiment` | `04_analog/` |
| 矩形与Hann平滑BPSK | `C_modem.pulse_experiment` | `05_pulse/` |
| 冻结数据的双语科研图 | `C_modem.research_figures --language both --mode both` | `11_research_release/figures/` |

早期实验模块的数值行为保留；v2科研图以新绘图器为准。旧图文件名作为兼容入口，指向对应的优化组合图。

## 给D1、D2的接口

common/modem.py实现text_to_bits、bits_to_text、build_frame、parse_frame、modulate、demodulate，保持仓库签名。公共demodulate要求输入包含完整符号、从第一个符号起点对齐、载波同频同相；自动前导及固定相位估计由C_modem.sync.receive_packet在外层完成。

```python
import numpy as np
from common.constants import FS, FC1, BAUD
from common.modem import modulate, demodulate
bits = np.array([0, 1, 1, 0], dtype=np.int8)
wave = modulate(bits, FC1, BAUD, FS)
assert np.array_equal(bits, demodulate(wave, FC1, BAUD, FS))
```

协议细节和严格解析规则见11_research_release/METHODS.zh-CN.md。CRC与通信前导细节是C的本地实现补充，仍需M纳入共享接口文档。

## 采集与统计

tx生成版本化WAV和参考JSON；仅手动运行record时开启麦克风；rx完成解码并记录一次分析，rx --summary重建汇总。原始录音在Git忽略的data/raw/C；同一音频重解不算新增独立录音。

参考仅用于解码后的载荷评估，不参与定位或判决。CRC失败但可对齐的完整载荷仍计入BER；未同步、参考窗口不完整、无参考或空载荷的BER为不可用，不记为零。

## 后续工作与边界

12月8日技术内容已在本地完成。团队推送及通知、D1/D2接入、M核对、课件本体页码确认、配合S录制成功演示视频及全组整合仍待完成。A的48 kHz真实冲激响应及测量条件用于后续D2房间仿真，不阻塞首个DDL。

当前接收器只校正固定相位，不持续跟踪频偏或采样时钟漂移。实测来自同一宿舍/设备，短载荷、样本较少。前导满幅、失败帧、录制顺序和批次差异均保留，结果不能证明普适最优音量或最大通信距离。
