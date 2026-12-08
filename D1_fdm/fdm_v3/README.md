# D1 双路频分复用
在仓库根目录执行。复用仓库已有的 common/modem.py 与 common/constants.py。
```powershell
python -m D1_fdm.fdm_v3.demo
python -m D1_fdm.fdm_v3.demo --recording "materials/D1/01_双路频分复用_v3/field/trial2.wav"
python -m D1_fdm.fdm_v3.order_response
```
第一条复现内部回环和串扰扫描，可追加 --a-zip 并指定 A 压缩包路径。第二条验证现场录音，预期两路均通过 CRC。已归档的结果和交接说明在 materials/D1/01_双路频分复用_v3。

演示调用 common.fdm 的 bandpass、fdm_mix 和 crosstalk_db。使用 --recording 时，两路均通过校验返回 0，任一路解码失败返回 1。trial1.wav 预期返回 1，trial2.wav 预期返回 0。
