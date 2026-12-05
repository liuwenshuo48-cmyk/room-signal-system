"""Bilingual research figures from frozen derived data; EN is the default language.

Example: python -m C_modem.research_figures --language both --mode both
Optional --qa-helper-dir enables the host's render-time alignment gate.
"""
import argparse
import json
import os
from pathlib import Path
import sys

from C_modem.research_data import ROOT, RELEASE
os.environ.setdefault('MPLCONFIGDIR',str(ROOT.parent/'cache/matplotlib'))

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter
import numpy as np

BLUE='#2468A2'; ORANGE='#C17A24'; GRAY='#7F8A96'; RED='#B34D52'; INK='#21364A'
LANG='en'; SCALE=1.; QA=None
FIGURES={}


def tr(en,zh): return en if LANG=='en' else zh
def arrays(name):
    with np.load(RELEASE/'data'/f'{name}.npz') as z:return {k:z[k].copy() for k in z.files}


def setup(rows,cols,height,title,subtitle,sharey=False):
    font='Arial' if LANG=='en' else 'Microsoft YaHei'
    plt.rcParams.update({'font.family':'sans-serif','font.sans-serif':[font,'DejaVu Sans'],
                         'font.size':9.5*SCALE,'axes.labelsize':9.5*SCALE,
                         'xtick.labelsize':9.5*SCALE,'ytick.labelsize':9.5*SCALE,
                         'legend.fontsize':9.5*SCALE,'pdf.fonttype':42,'svg.fonttype':'none',
                         'axes.linewidth':.65*SCALE,'axes.spines.top':False,'axes.spines.right':False,
                         'lines.linewidth':1.2*SCALE,'xtick.major.width':.6*SCALE,'ytick.major.width':.6*SCALE,
                         'savefig.facecolor':'white','figure.facecolor':'white'})
    fig,axes=plt.subplots(rows,cols,figsize=(7.2*SCALE,height*SCALE),squeeze=False,sharey=sharey)
    fig.subplots_adjust(left=.14,right=.965,bottom=.115,top=.66 if rows==1 else (.80 if rows==2 else .84),
                        wspace=.48,hspace=.97)
    fig.text(.07,.985,title,fontsize=11.5*SCALE,fontweight='bold',va='top',color=INK)
    fig.text(.07,.944,subtitle,fontsize=9.5*SCALE,va='top',color='#586574')
    for ax in axes.flat:
        ax.grid(axis='y',linewidth=.4*SCALE,color='#DDE3E9');ax.set_axisbelow(True)
        ax.tick_params(pad=3*SCALE,length=3*SCALE)
    return fig,list(axes.flat)


def panel(ax,letter,title):
    ax.text(0,1.28,title,transform=ax.transAxes,fontsize=10*SCALE,fontweight='bold',color=INK,va='baseline')
    ax.annotate(letter,xy=(0,1.28),xycoords='axes fraction',xytext=(-23*SCALE,0),
                textcoords='offset points',fontsize=12*SCALE,fontweight='bold',va='baseline',color=INK)


def legend(ax,ncol=2):
    ax.legend(loc='lower left',bbox_to_anchor=(0,1.015),ncol=ncol,frameon=False,
              borderaxespad=0,handlelength=1.5,handletextpad=.5,columnspacing=1.1,
              labelspacing=.25)


def save(fig,key,mode,description):
    dest=RELEASE/'figures'/LANG/mode;dest.mkdir(parents=True,exist_ok=True)
    qa=RELEASE/'qa'/LANG/mode;qa.mkdir(parents=True,exist_ok=True)
    fig.canvas.draw()
    if QA:
        from audit_panel_alignment import require_matplotlib_panel_alignment
        require_matplotlib_panel_alignment(fig,json_out=qa/f'{key}.alignment.json',
                                            tolerance_pt=1.5,gutter_tolerance_pt=1.5,
                                            require_panel_labels=True,strict=True)
    else:
        (qa/f'{key}.alignment.json').write_text(json.dumps({'verdict':'NOT AUDITABLE',
             'reason':'No QA helper provided','axes_bounds':[list(a.get_position().bounds) for a in fig.axes]},indent=2)+'\n')
    fig.savefig(dest/f'{key}.pdf')
    fig.savefig(dest/f'{key}.svg')
    fig.savefig(dest/f'{key}.png',dpi=600 if mode=='paper' else 300)
    if mode=='paper':fig.savefig(dest/f'{key}.tiff',dpi=600,pil_kwargs={'compression':'tiff_lzw'})
    FIGURES[f'{LANG}/{mode}/{key}']={'description':description,'panels':len(fig.axes),'paper_width_mm':182.88,
                  'language':LANG,'mode':mode,'alignment_gate_enabled':bool(QA)}
    plt.close(fig)


