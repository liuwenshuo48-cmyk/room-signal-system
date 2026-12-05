"""Paired, consolidated documentation for the C-only research release."""
from textwrap import dedent

DOCUMENTS={}
CAPTIONS={}

def add(path,en,zh):
    DOCUMENTS[path]={'en':dedent(en).strip()+'\n','zh-CN':dedent(zh).strip()+'\n'}


CAPTIONS.update({
'Fig01_modulation':('DSB-SC modulation and spectral translation',
'''Panel a overlays the original 0.8-amplitude, 440 Hz sinusoid with its 4 kHz DSB-SC waveform over the first 10 ms. Panel b shows abs(FFT)/N on a two-sided frequency axis; original peaks are at ±440 Hz and translated peaks at ±3560 and ±4440 Hz. The original tone has amplitude 0.4 per signed-frequency line and the modulated sidebands 0.2 each. Sampling is 48 kHz and the complete 4 s signal contains integer periods; no FFT window or single-sided doubling is used. The displayed ±6 kHz range contains all principal components; full arrays and exact peak checks remain in the source experiment. This is deterministic simulation with no independent acoustic replicates or uncertainty bars.''',
'抑制载波调幅与频谱搬移',
'''a，前10 ms内叠加0.8幅度、440 Hz原正弦与4 kHz DSB-SC波形。b，以双边频率轴显示abs(FFT)/N：原峰为±440 Hz，已调边带为±3560及±4440 Hz。原音每个正/负频率线幅度0.4，边带各0.2。采样48 kHz，完整4秒包含整数周期，不另加FFT窗，也不作单边翻倍。显示±6 kHz包含主要分量，完整数组及精确峰值检查仍在源实验中。确定性仿真，无独立声学重复或误差条。'''),
'Fig02_phase':('Coherent recovery under phase mismatch',
'''Panel a shows actual sixth-order 1,200 Hz Butterworth forward-backward-filtered recovery at 0°, 30°, 60° and 90°. A steady-state 10 ms window beginning at 1 s avoids endpoint transients. Panel b compares projection gains with cos(phi); all numerical metrics use the same 1≤t<3 s interval. A factor-two local mixer compensates for the cosine-product half-amplitude term. Approximate gains are 0.9999942, 0.8660204, 0.4999971 and zero. Waveform errors use norm(m) in the denominator even at 90°; no division by an expected zero output is made. The carrier frequency is matched, so this panel isolates constant phase error rather than persistent frequency mismatch.''',
'相位失配下的相干恢复',
'''a，实际六阶1200 Hz Butterworth双向低通后的0°、30°、60°、90°恢复波形，显示从1秒开始的10 ms稳态窗口以避开端点。b，投影增益与cos(phi)比较，数值指标统一采用1≤t<3秒。2倍本振补偿余弦积的半幅项；增益约0.9999942、0.8660204、0.4999971和零。90度误差仍以norm(m)为分母，不除以理论零输出。载波频率匹配，因此本图隔离固定相位差而非持续频偏。'''),
'Fig03_frequency_offset':('Signed beats caused by carrier frequency offset',
'''Panels a–c use local carrier offsets +1, +5 and +20 Hz. Gray traces are recovered 440 Hz waveforms divided by the original amplitude 0.8; blue traces are signed gain extracted by a second mixing stage and 100 Hz low-pass; dashed curves are cos(2πΔf t). Display windows are 1–3 s, 1–2 s and 1–1.4 s, chosen only for legibility. All metrics use the common middle 2 s. Measured signed-gain FFT frequencies are 1, 5 and 20 Hz; recovery NRMSE is approximately 4.09e-6, 4.16e-6 and 5.20e-6. The nonnegative envelope repeats every half signed-gain cycle and must not be mistaken for the labeled frequency. Both filter stages are offline and noncausal. No digital carrier-offset tracking is claimed.''',
'载波频偏产生的带符号拍频',
'''a–c，本振偏移+1、+5、+20 Hz。灰线为恢复440 Hz波形除以原幅度0.8，蓝线为二次混频及100 Hz低通提取的带符号增益，虚线为cos(2πΔft)。展示窗口依次为1–3、1–2及1–1.4秒，仅便于辨认；全部指标用相同中间2秒。测得增益FFT频率1、5、20 Hz，恢复NRMSE约4.09e-6、4.16e-6、5.20e-6。非负包络每半个带符号周期重复，不能与标注频率混淆。两次滤波均离线非因果，不声称数字接收器已具备频偏跟踪。'''),
'Fig04_pulse_shaping':('Time smoothing and the distribution of spectral power',
'''Panel a shows the first 12 symbols of the same fixed-seed 512-bit sequence. A unit-sum, one-symbol-wide Hann kernel smooths the rectangular baseband using edge padding and centered extraction. Panel b uses identical Welch settings and independently unit-total-power-normalized one-sided PSDs. Dotted boundaries mark the predeclared fc±150 Hz interval. Panel c integrates all spectral bins within symmetric carrier-centered bands; the half-widths needed for 99% power are 516 and 38 Hz, corresponding to full widths 1032 and 76 Hz. Positive radii are shown on a logarithmic display axis; radius zero is not part of that log display, not excluded from power metrics. Relative out-of-band fractions are 3.37452% and 0.0000626794%, a 47.31 dB ratio. The PSD display floor is -120 dB/Hz only. The experiment uses one sequence, not multiple independent seed replicates. All 32 aligned/noiseless compatibility cases decoded without error; room-channel benefit is not established.''',
'时域平滑与频谱功率分布',
'''a，相同固定种子512比特的前12个符号。单位和、一符号宽Hann核采用边值延拓和居中截取。b，相同Welch参数下分别按单位总功率归一化的单边PSD，虚线为预设fc±150 Hz边界。c，对全部频点按载波中心对称积分；99%功率半带宽为516和38 Hz，对应全宽1032和76 Hz。横轴对正半径取对数，零半径仅不在对数显示中，不从功率指标中删除。带外占比3.37452%与0.0000626794%，相对比值47.31 dB；-120 dB/Hz仅为显示下限。本实验只有一个序列，不是多个独立种子重复。32组已同步无噪声兼容检查均零错，尚未证明房间信道收益。'''),
'Fig05_acoustic_performance':('Observed acoustic success proportions and small-sample uncertainty',
'''Panel a includes every original and additional recording at approximately 50% phone volume: 6/6 successes at 0.3 m, 4/6 at 1 m and 0/6 at 2 m. Panel b includes the 1 m groups at approximately 30/50/70% volume: 3/3, 4/6 and 3/3. A success requires accepted CRC and exact OUC recovery. Points are observed proportions; whiskers are nominal 95% Clopper–Pearson intervals. Their binomial model assumes independent equal-rate trials within a condition, which sequential batches and unmeasured acoustic/gain changes may violate. No hypothesis test is performed. The six 1 m/50% recordings are shared between panels; 24 known-condition recordings support the combined study, not 30. One early recording with unknown exact distance is retained separately. The observations do not establish a universal range or optimal volume.''',
'真实接收成功比例与小样本不确定性',
'''a，约50%音量下全部原批和追加：0.3米6/6、1米4/6、2米0/6。b，1米下约30/50/70%音量为3/3、4/6、3/3。成功要求CRC通过并准确恢复OUC。点为观察比例，误差线为名义95% Clopper–Pearson区间；其二项模型假设条件内独立、同成功率，顺序批次及未测增益/声学变化可能不满足。本图不作假设检验。两图共用1米/50%六条，合计研究为24条已知条件录音而非30条；首次距离不确定的一条另列。结果不建立普适距离或最优音量。'''),
'Fig06_batches_and_failures':('Batch variation and complete outcome accounting',
'''Panel a separates the original three and additional three trials for each distance at approximately 50% volume. Original/additional success counts are 3/3 versus 3/3 at 0.3 m, 1/3 versus 3/3 at 1 m and 0/3 versus 0/3 at 2 m. Whiskers use the same nominal exact-binomial definition as Fig. 5. Panel b partitions all 24 known-condition recordings into success, synchronization failure and invalid frame after acquisition. The five condition groups are disjoint. Invalid frames include CRC and declared-length failures; synchronization failures include unreliable preamble or sync mismatch. This classification explains why the BER denominator can be smaller than the trial count. Original failures are not replaced by the successful additional batch. Batch differences do not identify a physical cause without further controls.''',
'批次差异与完整结果分类',
'''a，将约50%音量各距离的原三次和追加三次分开：0.3米为3/3与3/3，1米1/3与3/3，2米0/3与0/3。误差线定义与图5一致。b，把全部24条已知条件录音分为成功、同步失败和捕获后无效帧，五个条件组互不重叠。无效帧含CRC及声明长度错误；同步失败含前导不可靠、同步字不匹配。这解释了BER分母可能小于试次数。成功追加不覆盖原失败；缺少进一步控制时，批次差异不能定位物理原因。'''),
'Fig07_successful_capture':('A declared example of a complete acoustic reception',
'''The illustrative recording is the first additional 0.3 m/approximately 50% trial, explicitly selected because it passed CRC and did not reach full scale. It is not another replicate. Panel a shows the complete 15 s recording as nonoverlapping 1 ms minimum/maximum bins; this display reduction preserves timing/envelope bounds but is not a sample-resolved audio waveform. Shading identifies the detected communication packet. Panel b uses the receiver's estimated start and phase to calculate symbol statistics, normalized by the mean absolute real sync statistic. Gray ±1 reference signs are used only for post-decoding comparison. Dotted boundaries at 16, 24 and 48 bits separate sync, length, payload and CRC. All 56 decisions agree with the sent frame, including the 24 payload bits. The global success statistics still include every failed trial.''',
'一次明确选用的完整声学接收示例',
'''示例为新增0.3米/约50%的第一条，明确因CRC通过且未满幅而选用，不是额外重复。a，完整15秒录音按不重叠1 ms窗口显示最小/最大值，保留时间和包络界限，但不是逐采样音频；阴影为检测通信包。b，使用接收器估计的起点和相位计算符号统计量，以同步段实部绝对均值归一化；灰色±1参考只用于解码后比较。16、24、48位边界分隔同步字、长度、载荷和CRC。56个判决全部符合发送帧，含24载荷位。总体统计仍包含全部失败试次。'''),
'FigS1_two_tone_phase':('Supplementary full-cycle two-tone phase response',
'''This is the separate 100/200 Hz weighted two-tone experiment, not a second presentation of the 440 Hz dataset. Panel a uses the saved 0.2–0.23 s window to display recovery at 0°, suppression at 90° and polarity reversal at 180°. Panel b retains all 73 phase settings from 0 to 360° in 5° steps. Circles show projection gain and squares show RMS ratio; curves are cos(phi) and |cos(phi)|. Signed gain can be negative whereas RMS ratio cannot. Numerical evaluation consistently excludes 0.1 s at each filter edge. The maximum absolute gain error is approximately 2.60e-6. This deterministic numerical agreement is not a repeated acoustic precision estimate.''',
'补充：双音完整相位响应',
'''本图来自独立的100/200 Hz加权双音，不是把440 Hz数据重复绘制。a，保存的0.2–0.23秒窗口展示0度恢复、90度抑制和180度反相。b，以5度步长保留0~360度全部73点；圆点为投影增益、方点为RMS比，曲线为cos(phi)和|cos(phi)|。带符号增益可为负，RMS比不为负。数值评估统一排除两端各0.1秒滤波边缘，最大增益绝对误差约2.60e-6。确定性数值吻合不代表声学重复精度。'''),
'FigS2_preamble_quality':('Supplementary near-full-scale preamble examples',
'''Three short windows illustrate the additional 0.3 m recordings. The first has no samples with absolute value at least 0.999 anywhere in the recording and is displayed 0.07 s into the preamble. The other windows are centered on the first near-full-scale sample: their complete recordings contain 188 and 17 such samples, respectively, all within the preamble rather than the data frame. Windows are approximately 3 ms and are selected for quality illustration, not random inference. Dashed lines mark the digital ±1 rails. All three trials recovered OUC and passed CRC, and all remain in aggregate results. Near/full-scale values are evidence of a quality concern; the figure alone does not identify which analog or digital stage caused it.''',
'补充：前导段接近数字满幅示例',
'''三个短窗口来自新增0.3米录音。第一条整段没有绝对值≥0.999的采样，窗口取前导开始0.07秒后；另两窗以首个接近满幅采样为中心，整段分别有188和17个，均在前导而非数据帧中。窗口约3 ms，为质量示例而选，不用于随机推断。虚线为数字±1界限。三条均恢复OUC且CRC通过，也都保留在总体统计中。接近/达到满幅提示质量问题，但仅凭本图无法确定产生它的模拟或数字环节。''')
})


