# 双路离线联合验证

C 发包 → D1 混合 → A 的实测 IR / D2 加噪 → 可选已知 IR 均衡 → D1 分路和接收。

48 kHz；50 波特；4/7 kHz；OUC / HELLO；均衡正则参数 0.01。

这是离线仿真，不是新增空气实测。均衡器使用精确已知 IR；未验证未知信道估计。三次噪声重复使用相同消息和同一 IR，不代表三个独立房间或稳定成功率。主峰位置不作为物理传播时间。SNR 按含静音和卷积尾部的完整波形计算，不等于 D2 单路有效段 SNR。未同步或载荷不完整时 BER 留空，失败不计为零误码。未采用降速与保护间隔，因为现有完整帧接收器不支持该符号格式。

| 冲激响应 | 信噪比 (dB) | 方法 | 两路同时通过 CRC | 单路通过 CRC |
|---|---|---|---|---|
| unit | 无附加噪声 | 不均衡 | 1/1 | 2/2 |
| unit | 无附加噪声 | 已知IR均衡 | 1/1 | 2/2 |
| unit | 30 | 不均衡 | 3/3 | 6/6 |
| unit | 30 | 已知IR均衡 | 3/3 | 6/6 |
| unit | 15 | 不均衡 | 3/3 | 6/6 |
| unit | 15 | 已知IR均衡 | 3/3 | 6/6 |
| classroom_pos1_new_take1_aligned_ir | 无附加噪声 | 不均衡 | 0/1 | 1/2 |
| classroom_pos1_new_take1_aligned_ir | 无附加噪声 | 已知IR均衡 | 1/1 | 2/2 |
| classroom_pos1_new_take1_aligned_ir | 30 | 不均衡 | 0/3 | 3/6 |
| classroom_pos1_new_take1_aligned_ir | 30 | 已知IR均衡 | 3/3 | 6/6 |
| classroom_pos1_new_take1_aligned_ir | 15 | 不均衡 | 0/3 | 3/6 |
| classroom_pos1_new_take1_aligned_ir | 15 | 已知IR均衡 | 3/3 | 6/6 |
| classroom_pos1_new_take2_aligned_ir | 无附加噪声 | 不均衡 | 0/1 | 1/2 |
| classroom_pos1_new_take2_aligned_ir | 无附加噪声 | 已知IR均衡 | 1/1 | 2/2 |
| classroom_pos1_new_take2_aligned_ir | 30 | 不均衡 | 0/3 | 3/6 |
| classroom_pos1_new_take2_aligned_ir | 30 | 已知IR均衡 | 3/3 | 6/6 |
| classroom_pos1_new_take2_aligned_ir | 15 | 不均衡 | 0/3 | 3/6 |
| classroom_pos1_new_take2_aligned_ir | 15 | 已知IR均衡 | 3/3 | 6/6 |
| classroom_pos1_new_take3_aligned_ir | 无附加噪声 | 不均衡 | 1/1 | 2/2 |
| classroom_pos1_new_take3_aligned_ir | 无附加噪声 | 已知IR均衡 | 1/1 | 2/2 |
| classroom_pos1_new_take3_aligned_ir | 30 | 不均衡 | 3/3 | 6/6 |
| classroom_pos1_new_take3_aligned_ir | 30 | 已知IR均衡 | 3/3 | 6/6 |
| classroom_pos1_new_take3_aligned_ir | 15 | 不均衡 | 3/3 | 6/6 |
| classroom_pos1_new_take3_aligned_ir | 15 | 已知IR均衡 | 3/3 | 6/6 |
| corridor_pos1_take1_aligned_ir | 无附加噪声 | 不均衡 | 0/1 | 0/2 |
| corridor_pos1_take1_aligned_ir | 无附加噪声 | 已知IR均衡 | 1/1 | 2/2 |
| corridor_pos1_take1_aligned_ir | 30 | 不均衡 | 0/3 | 0/6 |
| corridor_pos1_take1_aligned_ir | 30 | 已知IR均衡 | 3/3 | 6/6 |
| corridor_pos1_take1_aligned_ir | 15 | 不均衡 | 0/3 | 0/6 |
| corridor_pos1_take1_aligned_ir | 15 | 已知IR均衡 | 3/3 | 6/6 |
| corridor_pos1_take2_aligned_ir | 无附加噪声 | 不均衡 | 0/1 | 0/2 |
| corridor_pos1_take2_aligned_ir | 无附加噪声 | 已知IR均衡 | 1/1 | 2/2 |
| corridor_pos1_take2_aligned_ir | 30 | 不均衡 | 0/3 | 0/6 |
| corridor_pos1_take2_aligned_ir | 30 | 已知IR均衡 | 3/3 | 6/6 |
| corridor_pos1_take2_aligned_ir | 15 | 不均衡 | 0/3 | 0/6 |
| corridor_pos1_take2_aligned_ir | 15 | 已知IR均衡 | 3/3 | 6/6 |
| corridor_pos1_take3_aligned_ir | 无附加噪声 | 不均衡 | 0/1 | 0/2 |
| corridor_pos1_take3_aligned_ir | 无附加噪声 | 已知IR均衡 | 1/1 | 2/2 |
| corridor_pos1_take3_aligned_ir | 30 | 不均衡 | 0/3 | 0/6 |
| corridor_pos1_take3_aligned_ir | 30 | 已知IR均衡 | 3/3 | 6/6 |
| corridor_pos1_take3_aligned_ir | 15 | 不均衡 | 0/3 | 0/6 |
| corridor_pos1_take3_aligned_ir | 15 | 已知IR均衡 | 3/3 | 6/6 |

`trials.csv`：逐路接收结果、检测分数、同步位置与可计算的载荷误码率；`results.json`：参数、IR 哈希及配对汇总。
