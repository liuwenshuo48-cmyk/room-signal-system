# D1 双路实测交接｜2026 年 12 月 16 日线上联调

12 月 15 日复核了 12 月 5 日的两条归档实测录音。第二次从同一条录音中解出 OUC 与 HELLO，两路 CRC 均通过。两次录音共四条逐路记录。

## 先交 D2

[逐路记录（制表符分隔，可粘贴到 Excel）](D2_逐路实测记录.txt) · [结构化记录 JSON](dual_link_records.json)

手机为华为 Pura 70 Ultra，电脑为 MateBook X Pro。综合体南楼二楼走廊，手机位于电脑上方，音量为手机最大音量（按仓库原实验记录）。距离为估计值，时间来自原始 M4A 创建时间，按北京时间换算。接收输入为 48 kHz 单声道 WAV，50 baud。

| 12 月 5 日 | 距离 | 载波 | 前导检出及分数 | 同步字 | 解码 | CRC | 载荷 BER |
|---|---|---|---|---|---|---|---|
| 19:45:08 | 约 30 cm | 4 kHz | 是，0.691 | 匹配 | OUC | 通过 | 0/24 |
| 19:45:08 | 约 30 cm | 7 kHz | 是，0.755 | 不匹配 | 未解出 | 未执行 | 缺测 |
| 19:55:28 | 约 15 cm | 4 kHz | 是，0.847 | 匹配 | OUC | 通过 | 0/24 |
| 19:55:28 | 约 15 cm | 7 kHz | 是，0.632 | 匹配 | HELLO | 通过 | 0/40 |

第一条 7 kHz 检出前导后出现 sync word mismatch，未进入载荷校验。成功路将恢复文本与发送文本按 UTF-8 逐位比较。两次试验不足以确定第一次失败的原因。

## 给 M 和 C 的证据

- 第一次 [原始录音](../01_双路频分复用_v3/field/trial1.m4a) · [解码输入](../01_双路频分复用_v3/field/trial1.wav) · [原始输出](../01_双路频分复用_v3/field/trial1.json)
- 第二次 [原始录音](../01_双路频分复用_v3/field/trial2.m4a) · [解码输入](../01_双路频分复用_v3/field/trial2.wav) · [原始输出](../01_双路频分复用_v3/field/trial2.json)
- [C 与 D1 共用展示图](D1_dual_recording_review.zh-CN.png)沿用 C 交接包的 4800 × 2700 中文原图。D1 复核结果与图中文字、CRC、前导分数及载荷长度一致。画面展示第二次成功样本。
- [原始串扰曲线](../01_双路频分复用_v3/results/crosstalk.svg) · [对应数据表](../01_双路频分复用_v3/results/sweep.csv) · [带图注的中文版](串扰与载波间隔.png)

串扰在已知起点、无附加噪声的短帧测试中测得。两路帧长为 56 和 72 bit，采样率 48 kHz，符号速率 50 baud。串扰为两帧重叠时段内，邻路泄漏功率与本路信号功率之比取常用对数后乘以 10，功率均在接收滤波器输出端测量。

在四阶带通下，间隔从 0.5 kHz 增至 3 kHz 时，第一路串扰从 −26.12 降至 −42.91 dB，第二路从 −25.53 降至 −39.74 dB。扫描表中 BER 统计完整短帧，现场 BER 统计载荷。

## 复跑

以团队仓库 d81aee0 为复核版本。在解压根目录或仓库根目录安装 numpy、scipy 和 matplotlib 后，逐条执行以下命令。第一次预期退出码 1，第二次预期退出码 0。第三条复现电脑回环及串扰扫描，输出在 D1_fdm/fdm_v3/results/。

```powershell
python -m D1_fdm.fdm_v3.demo --recording "materials/D1/01_双路频分复用_v3/field/trial1.wav"
python -m D1_fdm.fdm_v3.demo --recording "materials/D1/01_双路频分复用_v3/field/trial2.wav"
python -m D1_fdm.fdm_v3.demo
```

## GitHub 归档路径

- [field/trial1.m4a](https://github.com/liuwenshuo48-cmyk/room-signal-system/blob/main/materials/D1/01_双路频分复用_v3/field/trial1.m4a)
- [field/trial1.wav](https://github.com/liuwenshuo48-cmyk/room-signal-system/blob/main/materials/D1/01_双路频分复用_v3/field/trial1.wav)
- [field/trial1.json](https://github.com/liuwenshuo48-cmyk/room-signal-system/blob/main/materials/D1/01_双路频分复用_v3/field/trial1.json)
- [field/trial2.m4a](https://github.com/liuwenshuo48-cmyk/room-signal-system/blob/main/materials/D1/01_双路频分复用_v3/field/trial2.m4a)
- [field/trial2.wav](https://github.com/liuwenshuo48-cmyk/room-signal-system/blob/main/materials/D1/01_双路频分复用_v3/field/trial2.wav)
- [field/trial2.json](https://github.com/liuwenshuo48-cmyk/room-signal-system/blob/main/materials/D1/01_双路频分复用_v3/field/trial2.json)
- [results/crosstalk.svg](https://github.com/liuwenshuo48-cmyk/room-signal-system/blob/main/materials/D1/01_双路频分复用_v3/results/crosstalk.svg)
- [results/sweep.csv](https://github.com/liuwenshuo48-cmyk/room-signal-system/blob/main/materials/D1/01_双路频分复用_v3/results/sweep.csv)