add('materials/C/06_tools/README.md',r'''
# Phone Playback, Recording and Field Evaluation

## Files and conventions

The ready phone file is `tx/1204_C_OUC_v1.wav`, with its same-name JSON reference on the computer. It is 2.12 s, 48 kHz mono PCM16 and sends OUC using the established rectangular BPSK packet. The Hann experiment has not silently replaced this transmitter.

Versioned transmit outputs are in this `tx/` folder. Actual microphone WAVs and device sidecars are in Git-ignored `data/raw/C/`. Per-analysis JSONs, the rebuildable CSV and grouped summary are in `C_modem/results/field_trials/`. Existing versions are not overwritten. All commands below run from the repository root with the existing E-drive environment.

## Generate a new message version

```powershell
.\.venv\Scripts\python.exe -m C_modem.tx --text "OUC" --name 1204_C_OUC_v2
```

The reference records bytes, carrier, baud, sample rate and an audio-content identifier. Names accept letters, digits, underscore and hyphen. A name collision is an error, not permission to replace an earlier file. An explicit receiver carrier/rate that conflicts with the reference is rejected.

## Manually record one trial

Place the phone at the measured distance, select the intended approximate volume and keep orientation/computer position fixed. Prepare one playback of the same WAV. Enumerate inputs if device IDs have changed:

```powershell
.\.venv\Scripts\python.exe -m C_modem.record --list-devices
```

Device 1 was the Realtek microphone array in the reported trials. Listing devices does not record. To acquire a new version:

```powershell
.\.venv\Scripts\python.exe -m C_modem.record --seconds 15 --device 1 --name 1204_C_new_trial_v1
```

Only this manual recording command opens the microphone. After `Recording now`, leave approximately 3 s of room noise, play the phone WAV once, leave at least 3 s afterward and wait for automatic completion. Use a new name for each independent recording. The sidecar records device, actual samples/duration, overflow status, peak and near-full-scale fraction. A near-full-scale indicator is not a diagnosis of every analog stage.

## Decode and log

```powershell
.\.venv\Scripts\python.exe -m C_modem.rx "data/raw/C/1204_C_new_trial_v1.wav" --reference "materials/C/06_tools/tx/1204_C_OUC_v1.json" --source acoustic --distance-m 0.3 --volume-percent 50 --room "Dormitory" --phone "iPhone 15 Pro"
```

Replace the example conditions with actual information; the command's metadata do not measure distance or volume. Existing evidence uses the original room label from the user's report; do not change old machine values merely to change display language. The reference supplies protocol parameters and post-decoding expected text, never true timing or phase. Files must already be 48 kHz mono WAV; use the team's conversion tool for other formats rather than assuming a wrong rate.

Failed decoding exits nonzero but still writes its trial record. Keep failures. Inspect `crc_ok`, exact `text_matches`, error/bit counts and `ber_reason`, not just a zero conditional BER. Generate the current aggregate with:

```powershell
.\.venv\Scripts\python.exe -m C_modem.rx --summary
```

## Counting and source separation

The source is explicitly declared as acoustic, synthetic or file_unverified; the software cannot establish provenance from waveform contents alone. Summaries separate sources, reference, receiver settings and nominal room/device/distance/volume conditions. Reanalysis of the same audio/reference/receiver/source is counted once using the latest metadata; decoding attempts remain traceable.

CRC pass rate includes all trials in its denominator. Reference-message success also requires exact text. Conditional payload BER includes complete aligned payloads even when CRC fails, but is unavailable for missing sync/reference, incomplete payload or empty reference. It is not whole-frame BER. Do not count an unsynchronized file as error-free.

## Present evidence and remaining work

Software tool checks pass, actual microphone acquisition has succeeded and the known-condition dataset contains 24 independent recordings. Current full distance results are 6/6, 4/6 and 0/6; volume results at 1 m are 3/3, 4/6 and 3/3. Original/additional batches, overflow flags and quality findings remain in the ledger. No further identical-condition recording is needed to force success. A successful demonstration video and team integration remain to be completed.
''',r'''
# 手机播放、录音与实测评估

## 文件与约定

现成手机音频为tx/1204_C_OUC_v1.wav，同名JSON参考保留在电脑。音频2.12秒、48 kHz单声道PCM16，沿用矩形BPSK发送OUC；Hann独立实验未替换正式发送器。

版本化发送文件在tx；真实WAV与设备JSON在Git忽略的data/raw/C；逐次接收JSON、可重建CSV与分组汇总在C_modem/results/field_trials。旧版本不覆盖。以下命令从仓库根目录、使用现有E盘环境运行。

## 生成新文字版本

```powershell
.\.venv\Scripts\python.exe -m C_modem.tx --text "OUC" --name 1204_C_OUC_v2
```

参考记录字节数、载波、速率、采样率及音频内容标识。名称允许字母数字、下划线和连字符；同名报错，不覆盖旧文件。显式接收参数与参考冲突时拒绝处理。

## 手动采集一次

量定距离、设近似音量，保持手机朝向及电脑位置，准备播放同一WAV一次。若设备编号有变化，先列输入：

```powershell
.\.venv\Scripts\python.exe -m C_modem.record --list-devices
```

本批设备1为Realtek麦克风阵列；列设备不录音。采集新版本：

```powershell
.\.venv\Scripts\python.exe -m C_modem.record --seconds 15 --device 1 --name 1204_C_new_trial_v1
```

仅此手动命令开启麦克风。出现Recording now后留约3秒环境声，手机播放一次，之后至少留3秒并等待结束；每次独立录音换新名称。旁文件记录设备、实际样本/时长、溢出、峰值及接近满幅比例；后者不能诊断所有模拟前级。

## 解码与记录

```powershell
.\.venv\Scripts\python.exe -m C_modem.rx "data/raw/C/1204_C_new_trial_v1.wav" --reference "materials/C/06_tools/tx/1204_C_OUC_v1.json" --source acoustic --distance-m 0.3 --volume-percent 50 --room "Dormitory" --phone "iPhone 15 Pro"
```

用实际条件替换示例，命令元数据不等于软件测得距离或音量。旧证据保留用户原房间标签，不为显示语言改机器值。参考提供协议参数及解码后期望文字，不提供真实起点相位。输入需已统一为48 kHz单声道WAV，其他格式先用组内转换工具，不能假定错误采样率。

解码失败退出码非零，但仍保存试次；失败也保留。查看crc_ok、text_matches、错误/分母及ber_reason，不能只看条件BER是否零。当前汇总命令：

```powershell
.\.venv\Scripts\python.exe -m C_modem.rx --summary
```

## 计数与来源

source显式声明acoustic、synthetic或file_unverified，软件不能仅凭波形确认来源。汇总按来源、参考、接收参数及房间/设备/距离/音量分组。同音频/参考/接收设置/来源重分析只计一次独立录音，采用最新元数据，但分析次数保留可追溯。

CRC通过率分母含全部试次；参考文字成功还要求完全匹配。条件载荷BER含CRC失败但完整对齐的载荷；无同步/参考、窗口不全或空载荷时不可用，不是全帧BER，不能把未同步文件计为零错误。

## 当前证据与后续

工具检查通过且真实麦克风采集已成功，24条已知条件独立录音；距离全样本成功6/6、4/6、0/6，1米音量组3/3、4/6、3/3。批次、溢出及质量信息保留，无需继续同条件录到成功。成功演示视频与团队接入仍待完成。
''')

add('materials/C/09_volume/50_percent_selected_samples.md',r'''
# Selected Three-Recording Subset at 1 m / Approximately 50%

| Selected sample | CRC | Text | Payload errors/bits |
|---|---|---|---|
| 1 | Accepted | OUC | 0/24 |
| 2 | Accepted | OUC | 0/24 |
| 3 | Accepted | OUC | 0/24 |

These are `1204_C_d10_vol50_extra_v1/v2/v3.wav`, not the first acquisitions. This table describes only the selected subset, 3/3 and 0/72 payload errors. The all-trial group is 4/6 successes with one unavailable BER trial; it retains the original failures. File-level references are in `50_percent_selected_samples.csv`; acquisition batches and totals are in `50_percent_batches.csv`. Full-trial research figures use all six recordings.
''',r'''
# 1米、约50%的选用三条子集

| 选用样本 | CRC | 文字 | 载荷错误/比特 |
|---|---|---|---|
| 1 | 通过 | OUC | 0/24 |
| 2 | 通过 | OUC | 0/24 |
| 3 | 通过 | OUC | 0/24 |

对应1204_C_d10_vol50_extra_v1/v2/v3.wav，不是首次采集。本表只描述该子集：3/3及0/72载荷错误；全部试次是4/6成功且1条BER不可用，原始失败保留。文件对应见50_percent_selected_samples.csv，批次和总数见50_percent_batches.csv。全试次科研图使用全部六条。
''')

_plans={
'PLAN.md':('Initial aligned BPSK loopback','初版已同步BPSK往返','Public modem implementation; known-waveform validation; 32 cases and 32,768 bits, zero errors.','公共调制解调、已知波形验证；32组32768比特零错。','C_modem.check_bpsk'),
'PHASE_PLAN.md':('Two-tone phase response','双音相位响应','100/200 Hz, 73 phase settings; gain/RMS distinction; common edge exclusion and saved source arrays.','100/200 Hz、73个相位；区分增益与RMS、统一边缘排除并保存源数组。','C_modem.phase_experiment'),
'TEXT_PLAN.md':('UTF-8 and frame path','UTF-8与帧通路','MSB-first UTF-8, byte length, CRC polynomial 0x07, strict parsing and PCM16 roundtrip. Eight frame tests passed.','UTF-8高位先发、字节长度、0x07 CRC、严格验帧与PCM16往返；8项帧检查通过。','C_modem.check_frames'),
'SYNC_PLAN.md':('Packet acquisition and phase correction','帧捕获与相位校正','Complex chirp acquisition and known-sync phase estimation; all 90 predefined cases passed and seven negatives rejected.','复前导捕获与同步字估相位；90组预设检查通过，7类负例拒绝。','C_modem.check_sync'),
'ANALOG_PLAN.md':('Plan-aligned 440 Hz analog experiments','对齐方案的440 Hz模拟实验','Time/spectrum, four phase settings and +1/+5/+20 Hz offset beats. Common 1–3 s evaluation window; no acoustic claims.','时域/频谱、四相位、+1/+5/+20 Hz频偏；统一1~3秒评估，不作声学实测声明。','C_modem.analog_experiment'),
'PULSE_PLAN.md':('Rectangular/Hann spectral comparison','矩形与Hann频谱比较','Same 512 bits and unit-total-power PSDs; predeclared ±150 Hz band; compatibility checks without changing the main transmitter.','同512比特、单位总功率PSD、预设±150 Hz带内；兼容检查且不替换主发送器。','C_modem.pulse_experiment'),
'FIELD_PLAN.md':('Field entry points and honest denominators','实测入口与完整分母','Versioned tx/rx/record tools; conditional payload BER includes aligned CRC failures, rejects incomplete comparisons and deduplicates repeated analyses.','版本化tx/rx/record；条件BER计入可对齐CRC失败、拒绝不完整比较并去重重分析。','C_modem.check_field_tools')}
for filename,(en,zh,details,cn,command) in _plans.items():
    add('C_modem/'+filename,
        f'''# Implementation Record: {en}\n\nStatus: implemented and locally checked. This consolidated v2 record preserves the technical scope; earlier working prose is archived rather than presented as new evidence.\n\n## Scope and verification\n\n{details}\n\n```powershell\npython -m {command}\n```\n\nUse the established project environment. The command does not acquire microphone audio. Results, methods and caveats are documented in materials/C and the bilingual research release.\n\n## Completion boundary\n\nLocal technical completion is separate from repository push, team notification and M acceptance. Real recording batches and failures are preserved. Neither an implementation check nor a polished figure proves generalization to arbitrary rooms, messages or devices. Code and raw numerical evidence are unchanged by documentation localization.\n''',
        f'''# 实施记录：{zh}\n\n状态：已实现并本地检查。v2记录整理原技术范围，早期工作说明归档，不作为新增证据。\n\n## 范围与验证\n\n{cn}\n\n```powershell\npython -m {command}\n```\n\n使用现有项目环境，命令不采集麦克风音频。结果、方法与边界见materials/C及双语科研版。\n\n## 完成边界\n\n本地技术完成与仓库推送、团队通知、M验收分开。真实批次和失败保留；实现检查或优化图表都不证明任意房间、文字或设备泛化。本地化不修改代码逻辑或原数值证据。\n''')