def modulation(m,mode):
    z=arrays('analog')
    fig,ax=setup(2,1,5.8,tr('Fig. 1  DSB-SC modulation and spectral translation','图1  抑制载波调幅与频谱搬移'),
                 tr('Deterministic simulation | 440 Hz message | 4 kHz carrier | 48 kHz sampling',
                    '确定性仿真｜440 Hz基带｜4 kHz载波｜48 kHz采样'))
    panel(ax[0],'a',tr('Carrier amplitude follows the baseband','载波振幅随基带变化'))
    ax[0].plot(z['time_s']*1000,z['transmitted'],color=GRAY,lw=.8*SCALE,label='s(t)')
    ax[0].plot(z['time_s']*1000,z['message'],color=BLUE,lw=1.5*SCALE,label='m(t)')
    ax[0].set(xlabel=tr('Time (ms)','时间 (ms)'),ylabel=tr('Amplitude (a.u.)','幅度（任意单位）'),xlim=(0,10),ylim=(-.92,.92));legend(ax[0])
    panel(ax[1],'b',tr('Sidebands appear at ±3560 and ±4440 Hz','边带位于 ±3560 与 ±4440 Hz'))
    f=z['frequency_hz']/1000
    ax[1].plot(f,z['message_spectrum'],color=BLUE,label=tr('Baseband','基带'))
    ax[1].plot(f,z['modulated_spectrum'],color=ORANGE,label='DSB-SC')
    ax[1].set(xlabel=tr('Frequency (kHz)','频率 (kHz)'),ylabel=tr('Two-sided amplitude','双边幅度'),xlim=(-6,6),ylim=(-.015,.45),xticks=np.arange(-6,7,2))
    legend(ax[1]);save(fig,'Fig01_modulation',mode,'Time-domain modulation and two-sided abs(FFT)/N spectrum; integer-period input.')


def phase(m,mode):
    z=arrays('phase_440_waveforms')
    fig,ax=setup(2,1,5.8,tr('Fig. 2  Phase mismatch attenuates coherent recovery','图2  相位失配削弱相干恢复'),
                 tr('440 Hz message | The coherent mixer includes a gain factor of 2','440 Hz基带｜相干混频含2倍幅度补偿'))
    panel(ax[0],'a',tr('Recovered waveforms at four phase settings','四种相位设置下的恢复波形'))
    for d,c,ls in ((0,BLUE,'-'),(30,ORANGE,'--'),(60,RED,'-.'),(90,GRAY,':')):
        ax[0].plot(z['time_ms'],z[f'recovered_{d}'],color=c,ls=ls,label=f'{d}°')
    ax[0].set(xlabel=tr('Time within a steady-state window (ms)','稳态窗口内时间 (ms)'),ylabel=tr('Recovered amplitude','恢复幅度'),xlim=(0,10),ylim=(-.92,.92));legend(ax[0],4)
    panel(ax[1],'b',tr('Numerical gain agrees with cos(φ)','数值恢复增益与 cos(φ) 一致'))
    degrees=np.linspace(0,90,361)
    ax[1].plot(degrees,np.cos(np.deg2rad(degrees)),color=GRAY,label=tr('Theory','理论'))
    rows=m['analog']['phase_results']
    ax[1].plot([r['phase_deg'] for r in rows],[r['simulated_gain'] for r in rows],ls='none',marker='o',mfc='white',mec=BLUE,ms=5*SCALE,label=tr('Simulation','仿真'))
    ax[1].set(xlabel=tr('Receiver phase offset (degrees)','接收本振相位差（度）'),ylabel=tr('Signed recovery gain','带符号恢复增益'),xlim=(-3,93),ylim=(-.04,1.08),xticks=[0,30,60,90]);legend(ax[1])
    save(fig,'Fig02_phase',mode,'Actual offline-filtered steady-state waveforms and four measured gains, compared with the cosine model.')


