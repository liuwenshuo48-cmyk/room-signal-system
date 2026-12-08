"""Small bilingual Tk dashboard for the measured-IR equalization demo."""

import argparse
import ctypes
import json
import queue
import threading
import tkinter as tk
from tkinter import messagebox, ttk

import numpy as np
from matplotlib import rc_context
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from matplotlib.font_manager import FontProperties
from matplotlib.text import Text
from pathlib import Path

from C_modem.joint_demo import compute_case, status
from C_modem.joint_integration import ROOT
from common.constants import FS


OUTPUT = ROOT / "materials/C/14_demo_app"


def draw_signals(figure, signals, chinese, case=""):
    """Show a min/max envelope; do not alias away the 4/7 kHz carriers."""
    figure.clear()
    titles = (["发送的双路信号", "经过信道及噪声后的信号", "已知 IR 均衡后的信号"] if chinese else
              ["Transmitted dual-channel signal", "After channel and noise", "After known-IR equalization"])
    # 2 ms bins preserve extrema; each panel has its own amplitude scale.
    colors = ("#2267A5", "#B65532", "#00836C")
    with rc_context({"font.family": "sans-serif", "font.sans-serif": ["Microsoft YaHei", "DejaVu Sans"],
                     "axes.unicode_minus": False, "font.size": 10}):
        axes = figure.subplots(3, 1, sharex=True)
        for ax, wave, title, color in zip(axes, signals, titles, colors):
            size = 96
            length = (len(wave) + size - 1) // size
            blocks = np.pad(wave, (0, length * size - len(wave))).reshape(length, size)
            times = (np.arange(length) + 0.5) * size / FS
            ax.fill_between(times, blocks.min(axis=1), blocks.max(axis=1), color=color, alpha=0.8, linewidth=0)
            ax.set_title(title, loc="left", fontsize=11, fontweight="bold")
            ax.set_ylabel("幅度 (a.u.)" if chinese else "Amplitude (a.u.)")
            ax.grid(axis="x", alpha=0.16)
            ax.spines[["top", "right"]].set_visible(False)
        axes[-1].set_xlabel("时间 (s)" if chinese else "Time (s)")
        axes[-1].set_xlim(0, max(map(len, signals)) / FS)
        note = "2 ms 极值包络；纵轴独立；不是声压。" if chinese else "2 ms envelope; independent y-scales; not sound pressure."
        figure.suptitle(case + "\n" + note, fontsize=9)
        figure.subplots_adjust(left=0.12, right=0.98, bottom=0.21, top=0.84, hspace=0.8)
        font_path = Path("C:/Windows/Fonts/msyh.ttc")
        if font_path.exists():
            for text in figure.findobj(Text):
                text.set_fontproperties(FontProperties(fname=str(font_path), size=text.get_fontsize()))