for qa in ('analog_qa','phase_qa','pulse_qa'):
    add(f'C_modem/results/{qa}/README.md',
        f'''# Historical v1 Figure QA: {qa}\n\nThis folder preserves the earlier experiment's QA records. V2 image compatibility names may now contain expanded bilingual composite figures; historical reports must not be reused as validation of those new PDFs.\n\nCurrent render-time alignment, PDF text and collision checks are in materials/C/11_research_release/qa, with current methodology in QA.md. Earlier prose and figures were archived before replacement. The numerical experiment data remain unchanged.\n\nCourse-slide v1 exports used at least 14 pt text and 300 dpi PNG plus vector files. Research v2 adds journal-sized and presentation-sized exports, paired languages, full sample counts and explicit statistical/quality notes. A static or geometry pass does not establish physical accuracy or statistical independence.\n''',
        f'''# v1历史图形检查：{qa}\n\n本目录保留早期实验QA。v2的旧图兼容文件名可能已放入扩展双语组合图，不能把历史报告当成新PDF的检查证据。\n\n当前绘制后对齐、PDF文字及碰撞检查在materials/C/11_research_release/qa，方法见QA.zh-CN.md。替换前已归档旧说明和图，数值实验数据不变。\n\nv1课程图采用至少14 pt、300 dpi PNG和矢量图；v2增加论文/演示尺寸、双语、完整样本数和统计/质量说明。静态或几何通过不证明物理准确性或统计独立性。\n''')

add('C_modem/RESEARCH_RELEASE_PLAN.md',r'''
# Bilingual Research Presentation Plan

User scope is C only. English is the default; Chinese is a paired companion. Team-root and other-member files remain unchanged. Python remains the exclusive plotting backend. Source code and literal machine evidence are outside prose translation.

## Figure contract

Nine figure groups connect controlled modulation, phase/frequency perturbation, pulse-spectrum trade-offs, real reception, batch/failure accounting and declared quality examples. All original/additional acoustic trials remain in inference. Illustrative windows and the single successful example are declared, not disguised as random replicates.

Paper exports are 182.88 mm wide with minimum 9.5 pt text, editable PDF/SVG and 600 dpi PNG/TIFF. Presentation exports scale size/type by 150%, minimum 14.25 pt, with 300 dpi PNG. Every language/mode has measured panel geometry and final PDF audits. No target-journal compliance claim is made.

## Deliverables and verification

- Paired English/Chinese C READMEs, methods, reports, captions, dictionaries and experiment notes.
- All figure labels/legends rendered in both languages with consistent units, color and statistical definitions.
- A C-only versioned package, with English entry point and raw microphone audio excluded.
- Coverage/link checks, figure alignment/text/collision checks, visual review, code regression and isolated package validation.

The previous release and source prose are preserved. Formal push, group notification, team integration, M acceptance and a successful demonstration video remain external follow-up steps.
''',r'''
# 双语科研呈现计划

范围仅C；默认英文、中文配套；团队主目录与其他成员不改。绘图仍只用Python，代码和字面机器证据不作说明性翻译。

## 图形契约

九组图连接受控调制、相位/频偏扰动、脉冲频谱折中、真实接收、批次/失败统计及明确选用的质量示例。全部原批/追加声学数据保留于推断，示例窗口和成功录音声明为示例，不伪装随机重复。

论文导出宽182.88 mm、最小9.5 pt，文字可编辑PDF/SVG及600 dpi PNG/TIFF；演示版物理尺寸和字型150%，最小14.25 pt、300 dpi PNG。逐语言/用途测量面板几何并检查最终PDF，不声称符合某个具体期刊。

## 交付与验证

- C的README、方法、报告、图注、字典和实验说明均中英配对。
- 图题/坐标/图例双语，统一单位、颜色和统计定义。
- 只含C的版本化交接包，英文入口，不含原始麦克风音频。
- 覆盖/链接、面板对齐、文字/碰撞、目视、代码回归及隔离解压检查。

旧版及来源说明归档。正式推送、群内通知、团队接入、M验收和成功演示视频仍为后续事项。
''')


add('materials/C/11_research_release/DATA_DICTIONARY.md',r'''
# Data Dictionary and Translation Boundary

The original machine data remain unchanged. English field names are stable interface identifiers, not untranslated prose. Room labels and decoded UTF-8 messages preserve what was actually recorded/transmitted. Translate their interpretation in a companion document rather than rewriting evidence.

| Field/category | Definition |
|---|---|
| `source=acoustic` | User-reported microphone/phone experiment; not inferred solely from WAV contents |
| `source=synthetic` | Generated-file or modeled check; excluded from acoustic proportions |
| `distance_m=null` | Exact distance unknown; the early upper bound of 1 m is retained separately |
| `volume_percent` | Approximate phone slider setting, not measured SPL |
| `crc_ok` | Decoder accepted sync, declared length and CRC |
| `text_matches` | CRC accepted and decoded text exactly matches the provided reference |
| `payload_bits_compared` | Full reference payload size when synchronization and the window permit evaluation |
| `payload_bit_errors` | Errors in that reference-aligned payload; unavailable when no valid comparison exists |
| `payload_ber` | Errors / compared payload bits; null is unavailable, not zero |
| `ber_unavailable_trials` | Number of recordings excluded from the conditional BER denominator for stated reasons |
| `input_overflow` | Audio callback reported lost input due to buffer overflow |
| `near_full_scale_fraction` | Fraction of samples with absolute amplitude ≥0.999; not proof about every analog stage |
| `input_sha256` | Audio-content identifier used to distinguish recordings and deduplicate reanalysis |
| `original` / `additional` | Actual acquisition batches; order is not rewritten |
| `success` | CRC acceptance with correct reference text |
| `synchronization_failure` | No reliable preamble, sync mismatch or insufficient acquisition header |
| `invalid_frame` | Acquired but rejected frame, including CRC or declared-length failure |

Frozen arrays in `data/` contain only derived plotting values. The representative recording uses 1 ms min/max bounds; the quality arrays use declared 3 ms windows. Original WAVs remain local. Full-frequency PSD metrics are not computed from a cropped figure. CI columns describe nominal exact-binomial intervals; no p-values or causal effects are implied.

Code files, protocol keys, literal decoded-text `.txt` fixtures and raw machine metadata are not duplicated as translated evidence. Every human-facing explanation, README, caption and research figure has English/Chinese versions. Only C's material is localized; team-root and other-member files are unchanged.
''',r'''
# 数据字典与翻译边界

原始机器数据保持不变。英文字段是稳定接口标识，不是未翻译的说明；房间标签和解码UTF-8消息保留实际记录/传输值，应在配套说明中解释，不原地改写证据。

| 字段/类别 | 定义 |
|---|---|
| source=acoustic | 用户报告的手机/麦克风试验，软件不能仅凭WAV判定来源 |
| source=synthetic | 生成文件或模型检查，不进入真实接收比例 |
| distance_m=null | 精确距离未知；首次“不超过1米”的上界另存 |
| volume_percent | 手机近似滑块档位，不是实测声压 |
| crc_ok | 解码器接受同步字、声明长度和CRC |
| text_matches | CRC通过且恢复文字与参考完全一致 |
| payload_bits_compared | 同步及窗口允许时完整参考载荷位数 |
| payload_bit_errors | 参考对齐载荷错误数；无法比较时不可用 |
| payload_ber | 错误数/比较载荷位；null为不可用而非零 |
| ber_unavailable_trials | 因说明的原因未进入条件BER分母的录音数 |
| input_overflow | 音频回调报告输入缓冲溢出导致丢样 |
| near_full_scale_fraction | 绝对幅度≥0.999的采样占比，不证明所有模拟前级情况 |
| input_sha256 | 区分音频及去重重分析的内容标识 |
| original / additional | 实际原批/追加采集，不改写顺序 |
| success | CRC通过且参考文字正确 |
| synchronization_failure | 前导不可靠、同步字失配或捕获头不足 |
| invalid_frame | 已捕获但拒绝的帧，包括CRC或声明长度错误 |

data中的冻结数组只包含派生绘图值。完整录音示例用1 ms最小/最大界限，质量数组用明确的3 ms窗口，原始WAV仍在本地。完整频谱指标不从裁剪后的图计算；CI为名义精确二项区间，不意味着p值或因果效应。

代码、协议键、字面解码txt数据和原始机器元数据不伪造为另一种语言证据；全部面向人的说明、README、图注和科研图均有中英版本。本次只本地化C，团队主目录和其他成员文件保持不变。
''')

add('materials/C/11_research_release/QA.md',r'''
# Quality Assurance and Reproducibility

## Numerical integrity

The v2 presentation uses saved numerical arrays and the complete deduplicated trial ledger. It does not alter microphone audio, hard decisions, frame acceptance or capture order. Known-condition acoustic count is 24; one unknown-distance record is retained but not allocated to a measured group. The shared 1 m/50% group is counted once in the study, despite appearing in two comparisons. Selected illustrative captures/windows are declared in captions.

Expected full-trial counts are distance 6/6, 4/6, 0/6 and volume 3/3, 4/6, 3/3. Conditional BER denominators and unavailable recordings remain separate. Original simulation checks, frame tests, synchronization cases and field-tool regressions remain reproducible.

## Typography and layout

Paper figures use 182.88 mm width and at least 9.5 pt text. Presentation figures are 150% larger with at least 14.25 pt text. English uses Arial and Chinese uses Microsoft YaHei; PDF embeds usable font subsets and SVG preserves editable text. Quantitative plots use white backgrounds, consistent color/line encodings, labeled units and restrained grids.

All multi-panel exports are measured after the final draw. Comparable plot rectangles and panel labels are checked at 1.5 pt tolerance. Every final PDF undergoes glyph-size and rendered text/graphic collision checks. The small-sample intervals are explained in METHODS; deterministic simulations have no fabricated error bars. Each panel and full figure is visually inspected, including Chinese glyphs.

## Document and language coverage

Unmarked Markdown is English; `.zh-CN.md` is its Chinese companion. A coverage manifest lists the pairs. The publication-style bundle contains parallel English/Chinese reports, figure captions and data dictionary. Actual payload strings, protocol identifiers and machine-readable raw values are preserved. Only C's files are in scope.

Original prose and old visual outputs are archived before replacement; the v1 ZIP remains unchanged. Compatibility image names may reference an expanded composite figure, while the release's canonical Fig01–Fig07/S1/S2 files define the current version. The archive excludes raw microphone WAVs, environments, caches, private source documents and internal scratch material.

## Final acceptance evidence

Read `qa/audit_summary.json` for final figure-PDF results, per-language/per-mode alignment and collision JSONs for geometry, and the release validation manifest for regression/package checks. Report PDFs are additionally checked from decoded text spans with a compression-aware PDF reader; the simple content-stream scanner cannot decode their layered ASCII85/Flate encoding, and that unsupported diagnostic is retained rather than called a pass. Report font/page checks are recorded separately. Rerendering without an auditor does not inherit a previous pass. A clean static or geometry check cannot establish scientific correctness, independence or generalizability; those limits remain in the report.
''',r'''
# 质量检查与复现

## 数值完整性

v2使用保存的数值数组及完整去重账本，不改变原始音频、硬判决、帧接收或采集顺序。已知条件24条，距离未知一条保留但不分配到量定组；1米/50%六条虽然出现于两类图，在研究总数中只计一次。示例录音和窗口的选择均在图注说明。

全样本距离结果应为6/6、4/6、0/6，音量为3/3、4/6、3/3。条件BER分母和不可用试次分开；原模拟、帧、同步和实测工具检查均可复跑。

## 字体与版式

论文图宽182.88 mm、最小9.5 pt；演示图物理尺寸150%、最小14.25 pt。英文Arial，中文微软雅黑；PDF嵌入可用字体子集，SVG保留可编辑文字。白底、统一颜色/线型、标注单位及克制网格。

多面板在最终绘制后测量，以1.5 pt容差检查绘图区和面板字母对齐。每份最终PDF检查字形尺寸及文字/图形碰撞。小样本区间在METHODS解释，确定性仿真不伪造误差条；逐面板和整图目视检查，并检查中文显示。

## 文档与语言覆盖

无语言后缀Markdown为英文，.zh-CN.md为对应中文，覆盖清单列出全部配对。科研版交接包含中英报告、图注和数据字典；实际载荷字符串、协议标识和原始机器值保持不变。范围仅限C。

替换前保存原说明及旧图，v1压缩包不变。旧图兼容文件名可能指向内容更完整的组合图；当前权威版本以本目录Fig01–Fig07、S1、S2为准。包中不含原始麦克风WAV、虚拟环境、缓存、私人来源文档或内部临时文件。

## 最终检查证据

最终图形PDF检查见qa/audit_summary.json；逐语言/用途的对齐和碰撞JSON保留几何证据，发布验证清单记录回归和包检查。报告PDF另用可处理压缩的PDF读取器检查解码后文字跨度；简单内容流扫描器不支持其ASCII85/Flate分层编码，该诊断保留，不伪称通过，报告字体/页面检查另行记录。未审查的新渲染不能继承旧版通过状态。静态/几何通过不能证明科学解释、独立性或普适性；这些限制仍写入报告。
''')


