# 12/16 线上联调：C 实测交接记录

[English](README.md)

准备与重解码日期：2026-12-13。本文件为12/16线上联调的预备交接，不表示会议已完成或M已登记验收。

## 先交 M、D2 的单路记录

| 录音路径 | 距离 | 约音量 | 解码文字 | CRC | 载荷 BER |
|---|---:|---:|---|---|---|
| `data/raw/C/1204_C_d03_v2.wav` | 0.3 m | 50% | OUC | 通过 | 0/24＝0 |
| `data/raw/C/1204_C_d20_v1.wav` | 2 m | 50% | 未解出 | 未到达：未同步 | **缺测** |

两条均为宿舍、iPhone 15 Pro，48 kHz、4 kHz载波、50 baud。音量是滑块估计，距离按原清单记录，不是本次重新测量。完整归档清单仍保留在 `data/raw/C/recordings_manifest.csv`，没有以这两条替换全部25条。

接收版本：`C_modem.rx` → `C_modem.sync.receive_packet` → `common.modem`，工作代码快照 `91d27f207512da33f534622ea97560db4c43cb23`，相关核心文件与已取到的远端版本无差异。源文件哈希及两条WAV哈希见 `review_evidence.json`。

复核阈值为0.35：0.3 m前导分数0.762183；2 m为0.308623。2 m不是“CRC通过/载荷零误码”，而是根本未进入可靠同步及帧校验。

- 机器表：[single_link_records.csv](single_link_records.csv)，2 m的BER空值、状态为missing。
- 中文交接表：[single_link_records.zh-CN.csv](single_link_records.zh-CN.csv)，2 m明确填“缺测”。

## v5与发送音频

- [Windows v5安装包与校验记录](https://github.com/liuwenshuo48-cmyk/room-signal-system/releases/tag/v5.0.0-windows)。
- [Live RX中文操作说明](../../../demo/Room_Signal_Project_v5/README.zh-CN.md)。
- [单路OUC发送WAV](../../../demo/Room_Signal_Project_v5/assets/phone_tx_single.wav)。
- [双路OUC/HELLO发送WAV](../../../demo/Room_Signal_Project_v5/assets/phone_tx_dual.wav)。两种WAV也可从前端Live RX下载。
- 独立单路入口：`C_modem/rx.py`；v5接收后端：`C_modem/live_demo_server.py`。

归档复核不需重新录音。命令示例（从仓库根目录运行，标准rx会新增试次日志）：

```powershell
.\.venv\Scripts\python.exe -m C_modem.rx "data/raw/C/1204_C_d03_v2.wav" --reference "materials/C/06_tools/tx/1204_C_OUC_v1.json" --source acoustic
.\.venv\Scripts\python.exe -m C_modem.rx "data/raw/C/1204_C_d20_v1.wav" --reference "materials/C/06_tools/tx/1204_C_OUC_v1.json" --source acoustic
```

第二条预期返回失败退出码1。以上命令不回填未提供的测量条件；本次核查的试次日志写到仓库外的独立工作目录，旧冻结统计未改变。

## 双路展示图

使用 D1 的 `materials/D1/01_双路频分复用_v3/field/trial2.wav`，重新分路解码得到4 kHz → OUC、7 kHz → HELLO，两路CRC均通过，与D1归档JSON一致。此为同一条录音复核，不是本次线上新测。

中文标题按要求为“同一段录音，成功还原两条消息”，角落注明“归档实测录音复核”。英文默认版及中文PNG/PDF/SVG同时提供。D1对新图的确认见下方12月15日复核记录。

新版包含发送与接收流程示意、两路实际结果（前导检测分数与载荷字节数），以及频分复用原理、成功判据和结论范围的分析。流程箭头用于解释方法，不将模拟波形作为实测数据展示。

- 英文版：[PNG](D1_dual_recording_review.en.png)、[PDF](D1_dual_recording_review.en.pdf)、[SVG](D1_dual_recording_review.en.svg)。
- 中文版：[PNG](D1_dual_recording_review.zh-CN.png)、[PDF](D1_dual_recording_review.zh-CN.pdf)、[SVG](D1_dual_recording_review.zh-CN.svg)。
- 格式：16:9 汇报画布，PNG为4800 × 2700、300 dpi，最小字号14 pt。

## 12月15日云端复核更新

已核对远端main提交 `6b7062a74d1adb9b64583a0444b04efc9762b603`。[D1交接说明](../../D1/02_online_handoff_20261216/README.zh-CN.md)明确确认本图的文字、CRC、前导分数和载荷长度与其复核结果一致；D1上传的图片与C中文版PNG具有相同Git blob ID：`23da7ee8393bdc6bc35d197f190dd76ba2cf5fee`。因此D1展示图复核已确认；不据此声称M已登记验收或D2最终对照表已完成。

接收核心模块和C原始录音与该远端版本一致。此前接收快照 `91d27f2` 及12月13日重解码日期继续保留，作为来源记录。[复核日志](recheck_logs/summary.json)附两条原始复核输出和汇总，不改动冻结的现场统计。

启动v5后运行 [Review_Archives.cmd](../../../C_modem/Review_Archives.cmd)，可将两条C、两条D1归档WAV交给本机接收器复核，无需安装Python或调用麦克风。须从完整仓库目录运行，不能只下载脚本。v5端口不同时传入 `-BaseUrl http://127.0.0.1:实际端口`。输出写入 `REVIEW_OUTPUT/`及v5录音目录。这是归档重放，不是新空气实测；载荷BER仍以上方实测表为准。已使用对应v5打包接收器测试，四组预期结果全部一致。.cmd仅设置本次PowerShell进程的执行策略。

大体积离线ZIP和安装器不提交到源码仓库；运行环境入口仍为现有 [v5安装器](https://github.com/liuwenshuo48-cmyk/room-signal-system/releases/tag/v5.0.0-windows)，本次交接更新不更改现有Release。
