[English](report_4_3.md)

# 4.3 声波通信与同步

2026-12-09；成员 C 终版供稿 v1。下面“正文”可单独并入总报告 4.3；其余为对应图表、参数及依据。总报告图号由 M 统一。

## 正文

为验证同步解调条件并实现声学文字传输，本实验以48 kHz单声道采样，将440 Hz、幅度0.8的正弦信号调制至4 kHz。相位偏差取0°、30°、60°、90°时，恢复增益约为1、0.866、0.5、0，符合cos φ；1、5、20 Hz载频偏差产生对应拍频。另以矩形与平滑脉冲频谱对照说明带外能量变化。

数字链路采用UTF-8编码和50 baud BPSK，帧含前导、静音、同步字、长度及CRC-8。接收端相关定位前导，以同步字估计相位，再相干积分判决。30字节中英混合载荷的已同步PCM16内部往返无误；手机播放、电脑录音时成功恢复OUC。

宿舍实测约50%音量下，0.3、1、2 m各六次，CRC通过数为6、4、0；1 m下约30%、50%、70%音量分别通过3/3、4/6、3/3，所有失败均保留。

帧成功率与条件载荷BER分别统计，未同步或参考载荷窗口不完整时BER不可用。结果支持近距离短文字传输，不证明远距离、长序列可靠性；滑块音量非声压标定，环境、设备增益和时钟偏差仍可能影响接收。当前接收器仅校正单帧固定相位，未实现持续频偏跟踪；重复试次较少，不能据此确定最优音量或普适最大距离。

正文计数：去空白 488 个字符，其中汉字 316 个；不含本行、标题及后附材料。

## 一句话结论

宿舍、约 50% 手机音量下，0.3／1／2 m 各六次空气传输的 CRC 通过数为 6／4／0；0.3 m 试次满足方案的近距离短文字验收目标。

## 实验参数

| 项目 | 本实验设置 |
|---|---|
| 采样与文件 | 48 kHz、单声道；实录为 15 s PCM16 WAV |
| 模拟调制 | 440 Hz 正弦，数值幅度 0.8；4 kHz 载波；时长 4 s |
| 模拟解调 | 2 倍混频；6 阶 Butterworth SOS、1,200 Hz 双向低通；排除首尾各 1 s 后统计 |
| 相位／频偏条件 | 相位 0°、30°、60°、90°；本振偏差 +1、+5、+20 Hz |
| BPSK | 4 kHz、50 baud，每符号 960 个采样点；比特映射为 ±1 |
| 帧结构 | chirp 0.3 s＋静音 0.1 s＋16 bit 同步字＋8 bit 字节长度＋UTF-8 载荷＋CRC-8 |
| CRC | 多项式 0x07、初值 0、无反射、xorout＝0；覆盖长度字节与载荷 |
| 接收器 | 归一化前导相关阈值 0.35；同步字估计单帧常相位；相干积分判决，检查长度与 CRC |
| 内部完整文字证据 | `你好，房间！Hello, room!`，30 字节、272 bit 帧；已知起点相位，PCM16 往返零误码 |
| 空气发送载荷 | OUC，3 字节／24 bit 载荷、56 bit 帧；接收判决不使用期望文字 |
| 设备与环境 | iPhone 15 Pro 播放；Realtek(R) Audio 麦克风阵列录音；宿舍 |
| 距离／音量 | 0.3、1、2 m；手机滑块约 30%、50%、70%，未作声压标定 |
| 批次日期依据 | `1204_C` 录音批次标识；采集元数据未单独记录精确墙钟时间；本供稿编制于 2026-12-09 |
| 平滑对照 | 固定 512 bit、50 baud；961 点对称 Hann 核，约 20 ms；仅离线频谱与无噪声兼容检查 |

## 空气实测结果

| 约 50% 音量下距离 | 试次 | CRC 通过 | 可比较载荷误码／比特 | BER 不可用试次 |
|---|---:|---:|---:|---:|
| 0.3 m | 6 | 6 | 0/144 | 0 |
| 1 m | 6 | 4 | 0/120 | 1 |
| 2 m | 6 | 0 | 6/48 | 4 |

| 1 m 下约滑块音量 | 试次 | CRC 通过 |
|---|---:|---:|
| 30% | 3 | 3 |
| 50% | 6 | 4 |
| 70% | 3 | 3 |

50%／1 m 的六次试验在两类表中共用，不能相加作为独立样本。共有 24 条已知条件录音；另有一条精确距离未知的早期录音保留但不分配到距离组。CRC 或长度字段错误时，只要同步成立且已知载荷窗口完整，仍可计算条件载荷 BER；因此不能把 CRC 通过率与载荷 BER 互相替代。2 m 的 6/48 只涉及可比较载荷，不是全部失败试次的总体误码率。