def experiment(path,title,purpose,method,result,limits,command,figures,files):
    for language,index in [('en',0),('zh-CN',1)]:
        name=title[index];p=purpose[index];me=method[index];re=result[index];li=limits[index]
        if language=='en':
            body=f'''# {name}\n\nVersion 2 · 2026-12-04 · Member C\n\n## Conclusion\n\n{p}\n\n## Methods and parameters\n\n{me}\n\n## Results\n\n{re}\n\n## Figures and source data\n\nResearch figures: {figures}. The authoritative bilingual files are in ../11_research_release/figures/en and figures/zh-CN. Older image names are compatibility aliases for the corresponding expanded composite figure.\n\nData files: {files}. Machine values and literal payload strings remain unchanged. Full definitions and statistical caveats are in ../11_research_release/METHODS.md.\n\n## Reproduce\n\n```powershell\n.\\.venv\\Scripts\\python.exe -m {command}\n```\n\nRun from the repository root. The command does not open the microphone unless it is specifically the manual recording command. Use the research renderer for the optimized v2 visual output.\n\n## Limitations and course mapping\n\n{li}\n\nThe mapping follows the supplied project execution plan. Actual course-slide page numbers still need verification against the course files. Simulation results are not relabeled as measurements.\n\n## Report contribution\n\n{p}\n\n{me} {re}\n\n{li}\n'''
        else:
            body=f'''# {name}\n\n2026-12-04，v2，成员C\n\n## 结论\n\n{p}\n\n## 方法与参数\n\n{me}\n\n## 结果\n\n{re}\n\n## 图与来源数据\n\n科研图：{figures}。权威双语图在../11_research_release/figures/en和figures/zh-CN。旧图文件名作为对应扩展组合图的兼容入口。\n\n数据文件：{files}。机器值和实际载荷字符串不改写；完整定义及统计边界见../11_research_release/METHODS.zh-CN.md。\n\n## 复跑\n\n```powershell\n.\\.venv\\Scripts\\python.exe -m {command}\n```\n\n从仓库根目录运行。除明确的手动录音命令外，不会开启麦克风。优化后的v2图请使用科研绘图模块。\n\n## 局限及课件映射\n\n{li}\n\n知识点依据执行方案，实际课件页码仍需对照课件本体核验；仿真结果不改称实测。\n\n## 报告供稿\n\n{p}\n\n{me} {re}\n\n{li}\n'''
        DOCUMENTS.setdefault(path,{})[language]=body


experiment('materials/C/01_phase/summary.md',('Two-tone phase-response validation','双音相位响应验证'),
 ('A separate 100/200 Hz two-tone simulation follows signed cosine recovery gain over all 73 phase settings; maximum gain error is about 2.60e-6.',
  '独立的100/200 Hz双音仿真在73个相位设置下符合带符号余弦增益，最大增益误差约2.60e-6。'),
 ('At 48 kHz and a 4 kHz carrier, the weighted two-tone message is coherently recovered with a 500 Hz sixth-order SOS forward-backward low-pass. Phase spans 0–360 degrees in 5-degree steps. The same interval excludes 0.1 s at each edge; gain is projection on the original message and amplitude is the nonnegative RMS ratio.',
  '采用48 kHz采样和4 kHz载波，加权双音经相干混频及六阶500 Hz SOS双向低通恢复。相位0~360度，步长5度；所有条件统一排除前后各0.1秒边缘。增益为原信号投影，幅值为非负RMS比。'),
 ('Recovery at 0 degrees, suppression near 90 degrees and reversal at 180 degrees are retained. Gain follows cos(phi), whereas RMS ratio follows its absolute value. The full numerical CSV and saved waveforms are preserved.',
  '保留0度恢复、90度附近抑制及180度反相现象；带符号增益符合cos(phi)，RMS比符合其绝对值，完整CSV和保存波形保留。'),
 ('This is deterministic offline simulation, not an acoustic precision estimate. It is distinct from the later 440 Hz plan-aligned example. No uncertainty bars or measured-room claim are added.',
  '这是确定性离线仿真，不是声学精度估计，与后续对齐方案的440 Hz实验不同；不添加伪造误差条或房间测量结论。'),
 'C_modem.phase_experiment','FigS1','phase_response.csv; phase_summary.json; waveforms.npz; recovery_window.csv')

experiment('materials/C/02_text_loopback/summary.md',('UTF-8 framing and PCM16 text loopback','UTF-8组帧与PCM16文字往返'),
 ('The default 30-byte mixed-language payload passes both floating-waveform and PCM16 file loopback, with accepted CRC and no bit errors.',
  '默认30字节中英混合载荷通过浮点波形及PCM16文件往返，CRC通过、比特零错误。'),
 ('The public six-function modem converts UTF-8 in MSB-first order, adds sync/byte length/CRC, modulates at 4 kHz/50 baud and demodulates with known timing and phase. The default frame has 272 bits and lasts 5.44 s. A 0.8 signal scale avoids intentional full-scale clipping when saving mono 48 kHz PCM16.',
  '公共六函数按UTF-8高位先发编码，添加同步字、字节长度和CRC，在4 kHz/50 baud调制，并在已知起点相位下解调。默认帧272比特、5.44秒，保存48 kHz单声道PCM16前乘0.8以避免主动满幅削波。'),
 ('Eight frame checks cover independent CRC division, known UTF-8 vectors, empty and 255/256-byte limits, malformed frames and all single-bit flips of a 128-bit test frame. Twelve full text/BPSK cases cover six texts at two carriers. The default decoded Chinese text remains literal evidence, not a translated English result.',
  '8项帧检查覆盖独立CRC长除法、UTF-8已知向量、空载荷及255/256字节边界、坏帧和128比特测试帧的全部单比特翻转；12组完整文字/BPSK覆盖六文本两载波。默认解码中文保留为实际证据，不改写成英文结果。'),
 ('This frame-only WAV has no chirp and is not an acoustic demonstration. CRC detects rather than corrects errors; no arbitrary-error detection guarantee is made. The expected payload is used for evaluation after decoding.',
  '此WAV仅含比特帧，不含前导，不是空气传输演示。CRC检错不纠错，也不保证识别任意错误；发送参考只在解码之后评估。'),
 'C_modem.text_loopback','Protocol description; acoustic example in Fig07','demo_result.json; demo_frame_only.wav; demo_recovered.txt; C_modem/results/frame_checks.json')

experiment('materials/C/03_sync/summary.md',('Automatic packet acquisition and fixed phase correction','自动帧捕获与固定相位校正'),
 ('All 90 predeclared synthetic synchronization cases recovered the exact text; all seven invalid-recording categories were rejected.',
  '90组预设同步仿真均准确恢复文字，7类无效录音均被拒绝。'),
 ('Two carriers, three sample delays (0, 1, 6577), five phases (0/45/90/180/270 degrees) and three noise settings (none/0/10 dB) form the grid. Gain is seeded in 0.1–0.8. A complex chirp correlation locates the packet; the known sync signs estimate constant phase. The receiver never receives the true impairment parameters.',
  '两载波、三延迟0/1/6577采样、五相位0/45/90/180/270度和无噪声/0/10 dB构成网格，增益在0.1~0.8由固定种子产生。复前导相关定位、同步字符号估固定相位；接收器不接收真实扰动参数。'),
 ('Maximum start error in this grid was zero samples; maximum phase error was approximately 0.817 degrees. The default noisy PCM16 example estimates 72.888 degrees from a synthetic 73-degree offset and restores the message. Silence, noise-only, short/preamble-only, truncated, bad-payload and bad-sync inputs remain explicit failures.',
  '本批最大起点误差0采样、相位误差约0.817度。默认含噪PCM16例把73度估为72.888度并恢复文字。静音、纯噪声、短/仅前导、截断、坏载荷和坏同步均明确拒绝。'),
 ('This is a fixed-phase, single-candidate receiver. It does not track persistent frequency/clock drift or search continuous frames. The synthetic noise/channel check does not replace D2 room-response evaluation; seven negatives do not estimate a general false-alarm rate.',
  '这是固定相位、单候选接收器，不跟踪持续频偏/时钟漂移，也不搜索连续帧。仿真不替代D2房间响应评估，7个负例也不能估计普遍误报率。'),
 'C_modem.sync_demo','Methods; actual acquisition example in Fig07','sync_cases.csv; sync_checks.json; sync_demo_result.json; transmit_with_preamble.wav; simulated_recording.wav')

experiment('materials/C/04_analog/summary.md',('440 Hz analog modulation, phase and frequency offset','440 Hz模拟调制、相位与频偏'),
 ('The 440 Hz plan-aligned example produces the predicted translated sidebands, cosine phase gain and 1/5/20 Hz signed beats.',
  '对齐执行方案的440 Hz实验产生预期搬移边带、余弦相位增益及1/5/20 Hz带符号拍频。'),
 ('A 0.8-amplitude 440 Hz sine modulates 4 kHz at 48 kHz sampling for 4 s. Recovery uses a factor-two mixer and sixth-order 1,200 Hz SOS forward-backward low-pass. Phase tests use 0/30/60/90 degrees; offset tests use +1/+5/+20 Hz. All errors use the same middle 2 s.',
  '0.8幅度440 Hz正弦在48 kHz下调制4 kHz、时长4秒；2倍混频及六阶1200 Hz SOS双向低通恢复。相位0/30/60/90度，频偏+1/+5/+20 Hz，误差统一用中间2秒。'),
 ('Two-sided sidebands are ±3560 and ±4440 Hz. Measured phase gains are approximately 0.9999942/0.8660204/0.4999971/0. Signed beat frequencies are exactly the corresponding FFT bins 1/5/20 Hz; recovery NRMSE stays below 5.20e-6. Signed-envelope error stays below 6.59e-6.',
  '双边边带为±3560、±4440 Hz；相位增益约0.9999942/0.8660204/0.4999971/0。带符号拍频落在1/5/20 Hz对应FFT频点，恢复NRMSE小于5.20e-6，带符号包络误差小于6.59e-6。'),
 ('Offline forward-backward filtering is noncausal. Numerical agreement is not a physical precision claim. Signed gain and nonnegative envelope repetition differ; demonstrating offset does not implement its correction in the actual digital receiver.',
  '双向滤波离线非因果；数值吻合不代表物理测量精度。带符号增益与非负包络重复率不同；频偏演示不等于数字接收器已经补偿频偏。'),
 'C_modem.analog_experiment','Fig01; Fig02; Fig03','analog_summary.json; spectrum_peaks.csv; phase_440.csv; frequency_offset_results.csv; modulation_data.npz; beat_*_hz_data.npz')

experiment('materials/C/05_pulse/summary.md',('Rectangular and Hann-smoothed BPSK spectra','矩形与Hann平滑BPSK频谱'),
 ('For the same 512 bits, one-symbol Hann smoothing reduces the normalized out-of-band fraction by 47.31 dB while retaining the tested noiseless decisions.',
  '相同512比特下一符号Hann平滑使归一化带外占比相对下降47.31 dB，并保持本次无噪声判决。'),
 ('At 48 kHz/4 kHz/50 baud, a unit-sum 961-sample symmetric Hann kernel smooths rectangular baseband using edge extension and centered alignment. Both Welch spectra use 1 s Hann analysis windows, 50% overlap, no detrending and individual unit-total-power normalization. All 24,001 frequency bins enter metrics.',
  '48 kHz/4 kHz/50 baud下，以单位和961采样对称Hann核对矩形基带作边值延拓与居中平滑。两Welch谱均用1秒Hann分析窗、50%重叠、不去均值，再分别单位总功率归一化，24001频点全部进入指标。'),
 ('Outside the predeclared ±150 Hz band, fractions are 3.37452% and 0.0000626794%. Symmetric 99% power widths are 1032 and 76 Hz; the corresponding radii are 516 and 38 Hz. Main 512-bit errors are zero in both branches; 32 compatibility cases at two carriers/four rates/four sequences also have zero errors.',
  '预设±150 Hz带外占比3.37452%与0.0000626794%；99%对称功率全带宽1032与76 Hz，对应半径516与38 Hz。主512比特两分支零错；两载波、四速率、四序列的32组兼容检查也均零错。'),
 ('One fixed-seed sequence is a descriptive comparison, not a multi-seed confidence estimate. Average signal power and delay treatment change; no noisy-room BER benefit is established. This local experiment does not replace the official rectangular transmitter.',
  '固定单序列仅支持描述性比较，不是多种子置信估计。平均功率与延迟处理变化，尚未建立含噪房间BER收益；独立实验不替换正式矩形发送器。'),
 'C_modem.pulse_experiment','Fig04','pulse_summary.json; psd_all_frequencies.csv; source_bits.npy; baseband_data.npz; *_passband.npz; demodulation_checks.csv')