def frequency_offset(m,mode):
    fig,ax=setup(3,1,7.5,tr('Fig. 3  Carrier frequency offsets create signed beats','图3  载波频偏产生带符号拍频'),
                 tr('Simulation | Gray: recovered signal | Blue: extracted gain | Dashed: theory',
                    '仿真｜灰线：恢复信号｜蓝线：提取增益｜虚线：理论'))
    for a,off,letter in zip(ax,(1,5,20),'abc'):
        z=arrays(f'beat_{off}');t=z['time_s']
        panel(a,letter,tr(f'Δf = {off} Hz; measured signed beat = {off} Hz',f'Δf = {off} Hz；测得带符号拍频为 {off} Hz'))
        a.plot(t,z['recovered']/.8,color='#B4BDC6',lw=.45*SCALE)
        a.plot(t,z['signed_envelope'],color=BLUE,lw=1.5*SCALE)
        a.plot(t,z['expected_gain'],color=ORANGE,ls='--',lw=1*SCALE)
        a.set(xlabel=tr('Time (s)','时间 (s)'),ylabel=tr('Normalized amplitude','归一化幅度'),xlim=(t[0],t[-1]),ylim=(-1.17,1.17),yticks=[-1,0,1])
    save(fig,'Fig03_frequency_offset',mode,'Three predeclared offsets. Signed gain, not the nonnegative envelope repetition rate; all metrics use the same 1–3 s interval.')


def pulse(m,mode):
    w=arrays('pulse_waveform');p=arrays('pulse_spectrum')
    fig,ax=setup(3,1,7.8,tr('Fig. 4  Smoothing reduces relative spectral leakage','图4  平滑处理降低相对带外泄漏'),
                 tr('Same 512 bits | 50 baud | Each spectrum integrates to unit total power',
                    '相同512比特｜50 baud｜每条频谱按单位总功率归一化'))
    panel(ax[0],'a',tr('Symbol transitions: rectangular versus Hann-smoothed','符号过渡：矩形与Hann平滑'))
    ax[0].step(w['time_s']*1000,w['rectangular'],where='post',color=GRAY,label=tr('Rectangular','矩形'))
    ax[0].plot(w['time_s']*1000,w['smoothed'],color=BLUE,label=tr('Hann-smoothed','Hann平滑'))
    ax[0].set(xlabel=tr('Time (ms)','时间 (ms)'),ylabel=tr('Baseband amplitude','基带幅度'),xlim=(0,240),ylim=(-1.15,1.15),yticks=[-1,0,1]);legend(ax[0])
    panel(ax[1],'b',tr('Equal-power-normalized power spectra','单位总功率归一化频谱'))
    delta=p['frequency_hz']-4000
    for key,c in (('rectangular',GRAY),('smoothed',BLUE)):
        ax[1].plot(delta,10*np.log10(np.maximum(p[key],1e-12)),color=c)
    for x in (-150,150):ax[1].axvline(x,color=ORANGE,ls=':',lw=.9*SCALE)
    ax[1].set(xlabel=tr('Offset from carrier (Hz)','相对载波频偏 (Hz)'),ylabel=tr('PSD (dB/Hz)','功率谱密度 (dB/Hz)'),xlim=(-500,500),ylim=(-125,-5),xticks=[-400,-200,0,200,400])
    panel(ax[2],'c',tr('Cumulative power within a symmetric carrier band','以载波为中心的对称频带累计功率'))
    valid=p['radius_hz']>0
    for key,c,label in (('rectangular',GRAY,tr('Rectangular: r99 = 516 Hz','矩形：r99 = 516 Hz')),('smoothed',BLUE,tr('Smoothed: r99 = 38 Hz','平滑：r99 = 38 Hz'))):
        ax[2].plot(p['radius_hz'][valid],p[f'{key}_cumulative'][valid],color=c,label=label)
    ax[2].axhline(.99,color=ORANGE,ls=':',lw=.9*SCALE)
    ax[2].set_xscale('log');ax[2].set(xlabel=tr('Symmetric half-bandwidth (Hz)','对称半带宽 (Hz)'),ylabel=tr('Cumulative power fraction','累计功率占比'),xlim=(1,2000),ylim=(-.02,1.07))
    ax[2].set_xticks([1,10,100,1000],labels=['1','10','100','1000']);legend(ax[2])
    save(fig,'Fig04_pulse_shaping',mode,'One-symbol Hann convolution; all PSD frequencies used for metrics. r99 is half of the reported symmetric 99% bandwidth.')