## 对应图件

| 临时编号 | 内容 | 论文版文件 | 图注要点 |
|---|---|---|---|
| C-1 | 模拟调制的时域与频谱 | [PDF](11_research_release/figures/zh-CN/paper/Fig01_modulation.pdf) / [SVG](11_research_release/figures/zh-CN/paper/Fig01_modulation.svg) / [PNG](11_research_release/figures/zh-CN/paper/Fig01_modulation.png) | 440 Hz、4 kHz 的确定性仿真；谱线搬移至载波两侧。 |
| C-2 | 相位失配与恢复增益 | [PDF](11_research_release/figures/zh-CN/paper/Fig02_phase.pdf) / [SVG](11_research_release/figures/zh-CN/paper/Fig02_phase.svg) / [PNG](11_research_release/figures/zh-CN/paper/Fig02_phase.png) | 0°、30°、60°、90° 的模拟恢复结果与 cos φ 对照。 |
| C-3 | 载频偏差与拍频 | [PDF](11_research_release/figures/zh-CN/paper/Fig03_frequency_offset.pdf) / [SVG](11_research_release/figures/zh-CN/paper/Fig03_frequency_offset.svg) / [PNG](11_research_release/figures/zh-CN/paper/Fig03_frequency_offset.png) | +1、+5、+20 Hz 本振偏差产生相应带符号拍频；不表示已实现频偏补偿。 |
| C-4 | 矩形与平滑脉冲频谱 | [PDF](11_research_release/figures/zh-CN/paper/Fig04_pulse_shaping.pdf) / [SVG](11_research_release/figures/zh-CN/paper/Fig04_pulse_shaping.svg) / [PNG](11_research_release/figures/zh-CN/paper/Fig04_pulse_shaping.png) | 固定比特序列，PSD 各自归一化为单位总功率；不能推断同手机音量下 BER 改善。 |
| C-5 | 距离与音量下的帧成功率 | [PDF](11_research_release/figures/zh-CN/paper/Fig05_acoustic_performance.pdf) / [SVG](11_research_release/figures/zh-CN/paper/Fig05_acoustic_performance.svg) / [PNG](11_research_release/figures/zh-CN/paper/Fig05_acoustic_performance.png) | 保留所有原批与追加试次，显示名义 95% 精确二项区间；试次少且顺序录制。 |

各图另有同名演示版，位于 `11_research_release/figures/zh-CN/presentation/`，包含 PDF、SVG 和 300 dpi PNG；正文用的 paper 版本与演示版尺寸、字号不同。图号不代替 M 的全篇统一编号。

## 课件知识点映射

下表按《信号与系统结课汇报项目执行方案》v1（2026-11-30）附录 A 转录。**这些是方案给出的页码，不是已对照课件原件核验的页码。**

| 内容 | 方案中的课件位置 |
|---|---|
| DSB-SC 与频谱搬移 | 第四章第 15–19 页；第三章第 78 页 |
| 同步与相位条件 | 第四章第 18、28 页 |
| 幅度／相位失真 | 第四章第 47–50 页 |
| 采样与录音 | Sampling 第 10–12 页 |

## 局限与来源

模拟实验无噪声且采用离线双向滤波，数值吻合不代表声学测量精度。内部完整句子往返是已对齐帧测试，不替代未知起点的空气同步验证。短消息和小样本成功不能证明任意长文字、最大距离或最佳音量；前导满幅、增益与环境变化等质量问题保留在原始记录及报告中。

- 模拟相位与频偏：[phase_440.csv](04_analog/phase_440.csv)、[frequency_offset_results.csv](04_analog/frequency_offset_results.csv)。
- 完整句子往返：[demo_result.json](02_text_loopback/demo_result.json)。
- 平滑频谱：[pulse_summary.json](05_pulse/pulse_summary.json)。
- 距离及音量全批统计：[距离表](08_distance/distance_results_with_additional.csv)、[音量表](09_volume/volume_results_with_additional.csv)。
- 原始录音与采集条件：[recordings_manifest.csv](../../data/raw/C/recordings_manifest.csv)；逐次结果位于 `C_modem/results/field_trials/`。
- 联合验证位于 `materials/C/12_joint_integration/`，全项目程序位于 `demo/Room_Signal_Project_v4/`。本节不将其已知 IR 仿真结果改写为宿舍实测结果。

本供稿保留旧研究报告，未修改根 README、验收状态或队友确认记录。
