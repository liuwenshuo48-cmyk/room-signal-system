"""Add real browser capture to the existing v4 without changing its evidence."""
import hashlib
import json
from pathlib import Path
import re
import shutil

from C_modem.joint_integration import ROOT


def main():
    source = ROOT / "demo/Room_Signal_Project_v4"
    out = ROOT / "demo/Room_Signal_Project_v5"
    assets = out / "assets"
    out.mkdir(parents=True, exist_ok=True)
    shutil.copytree(source / "assets", assets, dirs_exist_ok=True)
    html = (source / "index.html").read_text(encoding="utf-8")
    html = html.replace("'Mitigation','Conclusions']", "'Mitigation','Conclusions','Live RX']")
    html = html.replace("'抗回声','项目结论']", "'抗回声','项目结论','实时接收']")
    html = html.replace("mitigationPage,conclusionPage][page]", "mitigationPage,conclusionPage,livePage][page]")
    original = "$('lang').onclick=()=>{language=language==='en'?'zh':'en';render()};render();"
    assert html.count(original) == 1
    html = html.replace(original, "")
    addon = (ROOT / "C_modem/live_panel_v5.html").read_text(encoding="utf-8")
    style = re.search(r"<style>([\s\S]*?)</style>", addon).group(1)
    script = re.search(r"<script>([\s\S]*?)</script>", addon).group(1)
    html = html.replace("</style>", style + "</style>", 1)
    html = html.replace("</script></body>", script + "</script></body>")
    assert "'Live RX'" in html and "livePage][page]" in html
    (out / "index.html").write_bytes(html.encode("utf-8"))
    shutil.copyfile(ROOT / "C_modem/capture_worklet_v5.js", assets / "capture-worklet.js")
    tx = {"single": ROOT / "materials/C/06_tools/tx/1204_C_OUC_v1.wav",
          "dual": ROOT / "materials/D1/01_双路频分复用_v3/results/play.wav"}
    manifest = dict(version="v5",base_v4_sha256=hashlib.sha256((source / "index.html").read_bytes()).hexdigest(),
                    live_capture_tested_on_physical_microphone=False, transmit_files={})
    for mode, path in tx.items():
        target = assets / f"phone_tx_{mode}.wav"
        shutil.copyfile(path, target)
        manifest["transmit_files"][mode] = dict(source=str(path.relative_to(ROOT)).replace("\\", "/"),
                                               sha256=hashlib.sha256(target.read_bytes()).hexdigest())
    manifest["index_sha256"] = hashlib.sha256((out / "index.html").read_bytes()).hexdigest()
    (out / "provenance.json").write_bytes((json.dumps(manifest, indent=2) + "\n").encode("utf-8"))
    print(f"Built {out}; real capture requires python -m C_modem.live_demo_server")


if __name__ == "__main__":
    main()
