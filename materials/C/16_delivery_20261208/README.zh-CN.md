# C 交付索引 — 2026 年 12 月 8 日

[English](README.md)

## 从这里开始

在浏览器中打开 [`../15_html_demo/Room_Signal_Demo.html`](../15_html_demo/Room_Signal_Demo.html)。单个文件包含全部 42 组已计算示例，默认英文，右上角可切换中文。它是结果查看器，不是浏览器实时调用 Python；无需服务器或联网。

原生窗口入口为仓库中的 `C_modem/Start_Demo.cmd`。复现与录屏步骤见 [`C_modem/DEMO_GUIDE.zh-CN.md`](../../../C_modem/DEMO_GUIDE.zh-CN.md) 和 [`C_modem/JOINT_INTEGRATION.zh-CN.md`](../../../C_modem/JOINT_INTEGRATION.zh-CN.md)。

## 文件用途

| 位置 | 内容 |
|---|---|
| `C_modem/joint_integration.py` | C 发包、D1 公共混合/滤波及接收器、D2 信道/加噪/均衡的联合入口 |
| `materials/C/12_joint_integration/` | 六条实测 IR 加单位信道，196 条逐路评估，含失败、条件 BER 和配对汇总 |
| `C_modem/joint_demo.py`、`materials/C/13_joint_demo/` | 单个教室案例与终端演示 |
| `C_modem/demo_app.py`、`materials/C/14_demo_app/` | 双语原生窗口、部分场景导出、42 组条件计算核验 |
| `C_modem/build_demo_html.py`、`C_modem/demo_viewer.html`、`materials/C/15_html_demo/` | HTML 构建器、源模板、生成的查看器与来源清单 |
| `materials/C/16_delivery_20261208/` | 本次交付索引及机器可读核验记录 |

`14_demo_app/` 直属文件为最初教室 1/无附加噪声的导出及场景核验；按条件命名的子目录为后续导出，不代表新增独立实测。数据字面值、CSV 字段、JSON 结构保留英文；说明文档与图表提供中英两版。

## 结果及边界

六条实测房间 IR 下，未经均衡的双路同时 CRC 通过数分别为：无附加噪声 1/6、30 dB 下 3/18、15 dB 下 3/18。已知 IR 均衡后分别为 6/6、18/18、18/18，该批共 2,688 个可比较载荷比特均恢复正确。固定消息 OUC/HELLO、IR 及随机种子用于配对比较，不是长序列 BER 或总体可靠性研究。HTML 的 42 组场景将噪声扩展至 −30 dB，保留均衡后仍失败的例子。

全部为离线仿真，均衡器精确已知 IR。SNR 按包含静音和卷积尾部的完整补零接收波形定义。同步失败时 BER 不可用，不能算零误码。IR 包含测量设备响应；NPY 采样率按 48 kHz 假定。程序未新增麦克风录音，也未自动录制备份视频。

## 交接状态

本地计算及软件核验情况见 `verification.json`。这不代表队友已复核、M 已验收、S 已接收、浏览器外观已验证或视频已录制。HTML 自动浏览器预览受本地访问限制；已用模拟 DOM 检查脚本及 42 组条件的中英切换。原生窗口显示和导出已测试。正式交接前请队友核对参数及结论。

A 的六条 IR 压缩包只在本地复用，不重复复制到本次交付。Python 默认示例用 D2 已上传的教室 IR。生成 HTML 已内嵌全部结果，查看不依赖 A 的压缩包或 Python 环境。