experiment('materials/C/07_acoustic/summary.md',('First acoustic evidence and subsequent near-distance repeats','首次声学证据与后续近距离重复'),
 ('Actual phone-to-computer OUC reception is established; the first recording has unknown exact distance and is kept separate from measured groups.',
  '已经取得手机到电脑真实OUC接收证据；首次精确距离未知，单独保留，不混入量定距离。'),
 ('The user recorded 15 s of 48 kHz mono PCM16 using a Realtek microphone array, with an iPhone 15 Pro in a dormitory. The first reported distance was no more than 1 m, not a measured 0.3 m. Later instructed 0.3 m recordings form their own group at approximately 50% volume.',
  '用户在宿舍用iPhone 15 Pro播放，Realtek麦克风阵列录15秒48 kHz单声道PCM16。首次仅报告不超过1米，不能记成量定0.3米；后续按要求的0.3米、约50%组另行统计。'),
 ('The first 56-bit frame passes CRC and restores OUC, with 0/24 payload errors. Subsequent 0.3 m original/additional batches are 3/3 and 3/3, totaling 6/6 and 0/144 payload errors. All input-overflow flags are false; two additional preambles reach digital full scale and remain included with quality notes.',
  '首次56比特帧CRC通过、恢复OUC，载荷0/24错误。后续0.3米原批和追加各3/3，合计6/6、载荷0/144；输入溢出均false，两个追加前导达到数字满幅，带质量备注保留。'),
 ('A successful short packet is not proof of long-message or long-term reliability. The filename of the first recording is not evidence of its distance. A declared example and quality windows are illustrations; full-trial aggregates remain authoritative.',
  '短包成功不证明长消息或长期可靠性；首次文件名也不是距离证据。选用示例和质量窗口只用于说明，全试次汇总仍为依据。'),
 'C_modem.rx --summary','Fig05; Fig07; FigS2','data/raw/C/1204_C_d03_v1.wav (local only); d03_repeat_summary.json; C_modem/results/field_trials/')

experiment('materials/C/08_distance/summary.md',('Acoustic distance study: all original and additional trials','真实距离实验：全部原批与追加'),
 ('At approximately 50% phone volume, 0.3/1/2 m each have six independent recordings, with 6/4/0 successful OUC frames.',
  '约50%音量下0.3/1/2米各六条独立录音，成功OUC帧数分别6/4/0。'),
 ('The same phone, dormitory, 4 kHz/50 baud OUC waveform and baseline receiver are used. Each trial is 15 s, mono 48 kHz PCM16. Original three and additional three trials are retained separately. An early unknown-distance recording and generated files are excluded only from the measured-distance grouping, not deleted.',
  '沿用同手机、宿舍、4 kHz/50 baud OUC及基线接收器；每条15秒48 kHz单声道PCM16，原三次和追加三次分开留档。首次未知距离及生成文件仅不进入量定距离组，并未删除。'),
 ('Original/additional success counts are 3/3+3/3, 1/3+3/3 and 0/3+0/3. Conditional payload error counts are 0/144, 0/120 and 6/48; unavailable recordings are 0, 1 and 4. One 2 m length field is read as 131 instead of 3 bytes, so an incomplete-frame message is not evidence of an early recording stop.',
  '原批/追加成功数依次3/3+3/3、1/3+3/3、0/3+0/3；条件载荷错误0/144、0/120、6/48，不可评估0、1、4条。某条2米把长度3读成131字节，因此帧不完整不能解释为用户提前结束录音。'),
 ('Six trials per distance are still small sequential samples. The data support near-distance capability and a limitation at the tested 2 m setting, not a universal maximum range or a unique physical cause. Failures are not removed or corrected retrospectively.',
  '每距离六次仍是小样本顺序录制。数据支持近距离能力及当前2米设置的局限，不确定普适最大距离或唯一物理原因，失败不删除也不事后改写。'),
 'C_modem.rx --summary','Fig05a; Fig06; FigS2','distance_all_batches_summary.json; distance_results_with_additional.csv; 0_3m_batches.csv; 2m_batches.csv; original distance_baseline_summary.json')

experiment('materials/C/09_volume/summary.md',('Volume study at 1 m with preserved batch identities','1米音量实验与保留批次身份'),
 ('At 1 m, approximately 30/50/70% phone settings give 3/3, 4/6 and 3/3 successes; the 50% total includes original and additional batches.',
  '1米约30/50/70%音量组成功数3/3、4/6、3/3，50%总数包含原批和追加。'),
 ('Phone orientation and computer position were to be held fixed, with the same dormitory/device and OUC file. The 50% initial three recordings are shared with the distance baseline. The later three 50% recordings were explicitly added after observing the first results; order and batch identity are retained.',
  '要求保持朝向和电脑位置，沿用宿舍、设备与OUC文件。50%原三条与距离基线共用；后来三条是看到首批结果后明确追加，真实顺序和批次身份保留。'),
 ('The original 50% batch succeeds 1/3; its additional batch 3/3; all six are 4/6 with conditional payload 0/120 and one unavailable trial. The 30% and 70% groups each have 0/72 payload errors. A full-scale transient in 30% v3 occurs after the packet and is not used as the packet amplitude.',
  '50%原批1/3、追加3/3，六次合计4/6；条件载荷0/120且1条不可评估。30%与70%各0/72载荷错误；30% v3满幅瞬态位于通信包之后，不用整段峰值当通信幅度。'),
 ('Volume is an approximate slider value, not SPL. Sample sizes differ and order is not randomized. The observed nonmonotonic proportions do not establish an optimal level. The separate selected-three table describes only that subset and must not be presented as first or complete acquisition.',
  '音量是近似滑块值而非声压；样本量不同、顺序未随机化，非单调比例不建立最优档位。另有仅选后三条的表，只描述该子集，不得写成首次或全部采集。'),
 'C_modem.rx --summary','Fig05b; Fig06','volume_results_with_additional.csv; 50_percent_batches.csv; 50_percent_additional_summary.json; original volume_summary.json')

experiment('materials/C/10_final_figures/summary.md',('Complete-trial acoustic figure data','全试次实测图数据'),
 ('The optimized v2 composite figures replace the earlier oversized single-panel presentation while preserving all numerical observations.',
  '优化v2组合图取代早期留白较多的单图呈现，全部数值观察保持。'),
 ('Success requires CRC acceptance and exact OUC. Exact binomial intervals are nominal model-based uncertainty. The six 1 m/50% recordings are shared between distance and volume comparisons; 24 independent known-condition recordings support the combined study.',
  '成功要求CRC通过且准确恢复OUC；精确二项区间为有模型假设的名义不确定性。1米/50%六条为两比较共用，合计研究为24条已知条件独立录音。'),
 ('Distances 0.3/1/2 m give 6/6, 4/6, 0/6; volumes 30/50/70% at 1 m give 3/3, 4/6, 3/3. The all-trial figures do not use the selected successful three-recording subset as their denominator.',
  '0.3/1/2米为6/6、4/6、0/6；1米30/50/70%为3/3、4/6、3/3。全试次图不以仅选三条成功记录作为分母。'),
 ('Intervals assume independent equal-rate trials within a nominal setting. Sequential small batches, acoustic/gain variation and approximate controls prevent a causal interpretation or a universal reliability claim. See the updated methods and captions.',
  '区间假设名义条件内独立、同成功率；顺序小批次、声学/增益变化及近似控制阻止因果解释或普适可靠性结论，详见新版方法与图注。'),
 'C_modem.research_figures --language both --mode both','Fig05; Fig06','figure_data.json (v1 snapshot); ../11_research_release/data/distance_groups.csv; volume_groups.csv')


