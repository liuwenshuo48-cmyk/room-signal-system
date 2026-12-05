"""Reproduce the filter-order comparison without altering recorded results."""
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from scipy.signal import hilbert, sosfiltfilt, sosfreqz

from .demo import band, FC1, FS


def main():
    target = Path(__file__).resolve().parent / "figs"
    target.mkdir(exist_ok=True)
    t = np.arange(FS) / FS - 0.5
    burst = np.cos(2*np.pi*FC1*t) * ((t >= -0.2) & (t < 0))
    fig, (response, tail) = plt.subplots(1, 2, figsize=(11, 4))
    for order in (2, 4, 8):
        sos = band(FC1, 125, order)
        frequencies = np.arange(FC1, FC1+1501, 0.25)
        _, gain = sosfreqz(sos, worN=frequencies, fs=FS)
        db = 40*np.log10(abs(gain))
        response.plot(frequencies-FC1, db, label=f"Order {order}")
        envelope = abs(hilbert(sosfiltfilt(sos, burst)))
        tail.plot(t*1000, envelope, label=f"Order {order}")
        edge = frequencies[np.flatnonzero(db <= -40)[0]]
        print(order, "upper -40 dB offset (Hz)", edge-FC1)
    response.axvspan(0,125,color="green",alpha=.12,label="Design passband")
    response.axhspan(-85,-40,color="gray",alpha=.14,label="Stopband criterion")
    response.set(xlabel="Frequency above 4 kHz (Hz)", ylabel="Two-pass gain (dB)",
                 xlim=(0,1500), ylim=(-85,2),title="Upper transition band")
    tail.axvline(0,color="gray",ls=":")
    tail.set(xlabel="Time from carrier switch-off (ms)", ylabel="Output envelope",
             xlim=(-10,20), ylim=(-.02,1.13),title="Ringing after an abrupt cutoff")
    for ax in (response,tail):
        ax.legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(target/"1205_D1_阶数过渡带与振铃_v2.svg")


if __name__ == "__main__":
    main()