def point_interval(ax,rows,labels):
    x=np.arange(len(rows));p=np.array([r['p'] for r in rows]);lo=np.array([r['ci_low'] for r in rows]);hi=np.array([r['ci_high'] for r in rows])
    ax.errorbar(x,p,yerr=np.vstack((p-lo,hi-p)),fmt='o',color=BLUE,ms=6*SCALE,capsize=4*SCALE,lw=1.3*SCALE)
    for i,r in enumerate(rows):ax.text(i,r['ci_high']+.045,f"{r['k']}/{r['n']}",ha='center',va='bottom',fontsize=9.5*SCALE,color=INK)
    ax.set(xticks=x,xticklabels=labels,ylim=(-.04,1.20),yticks=[0,.5,1],xlim=(-.45,len(rows)-.55))
    ax.yaxis.set_major_formatter(PercentFormatter(1,decimals=0))


def performance(m,mode):
    fig,ax=setup(1,2,4.4,tr('Fig. 5  Acoustic reception across distance and volume','图5  不同距离与音量下的真实接收'),
                 tr('All original + additional trials | Whiskers: nominal 95% exact binomial intervals',
                    '包含原批与追加录音｜误差线：名义95%精确二项区间'),sharey=True)
    panel(ax[0],'a',tr('Distance at ≈50% volume','约50%音量：距离对比'));point_interval(ax[0],m['distance_groups'],['0.3','1','2'])
    ax[0].set(xlabel=tr('Distance (m)','距离 (m)'),ylabel=tr('Observed success proportion','观察成功比例'))
    panel(ax[1],'b',tr('Volume at 1 m','1米：音量对比'));point_interval(ax[1],m['volume_groups'],['30','50','70'])
    ax[1].set_xlabel(tr('Phone volume (%)','手机音量（%）'))
    save(fig,'Fig05_acoustic_performance',mode,'All known-condition repeats; 1 m/50% six recordings are shared by panels, not independent extra data.')


def batches(m,mode):
    fig,ax=setup(2,1,6.5,tr('Fig. 6  Batch variation and failure-mode accounting','图6  批次波动与失败类型统计'),
                 tr('Original failures are retained | Unsynchronized recordings are not zero-BER trials',
                    '保留原始失败｜未同步录音不能计为零误码'))
    panel(ax[0],'a',tr('Original and additional batches (n = 3 each)','原批与追加批次（每批 n = 3）'))
    for batch,shift,c,marker,label in (('original',-.10,GRAY,'s',tr('Original','原批')),('additional',.10,BLUE,'o',tr('Additional','追加'))):
        rows=[r for r in m['batches'] if r['batch']==batch];x=np.arange(3)+shift;p=np.array([r['p'] for r in rows]);lo=np.array([r['ci_low'] for r in rows]);hi=np.array([r['ci_high'] for r in rows])
        ax[0].errorbar(x,p,yerr=np.vstack((p-lo,hi-p)),fmt=marker,c=c,ms=4.5*SCALE,capsize=3*SCALE,lw=1*SCALE,label=label)
    ax[0].set(xticks=np.arange(3),xticklabels=['0.3','1','2'],xlabel=tr('Distance (m), phone volume ≈50%','距离 (m)，手机音量约50%'),ylabel=tr('Success proportion','成功比例'),ylim=(-.06,1.15),yticks=[0,.5,1]);ax[0].yaxis.set_major_formatter(PercentFormatter(1,decimals=0));legend(ax[0])
    panel(ax[1],'b',tr('All known-condition recordings by outcome','全部已知条件录音的结果分类'))
    gs=m['failure_groups'];y=np.arange(len(gs));left=np.zeros(len(gs))
    for key,c,label in (('success',BLUE,tr('Success','成功')),('synchronization_failure',GRAY,tr('Sync failure','同步失败')),('invalid_frame',ORANGE,tr('Invalid frame','无效帧'))):
        value=np.array([g[key] for g in gs]);ax[1].barh(y,value,left=left,color=c,height=.62,label=label);left+=value
    for i,g in enumerate(gs):ax[1].text(g['n']+.12,i,f"n={g['n']}",va='center',fontsize=9.5*SCALE)
    labels=[f"{g['distance_m']:g} m / {g['volume_percent']}%" for g in gs]
    ax[1].set(yticks=y,yticklabels=labels,xlabel=tr('Independent recordings','独立录音数'),xlim=(0,6.9),xticks=[0,2,4,6]);ax[1].invert_yaxis();ax[1].grid(False);legend(ax[1],3)
    save(fig,'Fig06_batches_and_failures',mode,'Five conditions partition all 24 known-condition recordings. Invalid frame includes CRC or length failure after acquisition.')