add('materials/C/11_research_release/METHODS.md',r'''
# Methods and Statistical Definitions

## 1. Common signal conventions

The shared sampling rate is 48,000 Hz, mono. Default communication carrier and symbol rate are 4,000 Hz and 50 baud, giving 960 samples per symbol. The 7,000 Hz carrier is available to D1 and is included in compatibility checks. Public modulation requires integer fs/baud, maps bit 0 to -1 and bit 1 to +1, and multiplies the rectangular baseband by a continuous cosine carrier. It returns one-dimensional float64 samples with a peak no greater than one.

Public demodulation multiplies by the same-frequency/same-phase carrier, sums within each complete symbol and decides from the sign. The input must already be aligned at the first symbol. This integrate-and-dump decision is the rectangular-symbol matched-filter statistic used here; it is not claimed to be an implementation of every low-pass/center-sampling receiver described in the plan.

## 2. UTF-8, frames and CRC

Text becomes UTF-8 bytes, with the most significant bit first within each byte. Length is the number of bytes, not characters; valid payload sizes are 0–255 bytes. `build_frame` adds the 16-bit sync word 1010110011100001, an 8-bit length, payload and 8-bit CRC. It does not add the audio chirp. `parse_frame` accepts exactly one complete bit frame beginning at the sync word and rejects truncation or extra bits.

CRC width is 8 bits, polynomial 0x07, initial value 0, no input/output reflection and final XOR 0. Coverage is the length byte followed by payload bytes; the sync word is checked separately. An independent integer-polynomial-division test and a known check vector validate the implementation. CRC is error detection, not correction, and cannot guarantee detection of arbitrary multiple-bit errors.

Invalid UTF-8 bytes become question marks; valid U+FFFD characters are retained. An incomplete trailing byte becomes one question mark. Invalid bit values or dimensions remain argument errors. Failed frames do not release decoded text.

## 3. Analog and phase experiments

The plan-aligned example uses m(t)=0.8 sin(2π·440t) and s(t)=m(t)cos(2π·4000t), sampled for 4 s. Coherent recovery multiplies s(t) by twice the local cosine and applies a sixth-order Butterworth low-pass at 1,200 Hz using forward-backward SOS filtering. The factor two compensates for the cosine-product factor one half. Without it, gains would be halved but would still be proportional to cos(phi).

Phase offsets are 0, 30, 60 and 90 degrees. Numerical gain is the projection dot(y,m)/dot(m,m). Waveform NRMSE is norm(y−m·cos(phi))/norm(m), avoiding division by a nearly zero expected output at 90 degrees. All conditions use the same steady-state evaluation interval, 1≤t<3 s, leaving 1 s at each end for filter-edge isolation. Actual steady-state waveforms, rather than only an analytic sketch, are shown.

A separate earlier experiment uses a weighted 100/200 Hz two-tone message, 500 Hz low-pass and a 0–360-degree sweep in 5-degree steps. Its 73 points are retained as supplementary evidence, not relabeled as 440 Hz data. Signed gain is compared with cos(phi); RMS(y)/RMS(m), a nonnegative quantity, is compared with |cos(phi)|.

## 4. Frequency offset

With local carrier fc+Δf and zero phase offset, the expected recovered signal is m(t)cos(2πΔf t). Predeclared Δf values are +1, +5 and +20 Hz. A second mixing operation using the known 440 Hz sine and a sixth-order 100 Hz low-pass extracts signed gain without dividing samplewise by a signal that crosses zero. The same middle 2 s interval is used for all numerical errors and the signed-gain FFT; its frequency-bin spacing is 0.5 Hz.

Display windows differ only to make the three beat rates legible. The nonnegative envelope |cos(2πΔf t)| repeats every half-cycle; do not confuse that repetition with the reported signed-gain frequency. This experiment demonstrates offset effects and does not add frequency tracking to the digital receiver.

## 5. Pulse smoothing and spectral normalization

One fixed generator seed, 20261204, creates 512 bits. The rectangular and smoothed branches use identical bits, carrier and rate. Smoothing convolves the rectangular baseband with a unit-sum symmetric Hann kernel spanning one 20 ms symbol: 961 samples including both endpoints. Edge-value extension and centered extraction retain length and remove the known offline delay. This is Hann convolution smoothing, not a root-raised-cosine/Nyquist pulse-shaping claim.

Both PSD estimates use one-sided Welch density, a 48,000-sample Hann analysis window, 24,000-sample overlap and no detrending. The 10.24 s signal gives 19 overlapping segments and 1 Hz frequency spacing. This 1 s analysis window is distinct from the 20 ms smoothing kernel.

Each PSD is divided by its full-spectrum integral, so its discrete integral equals one. The predeclared in-band interval is fc±150 Hz, including boundary bins. Out-of-band fraction is the power outside that interval divided by total power. Improvement is 10log10(rectangular fraction / smoothed fraction). The symmetric 99% bandwidth is twice the smallest carrier-centered radius containing at least 99% of power; it is not a first-null or strict cutoff bandwidth. All 24,001 positive-frequency bins are used for metrics. Log plots use a positive display floor of 1e-12; that floor does not enter the metrics.

The original waveform mean-square powers are also reported because equal-peak smoothing lowers mean power. A unit-power spectral comparison does not establish improved BER at a fixed phone volume. Thirty-two compatibility conditions combine two carriers, four symbol rates and random/constant/alternating sequences, with 128 bits each; these are noiseless, aligned tests, not room-channel experiments.

## 6. Acquisition and fixed phase correction

The audio packet is a 0.3 s linear chirp centered on the chosen carrier with a ±1 kHz sweep and Tukey alpha 0.1, then 0.1 s silence, then the BPSK bit frame. The receiver uses complex-template correlation magnitude, normalized by sliding signal energy and template energy with a factor sqrt(2). The threshold 0.35 was fixed before the reported field trials. It selects the strongest candidate, not all possible frames.

The known chirp/silence durations determine the data start. Complex mixing and per-symbol integration yield I/Q statistics. Multiplying the first 16 symbol statistics by the known sync signs and summing estimates fixed phase; rotation produces hard decisions. The sync word, declared length and CRC must pass before text is released. The optional diagnostics preserve hard decisions for post-decoding evaluation. The sent reference is not supplied to acquisition, phase estimation or decisions.

Synthetic validation uses Hilbert analytic-signal phase rotation, sample delays and seeded AWGN. SNR refers to the mean power of the phase/gain-adjusted packet, including its internal silence but excluding external padding. These checks do not reproduce a measured room response and do not replace D2's channel study.

## 7. Acoustic acquisition and trial accounting

The user played the same 2.12 s OUC WAV on an iPhone 15 Pro and recorded with a Realtek microphone array in a dormitory. Each recording is 15 s, 48 kHz, mono PCM16. Distances and slider levels are user-reported nominal settings; volume is approximate and is not calibrated SPL. Instructions held phone orientation/computer position fixed, but these controls were not independently instrumented. Recording order was not randomized.

There are 24 known-condition independent recordings: six at each of 0.3/1/2 m near 50% volume, plus three each at 1 m near 30% and 70%. The six 1 m/50% recordings are shared by distance and volume analyses. One early unknown-distance recording remains separately traceable and is not assigned to a measured group. Repeated decoding of identical audio is deduplicated; it does not create another acoustic replicate. Original and additional batches remain identifiable.

Frame/reference-message success requires CRC acceptance and exact agreement with the sent text. Conditional payload BER uses all reference payload bits only when the sync word is accepted, the complete reference window is available and the reference is nonempty. An aligned CRC-failed frame still contributes to BER. No sync, an incomplete window, missing reference or empty payload gives unavailable BER. Error counts and bit denominators, plus unavailable-trial counts, are reported alongside success counts.

Nominal 95% Clopper–Pearson intervals are computed using SciPy's exact binomial proportion interval. Their model assumes independent equal-success-probability recordings within a nominal condition. Small, sequential batches, gain changes or varying acoustic conditions may violate that assumption; intervals are descriptive model-based uncertainty, not causal or long-term reliability guarantees. No hypothesis test or multiple-comparison claim is made.

## 8. Evidence preservation and remaining limitations

No failed trial is removed from aggregate inference. Near-full-scale findings remain in quality metadata: two additional 0.3 m preambles contain such samples; a 30% recording has a separate transient after the packet. No audio samples are repaired for this release. A representative successful recording and quality windows are explicitly selected illustrations, not additional replicates or replacements for the aggregates.

The receiver does not estimate ongoing carrier frequency offset or clock drift, perform multipath equalization or search continuous multi-frame streams. A's measured impulse response has not yet been incorporated. Results use a short three-byte message and one device/room setup; a universal optimal volume, maximum range or zero long-term BER is not established.
''',r'''
# 方法与统计定义

## 1. 公共信号约定

统一采样率48000 Hz、单声道；默认载波4000 Hz、50 baud，每符号960采样。7000 Hz供D1使用，也已纳入兼容检查。公共调制要求fs/baud为整数，0映射为-1、1映射为+1，矩形基带乘连续余弦载波，返回一维float64，峰值不超过1。

公共解调乘同频同相载波，对完整符号求和并按正负判决；输入必须已对齐首符号。这是矩形符号的积分清零/匹配滤波统计量，不声称等同于方案中所有低通后中心采样接收器。

## 2. UTF-8、帧及CRC

文字按UTF-8编码，字节高位先发。长度为字节数而不是字符数，允许0~255字节。build_frame加入16位同步字1010110011100001、8位长度、载荷和8位CRC，不包含音频前导；parse_frame要求从同步字开始且恰好一帧，拒绝截断或尾随比特。

CRC宽8位、多项式0x07、初值0、不反射、最终异或0；覆盖长度字节和载荷，同步字另行检查。独立整数多项式长除法与已知向量用于验证。CRC用于检错，不纠错，也不保证检出任意多比特错误。

非法UTF-8字节替换为问号，合法U+FFFD保留；不足一字节的尾部输出一个问号。非法比特值或维度仍报参数错误。失败帧不释放文字。

## 3. 模拟与相位实验

对齐方案的实验采用m(t)=0.8 sin(2π·440t)，s(t)=m(t)cos(2π·4000t)，时长4秒。相干解调乘2倍本振，再用六阶1200 Hz Butterworth SOS双向低通。系数2补偿余弦相乘的1/2；不乘2时增益减半，但仍与cos(phi)成正比。

相位为0、30、60、90度。数值增益为dot(y,m)/dot(m,m)，波形NRMSE为norm(y−m·cos(phi))/norm(m)，避免90度理论输出近零时除零。所有条件统一用1≤t<3秒评估，前后各留1秒隔离滤波边缘；图中显示真实离线滤波稳态波形，不仅是解析示意。

此前另有100/200 Hz加权双音、500 Hz低通的独立实验，以5度步长扫描0~360度。73点完整保留为补充图，不改标为440 Hz数据。带符号增益对照cos(phi)，非负RMS(y)/RMS(m)对照|cos(phi)|。

## 4. 频偏

本振为fc+Δf且相位差零时，理论恢复信号为m(t)cos(2πΔft)。预设频偏为+1、+5、+20 Hz。用已知440 Hz正弦再次混频并经六阶100 Hz低通，提取带符号增益，不逐采样除以会过零的信号。数值误差及增益FFT均使用相同中间2秒，FFT频率间隔0.5 Hz。

不同展示窗口仅用于辨认拍频。非负包络|cos(2πΔft)|每半周期重复，不应与所报带符号增益频率混淆。本实验展示频偏影响，没有给数字接收器加入频偏跟踪。

## 5. 脉冲平滑与频谱归一化

固定种子20261204生成512比特；两分支用同样的比特、载波与速率。平滑将矩形基带与单位和、对称Hann核卷积，核跨一个20 ms符号，含两端点共961采样。边值延拓和居中截取保持等长并去掉已知离线延迟；这是Hann卷积平滑，不宣称为根升余弦或完整Nyquist成形。

两分支均采用单边Welch密度、48000采样Hann分析窗、24000重叠、不去均值。10.24秒信号形成19个重叠段，频率间隔1 Hz；1秒分析窗与20 ms平滑核是不同环节。

每条PSD除以完整频谱积分，使离散积分为1。带内预设fc±150 Hz，边界点计入带内；带外占比为其外功率/全部功率，改善为10log10(矩形占比/平滑占比)。99%对称带宽是包含至少99%功率的最小载波对称半径的两倍，不是首零点或严格截止带宽。指标使用全部24001个单边频点；对数图正下限1e-12仅用于显示，不进入指标。

另报原波形均方功率，因为同峰值平滑会降低平均功率；单位功率频谱比较不能证明固定手机音量下BER改善。32组兼容检查由两载波、四速率和随机/常量/交替序列组成，每组128比特，均为已同步无噪声检查，不是房间信道实验。

## 6. 前导与固定相位校正

音频包包含0.3秒线性chirp（以载波为中心±1 kHz，Tukey alpha=0.1）、0.1秒静音及BPSK帧。接收端计算与复模板的相关模值，按滑动信号能量与模板能量归一化并乘sqrt(2)。0.35门限在本批实测前已确定，只选择最强候选，不搜索所有帧。

已知前导和静音时长确定数据起点；复混频与逐符号积分产生I/Q。前16个符号与已知同步字±1相乘后求和、取角度估计固定相位，旋转后硬判决。同步字、声明长度和CRC都通过才释放文字。可选诊断保留硬判决供事后评估；发送参考不提供给定位、估相位或判决。

同步仿真通过Hilbert解析信号旋转、采样延迟和固定种子白噪声实现。SNR参考相移/增益后整包平均功率，含包内静音、不含包外空白；不代表真实测量房间，也不替代D2信道实验。

## 7. 真实采集与试次统计

用户在宿舍用iPhone 15 Pro播放相同2.12秒OUC音频，电脑Realtek麦克风阵列录音。每条15秒、48 kHz、单声道PCM16。距离和音量是用户报告的名义设置；音量近似且未校准为声压。要求手机朝向/电脑位置保持不变，但未独立仪器化核验，录制顺序也未随机化。

24条已知条件独立录音包括：约50%音量下0.3/1/2米各6条，加1米约30%及70%各3条。1米/50%六条被距离和音量比较共用。首次距离不确定的一条单列，不分配到量定距离。相同音频重复解码按内容去重，不算新的独立录音；原批和追加身份保留。

帧/参考文字成功要求CRC通过且恢复文字完全一致。条件载荷BER仅在同步字通过、参考载荷窗口完整且参考非空时比较全部参考载荷比特；CRC失败但对齐的载荷仍参与BER。未同步、窗口不全、无参考或空参考均记BER不可用；同时报告错误比特、分母和不可用试次数。

名义95% Clopper–Pearson区间由SciPy精确二项比例区间计算，模型假设名义条件内独立、同成功概率。小样本、顺序批次、增益及声学状态变化可能不满足该假设；这些是描述性模型区间，不是因果或长期可靠性保证。本版不进行假设检验或多重比较结论。

## 8. 证据保留及局限

汇总不删除失败。两个新增0.3米前导有接近满幅采样；另一个30%录音在通信包结束后有瞬态，质量信息均保留，没有修补音频。成功示例和质量窗口明确属于选取的说明性示例，不作为额外重复，也不替代汇总。

当前不估计持续频偏或时钟漂移、不做多径均衡，也不搜索连续多帧。尚未接入A的真实冲激响应。数据是短三字节消息、单一设备/房间设置，不能确定普适最优音量、最大距离或长期零BER。
''')

