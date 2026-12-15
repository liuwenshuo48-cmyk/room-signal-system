"""Display D1's actual second-recording results for the online handoff."""
from pathlib import Path
import json

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "materials/C/19_online_handoff_20261216"


def main():
    evidence = json.loads((OUT / "review_evidence.json").read_text(encoding="utf-8"))
    pair = evidence["dual_results"]
    if [r["text"] for r in pair] != ["OUC", "HELLO"] or not all(r["ok"] for r in pair):
        raise ValueError("The figure requires the verified dual-link result")
    # Microsoft YaHei is the sans-serif CJK font used in both language exports.
    plt.rcParams.update({"pdf.fonttype": 42, "svg.fonttype": "none",
                         "font.family": "Microsoft YaHei", "font.size": 14})
    audits = []
    for chinese, language in ((False, "en"), (True, "zh-CN")):
        font = FontProperties(fname="C:/Windows/Fonts/msyh.ttc")
        fig, ax = plt.subplots(figsize=(16, 9), dpi=300)
        fig.subplots_adjust(left=0, right=1, bottom=0, top=1)
        ax.set(xlim=(0, 1), ylim=(0, 1)); ax.axis("off")
        def text(x, y, value, size=18, color="#233c46", **kwargs):
            return ax.text(x, y, value, fontsize=size, color=color, fontproperties=font,
                           ha=kwargs.pop("ha", "center"), va="center", transform=ax.transAxes, **kwargs)
        def card(x, y, w, h, color, edge):
            ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.008,rounding_size=0.018",
                                       facecolor=color, edgecolor=edge, linewidth=1.3, transform=ax.transAxes))
        text(.5,.943,"同一段录音，成功还原两条消息" if chinese else "One recording, two messages recovered",29)
        text(.5,.89,"D1 第二次成功录音 · trial2.wav · 48 kHz · 50 baud" if chinese else "D1 successful recording #2 · trial2.wav · 48 kHz · 50 baud",16,"#687f88")

        text(.045,.837,"01  发送与接收流程" if chinese else "01  Transmission and reception",17,ha="left",weight="bold")
        stages = (
            [("文字编码", "OUC / HELLO → 比特"),
             ("BPSK 调制与合成", "4 kHz + 7 kHz"),
             ("扬声器播放", "一次播放，两路并行"),
             ("房间传播与录音", "回声 + 噪声 → WAV"),
             ("分路接收", "滤波 → 同步 → 解调")]
            if chinese else
            [("Text encoding", "OUC / HELLO → bits"),
             ("BPSK + mixing", "4 kHz + 7 kHz"),
             ("Speaker playback", "Two channels at once"),
             ("Room + recording", "Echo + noise → WAV"),
             ("Separate + decode", "Filter → sync → bits")]
        )
        for i, (title, detail) in enumerate(stages):
            x = .045 + i * .187
            card(x,.707,.162,.099,"#f0f4f2","#c9d8d3")
            text(x+.081,.772,title,16)
            text(x+.081,.733,detail,14,"#586f78")
            if i < 4:
                ax.add_patch(FancyArrowPatch((x+.173,.756),(x+.177,.756),arrowstyle="-|>",
                                             mutation_scale=16,linewidth=1.5,color="#849d9d",transform=ax.transAxes))
        text(.5,.666,"流程为原理示意；下方结果来自同一条真实录音的重新解码。" if chinese else "Schematic above; results below are re-decoded from the same real recording.",14,"#687f88")

        text(.045,.615,"02  同一条录音的两路实际结果" if chinese else "02  Actual results from one recording",17,ha="left",weight="bold")
        for x, fc, row, color in ((.045,4,pair[0],"#3674ad"),(.52,7,pair[1],"#227b69")):
            card(x,.397,.435,.185,"#fbfcfc","#d4e0e1")
            text(x+.2175,.539,f"{fc} kHz → {row['text']}",31,color)
            text(x+.2175,.477,"文字正确 · CRC 校验通过" if chinese else "Correct message · CRC passed",19,"#176c50")
            detail = (f"前导检测分数 {row['detection_score']:.3f} · 载荷 {row['payload_bytes']} 字节"
                      if chinese else f"Preamble score {row['detection_score']:.3f} · Payload {row['payload_bytes']} bytes")
            text(x+.2175,.432,detail,14,"#687f88")

        text(.045,.35,"03  结果分析" if chinese else "03  Interpretation",17,ha="left",weight="bold")
        card(.045,.126,.91,.188,"#f0f6f3","#d5e4dc")
        lines = (
            [("频分复用：两条消息占用不同频段，在同一段录音中分别恢复。", "#233c46"),
             ("成功判据：两路文字均与发送内容一致，且各自 CRC 通过；本条录音满足双路成功条件。", "#176c50"),
             ("结论边界：验证本次条件下的可行性；单条成功样本不能代表整体成功率或所有房间表现。", "#687f88")]
            if chinese else
            [("Frequency division: separate frequency bands carry two messages in one recording.", "#233c46"),
             ("Success: both recovered texts match the sent messages, and both CRC checks pass.", "#176c50"),
             ("Scope: feasible for this trial; one success does not establish reliability across rooms or distances.", "#687f88")]
        )
        for y, (line, color) in zip((.274,.224,.174), lines):
            text(.065,y,line,15,color,ha="left")
        text(.045,.069,"来源：D1 / 01_双路频分复用_v3 / field / trial2.wav" if chinese else "Source: D1 / field / trial2.wav (full path in README)",14,"#6c8088",ha="left")
        text(.955,.069,"归档实测录音复核" if chinese else "Archived over-air recording review",14,"#6c8088",ha="right")
        fig.canvas.draw();renderer=fig.canvas.get_renderer()
        boxes=[]
        for item in ax.texts:
            box=item.get_window_extent(renderer)
            if box.x0<0 or box.y0<0 or box.x1>fig.bbox.width or box.y1>fig.bbox.height:
                raise ValueError("Figure text clipped")
            boxes.append(box)
        for i,a in enumerate(boxes):
            for b in boxes[i+1:]:
                if a.overlaps(b):
                    raise ValueError("Figure text collision")
        stem=OUT/f"D1_dual_recording_review.{language}"
        fig.savefig(str(stem)+".png",dpi=300,facecolor="white")
        fig.savefig(str(stem)+".pdf",facecolor="white")
        fig.savefig(str(stem)+".svg",facecolor="white")
        audits.append(dict(language=language,text_bounds="passed",text_collisions="passed",
                           axes_alignment="not applicable: single canvas",minimum_font_pt=14))
        plt.close(fig)
    (OUT/"figure_layout_check.json").write_text(json.dumps(audits,indent=2),encoding="utf-8")
    print("Created EN/ZH PNG/PDF/SVG; actual receiver results; text-bounds/collision checks passed")


if __name__ == "__main__":
    main()