class DemoApp:
    def __init__(self, root, language="English", ir_dir=None):
        self.root, self.data, self.signals = root, None, None
        self.events = queue.Queue()
        self.busy = False
        self.language = tk.StringVar(value=language)
        packaged = ROOT / "materials/D2/inputs/classroom_pos1_new_take1_aligned_ir.npy"
        self.models = [("Unit channel", "单位信道", None), ("Classroom 1", "教室 1", packaged)]
        external = ir_dir or ROOT.parent / "work/A_role_review_20261204_v3/A_Role_Final_Submission"
        for path in sorted(Path(external).rglob("*_ir.npy")):
            if path.name == packaged.name:
                continue
            room = "Classroom" if "classroom" in path.name else "Corridor"
            number = path.stem.split("take")[-1].split("_")[0]
            self.models.append((f"{room} {number}", f"{'教室' if room == 'Classroom' else '走廊'} {number}", path))
        self.snr_values = (None, 30, 15, 0, -15, -30)
        root.title("Room Signal | C / D1 / D2")
        root.geometry("1180x880")
        root.minsize(1000, 820)
        style = ttk.Style(root)
        style.theme_use("clam")
        style.configure("TFrame", background="#F5F7FA")
        style.configure("TLabel", background="#F5F7FA", font=("Microsoft YaHei", 10))
        style.configure("Title.TLabel", font=("Microsoft YaHei", 21, "bold"), foreground="#17324D")
        style.configure("TButton", font=("Microsoft YaHei", 11), padding=8)
        style.configure("Treeview", font=("Microsoft YaHei", 10), rowheight=38)
        style.configure("Treeview.Heading", font=("Microsoft YaHei", 10, "bold"))
        outer = ttk.Frame(root, padding=20)
        outer.pack(fill="both", expand=True)
        header = ttk.Frame(outer)
        header.pack(fill="x")
        self.title = ttk.Label(header, style="Title.TLabel")
        self.title.pack(side="left")
        language = ttk.Combobox(header, textvariable=self.language, values=("English", "中文"), state="readonly", width=10)
        language.pack(side="right")
        language.bind("<<ComboboxSelected>>", lambda _: self.refresh())
        self.notice = ttk.Label(outer, wraplength=1100, foreground="#526579")
        self.notice.pack(fill="x", pady=(8, 10))
        self.parameters = ttk.Label(outer, padding=10, relief="solid")
        self.parameters.pack(fill="x")
        selection = ttk.Frame(outer)
        selection.pack(fill="x", pady=(8, 0))
        self.model_label = ttk.Label(selection)
        self.model_label.pack(side="left")
        self.model_box = ttk.Combobox(selection, state="readonly", width=23)
        self.model_box.pack(side="left", padx=(8, 20))
        self.model_box.configure(values=[m[0] for m in self.models])
        self.model_box.current(1)
        self.noise_label = ttk.Label(selection)
        self.noise_label.pack(side="left")
        self.noise_box = ttk.Combobox(selection, state="readonly", width=23,
                                      values=["No added noise", "30 dB", "15 dB", "0 dB", "-15 dB", "-30 dB"])
        self.noise_box.pack(side="left", padx=8)
        self.noise_box.current(0)
        for box in (self.model_box, self.noise_box):
            box.bind("<<ComboboxSelected>>", lambda _: self.selection_changed())
        buttons = ttk.Frame(outer)
        buttons.pack(fill="x", pady=10)
        self.run_button = ttk.Button(buttons, command=self.run)
        self.run_button.pack(side="left")
        self.save_button = ttk.Button(buttons, command=self.save, state="disabled")
        self.save_button.pack(side="left", padx=10)
        self.state_label = ttk.Label(buttons)
        self.state_label.pack(side="left", padx=10)
        self.table = ttk.Treeview(outer, columns=("fc", "sent", "before", "after"), show="headings", height=2)
        for col, width in zip(("fc", "sent", "before", "after"), (100, 100, 400, 400)):
            self.table.column(col, width=width, minwidth=80, anchor="w")
        self.table.pack(fill="x", pady=(0, 8))
        self.figure = Figure(figsize=(10.5, 4.7), dpi=100, facecolor="#FFFFFF")
        self.canvas = FigureCanvasTkAgg(self.figure, master=outer)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        self.refresh()
        root.after(100, self.poll)

    @property
    def zh(self):
        return self.language.get() == "中文"

    def refresh(self):
        z = self.zh
        model_index, noise_index = self.model_box.current(), self.noise_box.current()
        self.model_box.configure(values=[m[1 if z else 0] for m in self.models])
        self.model_box.current(model_index)
        self.noise_box.configure(values=["无附加噪声" if z else "No added noise", "30 dB", "15 dB", "0 dB", "-15 dB", "-30 dB"])
        self.noise_box.current(noise_index)
        self.model_label.configure(text="信道模型" if z else "Channel")
        self.noise_label.configure(text="波形信噪比" if z else "Waveform SNR")
        self.title.configure(text="双路声学通信 · 均衡演示" if z else "Dual-channel equalization")
        self.notice.configure(text=("实测教室 IR 的离线仿真；精确已知信道。不是现场空气实测，单例不代表普遍可靠性。" if z else
                                    "Offline measured classroom-IR simulation with exact known channel. Not live acoustic transmission or a reliability estimate."))
        self.parameters.configure(text=("采样率 48 kHz   |   速率 50 波特   |   载波 4 / 7 kHz   |   均衡 ε = 0.01   |   固定随机种子 20261208" if z else
                                        "48 kHz   |   50 baud   |   4 / 7 kHz carriers   |   Equalizer ε = 0.01   |   Fixed seed 20261208"))
        self.run_button.configure(text="运行演示" if z else "Run demo")
        self.save_button.configure(text="导出结果与双语图表" if z else "Export results & bilingual charts")
        self.save_button.configure(state="normal" if self.data and not self.busy else "disabled")
        self.state_label.configure(text=("计算中…" if z else "Computing…") if self.busy else
                                   (("已完成" if z else "Completed") if self.data else ("点击运行开始" if z else "Click Run demo to begin")))
        for col, title in zip(self.table["columns"], (["载波", "发送文字", "均衡前：解码 / 状态", "均衡后：解码 / 状态"] if z else
                                                      ["Carrier", "Sent text", "Before: decoded / status", "After: decoded / status"])):
            self.table.heading(col, text=title)
        self.table.delete(*self.table.get_children())
        if self.data:
            for channel in self.data["channels"]:
                self.table.insert("", "end", values=(f"{channel['fc_hz']} Hz", channel["expected_text"],
                                                      status(channel["before"], z), status(channel["after"], z)))
            draw_signals(self.figure, self.signals, z, self.case_label(z))
        else:
            self.figure.clear()
            placeholder = self.figure.text(0.5, 0.5, "点击运行，显示结果与信号包络" if z else "Run demo → results and signal envelopes", ha="center", color="#526579", fontsize=15)
            if Path("C:/Windows/Fonts/msyh.ttc").exists():
                placeholder.set_fontproperties(FontProperties(fname="C:/Windows/Fonts/msyh.ttc", size=15))
        self.canvas.draw_idle()

    def case_label(self, chinese):
        label = self.models[self.model_box.current()][1 if chinese else 0]
        snr = self.snr_values[self.noise_box.current()]
        noise = ("无附加噪声" if chinese else "No added noise") if snr is None else f"SNR {snr} dB"
        return f"{label} | {noise}"

    def selection_changed(self):
        self.data, self.signals = None, None
        self.refresh()

    def run(self):
        if self.busy:
            return
        self.busy = True
        self.run_button.configure(state="disabled")
        self.save_button.configure(state="disabled")
        path = self.models[self.model_box.current()][2]
        snr = self.snr_values[self.noise_box.current()]
        for box in (self.model_box, self.noise_box):
            box.configure(state="disabled")
        self.refresh()
        def worker():
            try:
                self.events.put((True, compute_case(path, snr)))
            except Exception as error:
                self.events.put((False, str(error)))
        threading.Thread(target=worker, daemon=True).start()

    def poll(self):
        try:
            ok, payload = self.events.get_nowait()
        except queue.Empty:
            pass
        else:
            self.busy = False
            self.run_button.configure(state="normal")
            for box in (self.model_box, self.noise_box):
                box.configure(state="readonly")
            if ok:
                self.data, self.signals = payload
                self.save_button.configure(state="normal")
            else:
                messagebox.showerror("Error / 错误", payload)
            self.refresh()
        self.root.after(100, self.poll)

    def save(self):
        if self.data is None:
            return
        try:
            noise = "clean" if self.data['snr_db'] is None else f"snr_{self.data['snr_db']}"
            destination = OUTPUT / f"{Path(self.data['ir']).stem}_{noise}"
            destination.mkdir(parents=True, exist_ok=True)
            (destination / "demo_result.json").write_text(json.dumps(self.data, indent=2, ensure_ascii=False), encoding="utf-8")
            for chinese, suffix in ((False, "en"), (True, "zh-CN")):
                fig = Figure(figsize=(11, 7), dpi=150)
                draw_signals(fig, self.signals, chinese, self.case_label(chinese))
                fig.savefig(destination / f"signals.{suffix}.png", dpi=200)
            messagebox.showinfo("Saved / 已保存", str(destination))
        except Exception as error:
            messagebox.showerror("Error / 错误", str(error))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lang", choices=("en", "zh-CN"), default="en")
    parser.add_argument("--ir-dir", type=Path, help="Optional directory of A's verified 48 kHz *_ir.npy files")
    args = parser.parse_args()
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except (AttributeError, OSError):
        pass
    root = tk.Tk()
    DemoApp(root, "中文" if args.lang == "zh-CN" else "English", args.ir_dir)
    root.mainloop()


if __name__ == "__main__":
    main()