add('materials/C/11_research_release/REPORT.md',r'''
# Acoustic Text Transmission: Experiments, Evidence and Limits

## Executive result

Member C's software and experiments satisfy the local technical requirements due on December 8: analog modulation/recovery, a phase-response curve and the initial public modem functions. The work also includes a complete UTF-8/frame/CRC path, automatic start and fixed-phase correction, pulse-smoothing and carrier-offset demonstrations, and real phone-to-computer trials. Formal repository delivery, team integration and M's acceptance remain pending.

## Experimental logic

The evidence follows a progression: establish modulation in a controlled simulation; perturb phase and frequency; examine pulse-spectrum trade-offs; then test the complete short-message path in real recordings. Separate figures preserve those roles. Simulation is not described as acoustic measurement, selected examples are not additional replicates, and full-trial statistics are not replaced by a successful subset.

## Analog verification

A 440 Hz sine modulates a 4 kHz carrier at 48 kHz sampling. The two-sided spectrum contains the predicted translated components at ±3560 and ±4440 Hz. With the compensating factor-two mixer, measured gains at 0/30/60/90 degrees are approximately 0.9999942, 0.8660204, 0.4999971 and 0. The same-frequency model predicts cos(phi). The separate full-cycle two-tone test retains 73 phase points and distinguishes signed gain from a nonnegative RMS ratio.

Local frequency offsets of 1, 5 and 20 Hz generate signed beats at those frequencies. Recovery-waveform NRMSEs are approximately 4.09e-6, 4.16e-6 and 5.20e-6 against the analytic product, using a common middle 2 s interval. These are deterministic offline numerical errors, not acoustic BER or proof that persistent offset tracking is implemented.

## Pulse-spectrum experiment

One-symbol Hann smoothing is compared with rectangular BPSK using the same 512 bits and the same 4 kHz/50 baud settings. After each Welch PSD is normalized to its own full-spectrum total power, the fraction outside fc±150 Hz changes from 3.37452% to 0.0000626794%, a 47.31 dB relative-fraction reduction. Symmetric 99% power bandwidth changes from 1032 to 76 Hz. Both branches decode the principal sequence without error, and all 32 noiseless compatibility cases pass.

This comparison demonstrates a spectral redistribution for the chosen signal and filter. It does not imply a universal 47 dB room-channel improvement: average waveform power changes, centered filtering removes delay offline, and no noisy/multipath shaped-pulse link is evaluated.

## Complete communication path

The chain is text → UTF-8 → bit frame → BPSK → audio → automatic chirp acquisition → sync-based phase correction → decisions → length/CRC checks → text. The decoder only uses known protocol parameters and the sync word; the expected message is supplied later to the evaluator. Software evidence includes 32 BPSK cases with 32,768 error-free bits, eight frame tests, 90 predefined synchronization cases, seven invalid-recording categories and seven field-tool tests.

The actual phone WAV carries OUC, a 3-byte/24-bit payload in a 56-bit frame. CRC-accepted OUC has been recovered from real recordings; this establishes the near-distance short-message capability required by the plan. It does not establish arbitrary-length text performance.

## Real distance results

All original and additional trials at approximately 50% phone volume are included:

| Distance | Original batch | Additional batch | Combined successes | Conditional payload errors/bits | BER unavailable |
|---|---|---|---|---|---|
| 0.3 m | 3/3 | 3/3 | 6/6 | 0/144 | 0 |
| 1 m | 1/3 | 3/3 | 4/6 | 0/120 | 1 |
| 2 m | 0/3 | 0/3 | 0/6 | 6/48 | 4 |

The initial 2 m batch failed at preamble acquisition. The additional 2 m batch produced a sync mismatch, a CRC failure and an incorrect length field. A declared length of 131 bytes instead of 3 explains the latter receiver message of an incomplete frame; it is not evidence that the user stopped the recorder early. Failures remain scientifically relevant limits of this receiver and setup.

## Volume and batch results

At 1 m, approximately 30%, 50% and 70% volume groups give 3/3, 4/6 and 3/3 successes. The initial 50% batch had 1/3 success; the user-requested additional batch had 3/3. Both remain identifiable and contribute to the six-trial result. Equal slider values across different times do not guarantee identical gain, noise or acoustic state, and recording order was not randomized. The observations do not support declaring 30% or 70% universally better than 50%.

There are 24 independent recordings with known conditions, plus one early recording with imprecise distance retained separately. The distance and volume panels share six recordings at 1 m/50%; their sample sizes must not be added directly. The interval whiskers are nominal exact binomial intervals with stated model assumptions, not additional experiments.

## Quality, interpretation and scope

Two additional 0.3 m recordings reached digital full scale during the preamble yet decoded successfully; they remain included with quality notes. A separate transient in one 30% recording occurred after the communication packet. Whole-recording peaks are therefore not treated as direct measures of communication signal amplitude or SNR. No claim of a uniquely identified physical cause is made from these observations.

Frame success and conditional payload BER answer different questions. An aligned CRC-failed frame can have zero payload errors but a corrupted length or checksum. Conversely, an unsynchronized recording has unavailable BER, not zero. The full failure counts are essential to a faithful interpretation of the link.

## Handoff and next work

The local C component is ready for review. D1 and D2 can use the public modem functions and C's synchronization wrapper. M should reconcile the local CRC/chirp supplements with shared documentation. A's measured 48 kHz impulse response and measurement metadata are needed for D2's future room-channel convolution/equalization study; they are not needed to satisfy C's December 8 technical items.

Next steps are actual team integration, course-page verification, final report/PPT incorporation and a successful demonstration/backup video with S. Improving the 2 m link is a separate versioned investigation, not a reason to erase the frozen failures. Raw audio remains local/Git-ignored; the release provides derived evidence and traceable result records without silently changing acquisition history.
''',r'''
# 声学文字传输：实验、证据与边界

## 核心结果

C已完成12月8日的本地技术要求：模拟调制与恢复、相位响应曲线和公共调制解调初版。同时完成了UTF-8/帧/CRC、自动起点与固定相位校正、平滑频谱及频偏演示，以及真实手机到电脑录音。仓库正式交付、团队接入和M验收仍待完成。

## 证据逻辑

实验先在受控仿真中验证调制，再扰动相位和频率、比较脉冲频谱，最后测试真实短消息通路。不同图组承担不同证据角色。仿真不写成声学测量，选用示例不算新增重复，成功子集不替代全部试次。

## 模拟验证

440 Hz正弦在48 kHz采样下调制4 kHz载波，双边谱出现预期±3560和±4440 Hz分量。补偿2倍混频后，0/30/60/90度数值恢复增益约为0.9999942、0.8660204、0.4999971和0，符合cos(phi)。独立的双音完整周期保留73个相位点，并区分带符号增益与非负RMS幅值比。

本振频偏1、5、20 Hz产生对应频率的带符号拍频。在统一中间2秒评估区间，恢复波形相对解析乘积的NRMSE约4.09e-6、4.16e-6、5.20e-6。这是确定性离线数值误差，不是声学BER，也不代表已经实现持续频偏跟踪。

## 脉冲频谱

同一512比特、4 kHz/50 baud下比较矩形与一符号宽Hann平滑。Welch PSD分别按各自完整总功率归一化后，fc±150 Hz之外占比从3.37452%降至0.0000626794%，相对占比下降47.31 dB；99%对称功率带宽从1032降至76 Hz。主序列两分支均零误码，32组无噪声兼容检查也全部通过。

这证明当前信号和滤波器的频谱重分配，不是普适47 dB房间链路改善。平均功率发生变化，居中滤波离线移除了延迟，且没有测试含噪多径的平滑发送通路。

## 完整通信流程

流程为文字→UTF-8→比特帧→BPSK→音频→前导检测→同步字估相位→判决→长度/CRC→文字。接收器仅用协议参数和同步字，发送参考在之后才提供给评估器。软件证据包括32组32768比特零错误、8项帧检查、90组预设同步、7类无效录音及7项实测工具检查。

实际OUC发送包为3字节/24比特载荷、56比特帧，已从真实录音恢复OUC且CRC通过，取得方案要求的近距离短文字证据；这不证明任意长文字性能。

## 真实距离结果

约50%手机音量下保留全部原批和追加：

| 距离 | 原批 | 追加 | 合计成功 | 条件载荷错误/比特 | BER不可用 |
|---|---|---|---|---|---|
| 0.3米 | 3/3 | 3/3 | 6/6 | 0/144 | 0 |
| 1米 | 1/3 | 3/3 | 4/6 | 0/120 | 1 |
| 2米 | 0/3 | 0/3 | 0/6 | 6/48 | 4 |

原2米三次都未可靠检出前导；追加批次分别出现同步字不匹配、CRC失败和长度字段错误。最后一条把3字节误判为131字节，解释了接收器的“帧不完整”，不能据此认定用户提前停止录音。失败是当前接收器和设置的有效边界证据。

## 音量与批次

1米下约30/50/70%音量组成功数为3/3、4/6、3/3。50%原批1/3、用户要求追加后3/3，两个批次身份保留并共同组成六次结果。同滑块档位在不同时间不保证增益、噪声和声学状态相同，且没有随机化录制顺序；不能判断30%或70%普遍优于50%。

共24条已知条件独立录音，首次距离不精确的一条另列。距离与音量图共用1米/50%的六条，不能直接相加样本量。误差线是有模型假设的名义精确二项区间，不是额外重复。

## 质量、解释和范围

两条新增0.3米录音的前导达到数字满幅但仍解码成功，均带质量备注保留。某条30%录音另有通信包结束后的瞬态，因此不能把整段峰值直接当作通信幅度或SNR，也不据此认定唯一物理原因。

帧成功率与条件载荷BER回答不同问题：对齐但CRC失败的帧可能载荷零错而长度/校验错误；未同步录音则BER不可用而非零。完整失败数是解释链路的必要部分。

## 交接与后续

C本地组件可供审阅。D1、D2可使用公共调制解调和C同步包装器，M需统一CRC/前导补充。A的48 kHz真实冲激响应及测量条件用于后续D2房间卷积/均衡，不是C首个DDL前置条件。

下一步是实际团队接入、课件页码核对、最终报告/PPT整合和配合S录制成功演示/备份视频。改善2米链路属于另一个版本，不应删除冻结失败。原始音频留在本地/Git忽略目录，本版提供可追溯派生证据，不改写采集历史。
''')


add('C_modem/README.md',r'''
# Member C — Acoustic Modulation, Synchronization and Evaluation

**Release:** 2026-12-04, research presentation v2. English is the default; the Chinese companion contains the same current facts. This component belongs to C. The team README and the work of A, B, D1 and D2 are outside this localization scope.

## Start here

- `DELIVERY_CHECKLIST.md`: December 8 acceptance and the remaining formal handoff steps.
- `../materials/C/11_research_release/README.md`: research figures, captions, methods and bilingual report.
- `../materials/C/06_tools/README.md`: phone playback, computer recording and trial logging.
- `../materials/C/08_distance/summary.md` and `09_volume/summary.md`: all original and additional acoustic batches.

## Verified state

| Work item | Evidence and present status |
|---|---|
| December 8 technical requirements | Completed locally: analog modulation/demodulation, phase response and the initial public modem functions |
| Digital software path | UTF-8, frame construction, CRC and coherent BPSK; 32 cases and 32,768 bits without error |
| Automatic synchronization | Chirp detection and fixed phase correction; 90 predefined synthetic cases passed; seven invalid-input cases rejected |
| Real short-message transmission | OUC recovered from actual phone-to-computer recordings at 0.3 m |
| Distance data at approximately 50% volume | 0.3 m: 6/6 successes; 1 m: 4/6; 2 m: 0/6 |
| Volume data at 1 m | Approximately 30%: 3/3; 50%: 4/6; 70%: 3/3 |
| Data inventory | 24 independent recordings with known conditions, plus one early recording with unknown exact distance |
| Formal delivery | Not yet committed/pushed, handed off and accepted by M; local completion is not external acceptance |

The 1 m/50% group is shared by both comparisons. Do not count it twice. Every original failure remains in the trial ledger. Three selected successful recordings are an explicitly limited subset, not a replacement for all six trials.

## Run with the project environment

From the repository root in PowerShell:

```powershell
.\.venv\Scripts\python.exe -m C_modem.check_bpsk
.\.venv\Scripts\python.exe -m C_modem.check_frames
.\.venv\Scripts\python.exe -m C_modem.check_sync
.\.venv\Scripts\python.exe -m C_modem.check_field_tools
```

The tests do not open the microphone. Existing dependencies are listed in the team `requirements.txt`; keep the environment, caches and temporary files inside the designated E-drive workspace.

| Experiment | Reproduction module | Results |
|---|---|---|
| Two-tone full-cycle phase response | `C_modem.phase_experiment` | `materials/C/01_phase/` |
| UTF-8 text and PCM16 file loopback | `C_modem.text_loopback` | `02_text_loopback/` |
| Synthetic delay/phase/noise synchronization | `C_modem.sync_demo`, `C_modem.check_sync` | `03_sync/` |
| 440 Hz analog, phase and carrier-offset experiments | `C_modem.analog_experiment` | `04_analog/` |
| Rectangular versus Hann-smoothed BPSK | `C_modem.pulse_experiment` | `05_pulse/` |
| Bilingual research figures from frozen derived data | `C_modem.research_figures --language both --mode both` | `11_research_release/figures/` |

Earlier experiment modules retain their numerical behavior. The research renderer is the authoritative v2 visual output; legacy image filenames are compatibility copies of the corresponding improved composite figure.

## Interfaces for D1 and D2

`common/modem.py` implements `text_to_bits`, `bits_to_text`, `build_frame`, `parse_frame`, `modulate` and `demodulate`, keeping the repository signatures. Public `demodulate` assumes complete symbols aligned at sample zero, with the same carrier frequency and phase. `C_modem.sync.receive_packet` handles chirp acquisition and fixed phase estimation outside that public function.

```python
import numpy as np
from common.constants import FS, FC1, BAUD
from common.modem import modulate, demodulate
bits = np.array([0, 1, 1, 0], dtype=np.int8)
wave = modulate(bits, FC1, BAUD, FS)
assert np.array_equal(bits, demodulate(wave, FC1, BAUD, FS))
```

Protocol details and strict parsing behavior are in `11_research_release/METHODS.md`. CRC and communication-chirp details are C's local implementation choices and still need incorporation into M's shared interface documentation.

## Acquisition and statistics

`tx` creates a versioned WAV and reference manifest. `record` opens the microphone only when explicitly run. `rx` performs decoding and logs one analysis; `rx --summary` rebuilds the aggregate. Original microphone recordings are in Git-ignored `data/raw/C/`. Reanalyzing identical audio does not create another independent recording.

Payload BER is evaluated after decoding, using a reference that is never passed to acquisition or decisions. CRC failures with an aligned, complete payload remain in the BER denominator. Missing synchronization, an incomplete reference window, no reference or an empty reference yield an unavailable BER, not zero.

## Remaining work and boundaries

The local December 8 technical work is complete. Team push/notification, D1/D2 integration, M's acceptance, actual slide-page verification, a successful demonstration video with S and final team integration remain open. A's measured 48 kHz impulse response and measurement metadata are needed later for D2's room-channel simulation, not for the first deadline.

The receiver corrects a fixed phase offset; it does not track persistent carrier frequency offset or sampling-clock drift. Results are short-payload, small-sample observations from one dormitory/device setup. Near-full-scale preamble samples, failed frames, recording order and batch differences are disclosed. The data do not establish a universally optimal volume or a universal communication range.
''',r'''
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
''')