def example(m,mode):
    z=arrays('successful_capture');q=m['example']
    fig,ax=setup(2,1,6.0,tr('Fig. 7  A complete successful acoustic reception','图7  一次完整的真实声学接收'),
                 tr('Declared example: 0.3 m, ≈50% | OUC | All 56 frame bits agree with reference',
                    '明确选用示例：0.3米、约50%｜OUC｜56个帧比特与参考一致'))
    panel(ax[0],'a',tr('Entire 15 s recording; packet interval highlighted','完整15秒录音；阴影标出通信包'))
    ax[0].fill_between(z['time_s'],z['minimum'],z['maximum'],color=BLUE,alpha=.65)
    ax[0].axvspan(q['packet_start_s'],q['packet_end_s'],color=ORANGE,alpha=.13)
    ax[0].set(xlabel=tr('Recording time (s)','录音时间 (s)'),ylabel=tr('1 ms min–max amplitude','1 ms最小—最大幅度'),xlim=(0,15),ylim=(-.95,.95),xticks=[0,5,10,15])
    panel(ax[1],'b',tr('Phase-corrected symbol scores and reference','相位校正后的符号积分与参考'))
    x=np.arange(len(z['symbol_scores']))
    ax[1].step(x,z['expected_symbols'],where='mid',color=GRAY,alpha=.7,label=tr('Reference ±1','参考 ±1'))
    ax[1].plot(x,z['symbol_scores'],'o-',color=BLUE,ms=3*SCALE,lw=.8*SCALE,label=tr('Measured score','测得积分'))
    ax[1].axhline(0,color=ORANGE,ls=':',lw=.8*SCALE)
    for boundary in (15.5,23.5,47.5):ax[1].axvline(boundary,color='#CBD2DA',ls=':',lw=.65*SCALE)
    extent=max(1.2,float(np.max(np.abs(z['symbol_scores'])))*1.12)
    ax[1].set(xlabel=tr('Frame bit index (zero-based)','帧比特序号（从0开始）'),ylabel=tr('Normalized symbol score','归一化符号积分'),xlim=(-1,56),ylim=(-extent,extent),xticks=[0,16,24,48,55]);legend(ax[1])
    save(fig,'Fig07_successful_capture',mode,'Representative successful recording is explicitly selected. Scores use sync-based phase and normalization; reference is for post-decoding visualization only.')


