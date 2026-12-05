[English](README.md) | 简体中文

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