add('C_modem/DELIVERY_CHECKLIST.md',r'''
# December 8 Technical Acceptance and Handoff

**Scope:** C's local component. Requirement source: team README, main revision `d693fa1`, sections 1.1, 1.2, 4.2 and 5. This checklist is not M's approval.

| Required by December 8 | Verifiable evidence | Local result |
|---|---|---|
| Internal analog modulation and recovery | 440 Hz DSB-SC, 4 kHz carrier; zero-phase recovery NRMSE 5.78e-6 | Complete |
| Recovery amplitude versus phase | 0/30/60/90-degree experiment; separate full-cycle 73-point two-tone experiment | Complete |
| Initial public modulate/demodulate functions | Repository signatures; 32 noiseless cases, 32,768 bits and zero errors | Complete |

The 440 Hz carrier-offset experiment, pulse smoothing, full text/frame path, automatic synchronization and acoustic trials are additional progress beyond this minimum.

## Delivery status

- [x] Local technical implementation and reproducible numerical evidence.
- [x] Bilingual figures, methods, results, limitations and C-component package.
- [x] Local regression: 32 BPSK cases; eight frame tests; 90 synchronization cases and seven rejection cases; seven field-tool tests.
- [ ] Commit and push the agreed C files to the team repository.
- [ ] D1/D2 receive the interfaces and confirm their actual integration.
- [ ] User notifies M; M verifies and marks the team progress table.

The precise statement is **technical work complete locally; formal delivery/acceptance pending**. A's measured impulse response, a demonstration video and stable 2 m reception are not prerequisites for the December 8 technical check.

## Receiver contracts

`modulate(bits, fc, baud, fs)` maps 0 to -1 and 1 to +1 and returns mono float64 samples. `demodulate` returns int8 bits, assumes known symbol start and same-frequency/same-phase carrier, and rejects incomplete symbols. fs/baud must be an integer. Shared defaults are 48 kHz, 4 kHz, 50 baud; 7 kHz is also tested.

CRC: polynomial 0x07, initial value 0, no reflection, final XOR 0; length byte and payload are covered, not the sync word. The local chirp is 0.3 s, linear, carrier ±1 kHz, followed by 0.1 s silence. M should reconcile these supplements with the shared interface documentation before team integration.

## Later dependencies

D2 needs A's measured 48 kHz impulse response and measurement metadata for room-channel convolution, BER and equalization. C provides the modem/synchronization code, sent-message references and actual recordings. Course-page verification, full-team integration, final report/PPT and a successful backup video with S remain open.
''',r'''
# 12月8日技术验收与交接

**范围：**C的本地组件。要求依据团队README主分支d693fa1的1.1、1.2、4.2和5节；本清单不代表M批准。

| 12月8日要求 | 可核验证据 | 本地状态 |
|---|---|---|
| 内部模拟调制与恢复 | 440 Hz DSB-SC、4 kHz载波；同相恢复NRMSE 5.78e-6 | 完成 |
| 恢复幅度随相位变化曲线 | 0/30/60/90度实验；另有完整相位周期73点双音实验 | 完成 |
| 公共modulate/demodulate初版 | 保持仓库签名；32组无噪声检查、32768比特零错误 | 完成 |

440 Hz频偏、脉冲平滑、完整文字/帧通路、自动同步及真实录音，是超过上述最小要求的进展。

## 交付状态

- [x] 本地技术实现与可复跑数值证据。
- [x] 双语图表、方法、结果、局限和C组件交接包。
- [x] 本地回归：32组BPSK、8项帧检查、90组同步及7类拒绝、7项实测工具检查。
- [ ] 提交并推送约定的C文件到团队仓库。
- [ ] D1、D2接收接口并确认实际接入。
- [ ] 用户通知M，由M核对并勾选团队进度。

准确结论是：**技术内容本地完成，正式交付及验收待完成。**A的冲激响应、演示视频和2米稳定接收都不是12月8日技术验收的前置条件。

## 接收接口约定

modulate将0映射为-1、1映射为+1，输出单声道float64；demodulate返回int8比特，要求已知符号起点及同频同相载波，拒绝不完整符号。fs/baud须为整数。公共默认48 kHz、4 kHz、50 baud；另测试了7 kHz。

CRC多项式0x07、初值0、不反射、最终异或0，覆盖长度字节和载荷，不覆盖同步字。通信前导为0.3秒线性扫频，范围载波±1 kHz，之后0.1秒静音。M应在联调前把这些本地补充纳入共享接口文档。

## 后续依赖

D2需A的48 kHz真实冲激响应及测量条件，用于房间卷积、BER和均衡；C提供调制解调、同步程序、发送参考及真实录音。课件页码复核、全组联调、最终报告/PPT和配合S录制成功备份视频仍待完成。
''')

add('materials/C/11_research_release/README.md',r'''
# C Research Release — Bilingual, English by Default

**Version 2 / 2026-12-04.** This release reorganizes C's existing verified experiments into a consistent research presentation. It does not change the decoder or reinterpret failed trials as successes.

## Read and reproduce

1. `REPORT.md`: integrated technical narrative and current conclusions.
2. `METHODS.md`: algorithms, numerical definitions, trial statistics and limitations.
3. `CAPTIONS.md`: detailed panel-by-panel figure legends.
4. `DATA_DICTIONARY.md`: machine fields, failure categories and denominator rules.
5. `QA.md`: language coverage, numerical checks and rendering validation.

Every prose file has a `.zh-CN.md` companion. Unmarked Markdown is English. Figure labels, legends and titles are separately rendered in both languages; actual transmitted strings and machine-readable raw values are evidence and are not translated in place.

## Figures

| ID | Scientific question |
|---|---|
| Fig01 | How does a 440 Hz message modulate a 4 kHz carrier and translate its spectrum? |
| Fig02 | How does carrier phase mismatch change recovered waveforms and gain? |
| Fig03 | Do 1/5/20 Hz offsets create the predicted signed beat terms? |
| Fig04 | Does Hann smoothing reduce normalized spectral leakage while preserving the tested noiseless decisions? |
| Fig05 | What are the observed distance/volume success proportions, with small-sample intervals? |
| Fig06 | How do original/additional batches and failure categories change interpretation? |
| Fig07 | What does one explicitly selected successful acoustic capture look like? |
| FigS1 | Does the separate two-tone experiment follow signed cosine gain over a full cycle? |
| FigS2 | Where do selected preamble windows show near-full-scale samples? |

English files are in `figures/en/`; Chinese files are in `figures/zh-CN/`. In each language:

- `paper/`: 182.88 mm width, minimum 9.5 pt text; editable PDF/SVG and 600 dpi PNG/TIFF.
- `presentation/`: 150% physical size, minimum 14.25 pt text; PDF/SVG and 300 dpi PNG.

The journal-sized layout is a publication-style export, not a declaration of compliance with any particular journal. Presentation exports satisfy the team's large-label requirement. Use the PDF for reliable embedded-font display; SVG keeps editable text and needs the corresponding fonts on the editing machine.

## Evidence and boundaries

All original and additional known-condition acoustic trials are included: 24 independent recordings. One early unknown-distance recording remains in the source ledger but is not assigned to a measured distance. The 1 m/50% group is shared across comparisons. Failures and near-full-scale quality findings remain visible.

At approximately 50% volume, success counts are 6/6 at 0.3 m, 4/6 at 1 m and 0/6 at 2 m. At 1 m, approximately 30/50/70% groups are 3/3, 4/6 and 3/3. These small, sequential batches do not establish an optimal volume or a universal range. Payload BER is conditional on acquisition and a complete reference window; it does not replace frame success.

## Regeneration

```powershell
.\.venv\Scripts\python.exe -m C_modem.research_figures --language both --mode both
```

This command uses frozen derived plotting data included in `data/`; it does not need the microphone recordings. `C_modem.research_data` rebuilds that cache from the original numerical archives and local microphone evidence when those sources are available. New renders without the optional alignment auditor are explicitly marked unaudited until checked; included v2 exports have recorded QA.

Technical December 8 work is complete locally. GitHub push, group notification, D1/D2 integration and M's acceptance remain pending. Raw recordings are excluded from the public-style package; use the team's approved channel if original audio is needed for review.
''',r'''
# C科研交付版：中英双语，默认英文

**2026-12-04，v2。**本版把C已验证的实验整理为统一科研呈现，不改变解码算法，也不把失败试次改写为成功。

## 阅读与复跑

1. REPORT.zh-CN.md：整合技术报告与当前结论。
2. METHODS.zh-CN.md：算法、数值定义、实测统计和局限。
3. CAPTIONS.zh-CN.md：逐面板详细图注。
4. DATA_DICTIONARY.zh-CN.md：机器字段、失败分类及分母规则。
5. QA.zh-CN.md：语言覆盖、数值和渲染检查。

每份说明都有.zh-CN.md中文版；不带语言后缀的Markdown为英文。图题、坐标和图例分别中英绘制；实际传输字符串和原始机器值属于证据，不原地翻译。

## 图组

| 编号 | 科学问题 |
|---|---|
| Fig01 | 440 Hz基带如何调制4 kHz载波并搬移频谱？ |
| Fig02 | 载波相位失配如何改变恢复波形和增益？ |
| Fig03 | 1/5/20 Hz频偏是否产生预期的带符号拍频？ |
| Fig04 | Hann平滑能否降低归一化带外泄漏，并保持本次无噪声判决？ |
| Fig05 | 距离和音量实测成功比例是多少，小样本区间多宽？ |
| Fig06 | 原批/追加差异及失败类别如何影响解释？ |
| Fig07 | 一次明确选用的成功录音，其波形和符号积分如何？ |
| FigS1 | 独立双音实验的完整相位周期是否符合余弦增益？ |
| FigS2 | 选取的前导窗口中，哪些存在接近满幅采样？ |

英文图在figures/en，中文图在figures/zh-CN。每种语言均有：

- paper：宽182.88 mm，最小9.5 pt；文字可编辑PDF/SVG及600 dpi PNG/TIFF。
- presentation：物理尺寸为论文版150%，最小14.25 pt；PDF/SVG及300 dpi PNG。

论文尺寸版采用科研出版式排版，不声称满足某个具体期刊的全部规范。演示版满足团队的大字号要求。PDF嵌入字体，便于稳定显示；SVG保留文字，编辑机器需有相应字体。

## 证据与边界

全部原批和追加的24条已知条件独立录音均纳入。首次距离不确定的一条保留在来源账本，不分配到量定距离。1米/50%组被两类比较共用；失败和满幅质量问题均披露。

约50%音量下，0.3/1/2米成功数为6/6、4/6、0/6；1米下约30/50/70%为3/3、4/6、3/3。样本较少、顺序录制，不能确定最优音量或普适距离。载荷BER以可同步且参考窗口完整为条件，不能代替帧成功率。

## 重新生成

```powershell
.\.venv\Scripts\python.exe -m C_modem.research_figures --language both --mode both
```

该命令读取data中的冻结绘图数据，不需原始录音。源资料齐全时，可运行C_modem.research_data从原数值档案和本地真实录音重建缓存。未提供可选对齐检查器的新渲染会标记为未审查；本版随附导出有对应QA记录。

12月8日技术内容本地完成；GitHub推送、群内通知、D1/D2接入和M验收仍待完成。面向交接的包不含原始房间录音；如需审阅原音频，按组内认可方式另行交接。
''')