def supplementary_phase(m,mode):
    z=arrays('two_tone');p=arrays('phase')
    fig,ax=setup(2,1,5.8,tr('Fig. S1  Two-tone phase experiment over a full cycle','图S1  双音基带的完整相位周期实验'),
                 tr('Separate 100/200 Hz baseband | 73 phase settings | No acoustic channel',
                    '独立的100/200 Hz基带实验｜73个相位设置｜无声学信道'))
    panel(ax[0],'a',tr('Recovery, suppression and polarity reversal','恢复、抑制与极性反转'))
    time=(z['time_s']-.2)*1000
    ax[0].plot(time,z['message'],color=GRAY,lw=1.8*SCALE,label=tr('Message','原信号'))
    for d,c,ls in ((0,BLUE,'--'),(90,ORANGE,':'),(180,RED,'-')):ax[0].plot(time,z[f'recovered_{d}_deg'],color=c,ls=ls,label=f'{d}°')
    ax[0].set(xlabel=tr('Time within displayed window (ms)','显示窗口内时间 (ms)'),ylabel=tr('Amplitude (a.u.)','幅度（任意单位）'),xlim=(0,30),ylim=(-1.15,1.15));legend(ax[0],4)
    panel(ax[1],'b',tr('Signed gain and nonnegative RMS ratio','带符号增益与非负均方根幅值比'))
    deg=np.linspace(0,360,721);co=np.cos(np.deg2rad(deg))
    ax[1].plot(deg,co,color=BLUE,label='cos φ');ax[1].plot(deg,np.abs(co),color=ORANGE,ls='--',label='|cos φ|')
    ax[1].plot(p['degrees'],p['gain'],'o',mfc='white',mec=BLUE,ms=2.6*SCALE)
    ax[1].plot(p['degrees'],p['amplitude'],'s',mfc='white',mec=ORANGE,ms=2.2*SCALE)
    ax[1].set(xlabel=tr('Phase offset (degrees)','相位差（度）'),ylabel=tr('Normalized gain / amplitude','归一化增益／幅值'),xlim=(0,360),ylim=(-1.15,1.15),xticks=[0,90,180,270,360]);legend(ax[1])
    save(fig,'FigS1_two_tone_phase',mode,'All 73 phase points are retained. Circles show measured gain; squares show measured RMS ratio.')


def quality(m,mode):
    fig,ax=setup(3,1,6.8,tr('Fig. S2  Preamble full-scale quality checks','图S2  前导段数字满幅质量检查'),
                 tr('Illustrative 3 ms windows | All three examples passed CRC | No samples removed',
                    '示例3 ms窗口｜三条均通过CRC｜未删除采样'))
    for i,(a,q,letter) in enumerate(zip(ax,m['quality_windows'],'abc'),1):
        z=arrays(f'quality_{i}')
        panel(a,letter,tr(f"Example {i}: {q['near_full_scale_samples']} near-full-scale samples in recording",f"示例{i}：整段录音含{q['near_full_scale_samples']}个接近满幅采样"))
        a.plot(z['time_ms'],z['signal'],color=BLUE,label=tr('Recorded waveform','录音波形'))
        a.axhline(1,color=ORANGE,ls='--',lw=.8*SCALE,label=tr('Digital rail','数字满幅界限'));a.axhline(-1,color=ORANGE,ls='--',lw=.8*SCALE)
        a.set(xlabel=tr('Time relative to window center (ms)','相对窗口中心时间 (ms)'),ylabel=tr('Amplitude (a.u.)','幅度（任意单位）'),xlim=(z['time_ms'][0],z['time_ms'][-1]),ylim=(-1.17,1.17),yticks=[-1,0,1])
        if i==1:legend(a)
    save(fig,'FigS2_preamble_quality',mode,'Windows centered on the first near-full-scale sample where present, otherwise 0.07 s into the preamble; illustrative only, not random sample selection.')


def main():
    global LANG,SCALE,QA
    parser=argparse.ArgumentParser()
    parser.add_argument('--language',choices=['en','zh-CN','both'],default='en')
    parser.add_argument('--mode',choices=['paper','presentation','both'],default='both')
    parser.add_argument('--qa-helper-dir',type=Path)
    parser.add_argument('--only',help='Optional function name to render one figure')
    args=parser.parse_args()
    previous=RELEASE/'figure_export_manifest.json'
    if previous.exists(): FIGURES.update(json.loads(previous.read_text(encoding='utf-8')))
    QA=args.qa_helper_dir
    if QA:sys.path.insert(0,str(QA))
    m=json.loads((RELEASE/'data/research_data.json').read_text(encoding='utf-8'))
    functions=[modulation,phase,frequency_offset,pulse,performance,batches,example,supplementary_phase,quality]
    if args.only:functions=[f for f in functions if f.__name__==args.only]
    for LANG in (['en','zh-CN'] if args.language=='both' else [args.language]):
        for mode in (['paper','presentation'] if args.mode=='both' else [args.mode]):
            SCALE=1 if mode=='paper' else 1.5
            for function in functions:
                function(m,mode)
                print(f'EXPORTED {LANG} {mode} {function.__name__}',flush=True)
    (RELEASE/'figure_export_manifest.json').write_text(json.dumps(FIGURES,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')


if __name__=='__main__':main()
