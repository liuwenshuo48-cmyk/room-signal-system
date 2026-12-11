# Windows 安装包构建

[English](README.md)

使用者的安装和麦克风操作见 [v5 说明](../../demo/Room_Signal_Project_v5/README.zh-CN.md)。免环境安装器包含 Python，源码下载不包含运行环境。

## 构建输入

- Windows x64、CPython 3.13；本次使用官方 CPython 3.13.2。
- 按 `requirements-build.txt` 创建的独立环境。
- [PyInstaller](https://pyinstaller.org/en/stable/) 6.22.3 和 [Inno Setup](https://jrsoftware.org/inno-setup/downloads) 6.7.4。
- 仓库中已有的 v4 页面与 v5 源码／资源；构建前先重新生成 v5。

在仓库根目录为新构建环境运行：

```powershell
python -m venv "E:\信号与系统\work\windows_v5_build\build_env"
& "E:\信号与系统\work\windows_v5_build\build_env\Scripts\python.exe" -m pip install --cache-dir "E:\信号与系统\cache\pip" -r C_modem/windows/requirements-build.txt
& "E:\信号与系统\work\windows_v5_build\build_env\Scripts\python.exe" C_modem/windows/build_windows.py --iscc "E:\信号与系统\tools\inno_setup\compiler\ISCC.exe"
```

工作和输出目录限定在仓库上级目录；默认为 `work/windows_v5_build/` 和 `outputs/windows_v5/`。运行环境、安装文件、测试录音不写入 Git 跟踪目录。构建只带 v5 网站、接收器必要依赖、运行时及第三方许可，排除浏览器采集不需要的绘图／本地录音库。

## 检查与发布

独立程序自检解码随包单路／双路发送 WAV，不用麦克风或浏览器。安装后的进程测试仅保留 System32 PATH，移除 Python／Conda 变量，并在仓库之外运行。这不等于另一台全新电脑或实体麦克风验证。安装器没有 Windows Authenticode 应用签名。

Setup EXE 超过仓库 10 MB 限制，应作为 GitHub Release 附件，不进入源码树。`SHA256SUMS.txt` 标识安装器，`BUILD_MANIFEST.json` 记录版本与测试范围。源码提交保留用户 SSH 签名。最终发布仍需用户确认；构建器不提交、不推送、不创建或上传 Release。

安装器为当前用户安装，可选中英文，提供开始菜单／可选桌面快捷方式及卸载。录音保存在应用目录外，卸载不主动删除。不会安装开机启动项、系统服务、防火墙例外或浏览器。

Rough.js 许可与资源一起保留；构建时收集 Python 及依赖许可到 `third_party_licenses`。`ChineseSimplified.isl` 来自 [Inno Setup 官方翻译](https://jrsoftware.org/inno-setup/translations)，保留原作者注释。
