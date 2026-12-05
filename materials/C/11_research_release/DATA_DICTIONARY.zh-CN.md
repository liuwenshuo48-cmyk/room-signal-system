[English](DATA_DICTIONARY.md) | 简体中文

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
