# Room Signal HTML 演示

[English](README.md)

用 Chrome 或 Edge 双击打开 `Room_Signal_Demo.html`。所有数据已内嵌，查看时不需要 Python、服务器、联网或安装。默认英文，点击右上角语言按钮切换中文；也可以双击 `C_modem/Start_HTML_Demo.cmd`。

左侧选择信道和 SNR，或按四个推荐例子依次演示。参数分别展示采样率、符号速率、载波、噪声，展开复现信息还可查看完整带宽、前导时长、均衡正则参数、种子和输入文件名。均衡前后对同一条加噪信号进行比较。前导检测分数是归一化相关分数，不是成功概率。三幅图为 8 ms 极值包络，各图纵轴独立、采用任意幅度，不是声压。

HTML 是**已计算结果的查看器**，不是浏览器实时调用 Python。42 组条件由单位信道、六条实测 IR 和六档噪声构成；全部通过 `C_modem.joint_demo.compute_case` 实际生成，没有编造结果。每档使用固定种子及短消息。已知 IR 均衡、设备响应、含静音的 SNR 及样本局限仍适用，详见 `C_modem/DEMO_GUIDE.zh-CN.md`。“导出”通过浏览器下载机制保存当前接收结果 JSON；如提示选择位置，请选 `E:\信号与系统` 下的目录。

要从当前代码及 A 的本地解压数据重新生成，在仓库根目录运行：

```powershell
.\.venv\Scripts\python.exe -X utf8 -m C_modem.build_demo_html
```

其他电脑若没有 A 的解压数据，重新构建时仅包含可用的单位信道和仓库自带教室案例；已生成 HTML 仍可独立携带全部 42 组数据。`build_manifest.json` 记录 HTML 哈希及输入 IR 哈希。本演示不能替代空气实测或稳定可靠性验证，不会自动推送。
