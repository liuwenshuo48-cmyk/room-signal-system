# Room Signal 5.0.0 — Windows x64

全项目演示与真实浏览器麦克风接收的独立 Windows 安装版，包含 Python 和必要数值／音频依赖，不需要使用者安装 Python、Git、npm 或 pip。

## 附件

- `RoomSignal-5.0.0-windows-x64-Setup.exe`：安装后从开始菜单启动。
- `SHA256SUMS.txt`：安装文件标识。
- `BUILD_MANIFEST.json`：运行时、依赖版本及具体测试范围。

需要 Windows 10／11 x64、支持麦克风的 Edge／Chrome 类浏览器及输入设备；不包含浏览器和声卡驱动。下载后可离线运行。服务仅绑定本机回环地址，点击并授权后才采集麦克风。

功能：保留 v4 九个展示板块；实时单路 4 kHz、双路 4／7 kHz 接收；真实文字与 CRC；成功失败均保存 WAV／JSON；记录浏览器设置与重采样；录音独立于安装目录。

已在本机验证：移除 Python／Conda PATH 的独立运行、已安装程序的 HTTP 与归档音频解码、安装／卸载保留录音、模拟前端采集生命周期。尚未验证独立全新电脑及新的实物空气传输。安装器没有 Authenticode 签名，Git 提交 SSH Verified 不等于 Windows 应用签名。

[English usage](https://github.com/liuwenshuo48-cmyk/room-signal-system/blob/main/demo/Room_Signal_Project_v5/README.md) · [中文使用说明](https://github.com/liuwenshuo48-cmyk/room-signal-system/blob/main/demo/Room_Signal_Project_v5/README.zh-CN.md)
