"""Write paired C-only documentation and an English-default research HTML viewer."""
import argparse
import hashlib
import html
import json
from pathlib import Path
import re
import shutil
import zipfile

from C_modem.bilingual_content import DOCUMENTS,CAPTIONS
from C_modem.research_data import ROOT,RELEASE


def companion(path):return path.with_name(path.stem+'.zh-CN.md')

def figure_label(key,cn=False):
    part=key.split('_')[0].replace('Fig','')
    return ('图'+part) if cn else ('Figure '+part)


def inline(text):
    text=html.escape(text)
    text=re.sub(r'`([^`]+)`',r'<code>\1</code>',text)
    text=re.sub(r'\*\*([^*]+)\*\*',r'<strong>\1</strong>',text)
    return text


def markdown_html(text):
    lines=text.splitlines();parts=[];i=0
    while i<len(lines):
        line=lines[i]
        if line.startswith('```'):
            code=[];i+=1
            while i<len(lines) and not lines[i].startswith('```'):code.append(lines[i]);i+=1
            parts.append('<pre><code>'+html.escape('\n'.join(code))+'</code></pre>');i+=1;continue
        if line.startswith('|'):
            table=[]
            while i<len(lines) and lines[i].startswith('|'):
                row=[c.strip() for c in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r'[-: ]+',c) for c in row):table.append(row)
                i+=1
            parts.append('<div class="table-wrap"><table>'+''.join('<tr>'+''.join(f'<{"th" if j==0 else "td"}>'+inline(c)+f'</{"th" if j==0 else "td"}>' for c in row)+'</tr>' for j,row in enumerate(table))+'</table></div>');continue
        if line.startswith('#'):
            n=len(line)-len(line.lstrip('#'));parts.append(f'<h{min(n,4)}>'+inline(line[n:].strip())+f'</h{min(n,4)}>')
        elif line.startswith('- '):parts.append('<p class="item">'+inline(line[2:])+'</p>')
        elif line.strip():
            para=[line];i+=1
            while i<len(lines) and lines[i].strip() and not lines[i].startswith(('#','|','```','- ')):
                para.append(lines[i]);i+=1
            parts.append('<p>'+inline(' '.join(para))+'</p>');continue
        i+=1
    return '\n'.join(parts)


def write_pair(path,en,zh):
    en=en.rstrip()+'\n';zh=zh.rstrip()+'\n'
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True);cn=companion(path)
    path.write_text(f'English (default) | [简体中文]({cn.name})\n\n'+en,encoding='utf-8')
    cn.write_text(f'[English]({path.name}) | 简体中文\n\n'+zh,encoding='utf-8')


def build_docs():
    docs=dict(DOCUMENTS)
    for key,value in CAPTIONS.items():
        title,en,zh_title,zh=value
        docs[f'materials/C/11_research_release/captions/{key}.md']={'en':f'# {title}\n\n{en}\n','zh-CN':f'# {zh_title}\n\n{zh}\n'}
    docs['materials/C/11_research_release/CAPTIONS.md']={}
    for lang,index in [('en',0),('zh-CN',1)]:
        body='# '+('Figure Legends' if lang=='en' else '详细图注')+'\n\n'
        for key,v in CAPTIONS.items():body+=f'## {figure_label(key,lang=="zh-CN")}: {v[0 if lang=="en" else 2]}\n\n{v[1 if lang=="en" else 3]}\n\n'
        docs['materials/C/11_research_release/CAPTIONS.md'][lang]=body
    docs['materials/C/11_research_release/data/README.md']={
        'en':'# Frozen Derived Plotting Data\n\nThese arrays/CSVs are derived from the original saved simulations and the full deduplicated acoustic ledger. Numeric values are language-neutral. File hashes and declared example/window choices are recorded in research_data.json. No raw microphone WAV is included. The first unknown-distance recording remains in acoustic_recordings.csv but not measured-condition groups. See DATA_DICTIONARY and METHODS one directory above for definitions.\n',
        'zh-CN':'# 冻结派生绘图数据\n\n数组/CSV来自保存的原仿真和完整去重声学账本，数值与语言无关。research_data.json记录文件摘要及示例/窗口选择，不含原始麦克风WAV。首次距离未知录音仍在acoustic_recordings.csv中，但不进入量定条件组。字段及方法见上一级DATA_DICTIONARY、METHODS中文版。\n'}
    docs['materials/C/11_research_release/qa/README.md']={
        'en':'# Figure and Document QA\n\nPer-language/per-mode folders contain final draw-time panel alignment, PDF glyph-size and collision reports. audit_summary.json identifies final failures, if any. Diagnostic montages and page renders are internal review aids, not source data or additional scientific figures. New unaudited renders do not inherit a previous pass. See ../QA.md.\n',
        'zh-CN':'# 图形与文档检查\n\n各语言/用途文件夹保存最终绘制后的面板对齐、PDF字形及碰撞报告；audit_summary.json列出仍有的失败。诊断拼图和页面渲染只是审查工具，不是源数据或新增科研图。未审查的新渲染不能继承旧通过状态，详见../QA.zh-CN.md。\n'}
    expected={str(p.relative_to(ROOT)).replace('\\','/') for base in (ROOT/'C_modem',ROOT/'materials/C') for p in base.rglob('*.md') if '.zh-CN.' not in p.name}
    missing=expected-set(docs)
    if missing:raise ValueError(f'Unmapped prose files: {sorted(missing)}')
    pairs=[]
    for rel,value in sorted(docs.items()):
        p=ROOT/rel;write_pair(p,value['en'],value['zh-CN'])
        pairs.append({'english':rel,'chinese':str(companion(Path(rel))).replace('\\','/'),
                      'english_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
                      'chinese_sha256':hashlib.sha256(companion(p).read_bytes()).hexdigest()})
    coverage={'default_language':'en','paired_language':'zh-CN','scope':'C only','document_pairs':pairs,
              'untranslated_evidence_files':['materials/C/02_text_loopback/demo_recovered.txt','materials/C/03_sync/recovered_text.txt','materials/C/03_sync/received_text.txt'],
              'explanation':'These text files are literal decoded payload evidence, not prose; code and machine metadata are preserved. Team-root and other-member files are outside scope.'}
    (RELEASE/'language_coverage.json').write_text(json.dumps(coverage,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    return docs


def html_report(docs):
    css='''*{box-sizing:border-box}body{margin:0;background:#edf1f5;color:#23364b;font:16px/1.7 Arial,"Microsoft YaHei",sans-serif}main{max-width:1100px;margin:32px auto;background:white;padding:55px 65px;border-top:5px solid #2468a2}nav{font-size:14px;border-bottom:1px solid #dce3ea;padding-bottom:18px}nav a{margin-right:20px;color:#2468a2}h1{font-size:34px;line-height:1.25;letter-spacing:-.4px}h2{font-size:23px;margin-top:38px;color:#183951}h3{font-size:18px}p{max-width:950px}figure{margin:42px 0;padding:25px 0;border-top:1px solid #dce3ea;break-inside:avoid}img{display:block;width:100%;height:auto}figcaption{font-size:15px;color:#425569;margin-top:18px}table{border-collapse:collapse;width:100%;font-size:14px}th,td{text-align:left;border-bottom:1px solid #dce3ea;padding:10px 12px;vertical-align:top}th{background:#edf3f8;color:#214966}.table-wrap{overflow:auto}code{font-family:Consolas,monospace;font-size:.9em;background:#f2f5f8;padding:2px 4px}pre{background:#f2f5f8;padding:18px;white-space:pre-wrap}.item{padding-left:16px;border-left:2px solid #dce3ea}.muted{color:#617285;font-size:14px}@media(max-width:750px){main{margin:0;padding:28px 20px}h1{font-size:27px}}@media print{body{background:white}main{max-width:none;border:0;margin:0;padding:0}nav{display:none}figure{break-before:page}img{max-height:220mm;object-fit:contain}a{color:inherit}}'''
    for lang in ('en','zh-CN'):
        cn=lang=='zh-CN';report=docs['materials/C/11_research_release/REPORT.md'][lang];methods=docs['materials/C/11_research_release/METHODS.md'][lang]
        parts=[f'<!doctype html><html lang="{lang}"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>C Research Report</title><style>{css}</style><main>',
               '<nav><a href="index.html">English</a><a href="index.zh-CN.html">简体中文</a><a href="#figures">'+('图表' if cn else 'Figures')+'</a><a href="#methods">'+('方法' if cn else 'Methods')+'</a></nav>',
               markdown_html(report),'<h1 id="figures">'+('图表与详细图注' if cn else 'Figures and Detailed Legends')+'</h1>']
        for key,v in CAPTIONS.items():
            title=v[2 if cn else 0];cap=v[3 if cn else 1]
            parts.append(f'<figure id="{key}"><h2>{html.escape(figure_label(key,cn)+" · "+title)}</h2><img src="figures/{lang}/presentation/{key}.png" alt="{html.escape(title)}"><figcaption>{html.escape(cap)}</figcaption></figure>')
        parts+=['<h1 id="methods">'+('详细方法' if cn else 'Detailed Methods')+'</h1>',markdown_html(methods),'<p class="muted">'+('成员C · 2026-12-04 · 本地交付待团队验收' if cn else 'Member C · 4 December 2026 · Local release; team acceptance pending')+'</p></main></html>']
        (RELEASE/('index.zh-CN.html' if cn else 'index.html')).write_text('\n'.join(parts),encoding='utf-8')


def legacy_aliases():
    mappings={
      '01_phase/01_signal_recovery':'FigS1_two_tone_phase','01_phase/02_phase_response':'FigS1_two_tone_phase',
      '04_analog/01_time_domain':'Fig01_modulation','04_analog/02_frequency_shift':'Fig01_modulation',
      '04_analog/03_phase_440':'Fig02_phase','04_analog/04_beat_1_hz':'Fig03_frequency_offset',
      '04_analog/05_beat_5_hz':'Fig03_frequency_offset','04_analog/06_beat_20_hz':'Fig03_frequency_offset',
      '05_pulse/01_baseband_comparison':'Fig04_pulse_shaping','05_pulse/02_spectrum_comparison':'Fig04_pulse_shaping',
      '10_final_figures/01_distance_success':'Fig05_acoustic_performance','10_final_figures/02_volume_success':'Fig05_acoustic_performance'}
    backup=ROOT.parent/'work/bilingual/C_figures_before_v2.zip'
    if not backup.exists():
        with zipfile.ZipFile(backup,'x',compression=zipfile.ZIP_DEFLATED) as z:
            for stem in mappings:
                for ext in ('.png','.pdf','.svg','.layout.json'):
                    p=ROOT/'materials/C'/(stem+ext)
                    if p.exists():z.write(p,p.relative_to(ROOT))
    aliases=[]
    for stem,key in mappings.items():
        for lang in ('en','zh-CN'):
            suffix='' if lang=='en' else '.zh-CN'
            for ext in ('.png','.pdf','.svg'):
                mode='presentation' if ext=='.png' else 'paper'
                source=RELEASE/'figures'/lang/mode/(key+ext)
                target=ROOT/'materials/C'/(stem+suffix+ext)
                shutil.copy2(source,target)
                aliases.append({'alias':str(target.relative_to(ROOT)).replace('\\','/'),'canonical':str(source.relative_to(ROOT)).replace('\\','/'),'language':lang,'expanded_composite_figure':True})
        old=ROOT/'materials/C'/(stem+'.layout.json')
        old.write_text(json.dumps({'status':'COMPATIBILITY ALIAS','canonical_figure':key,'note':'Current measured layout and QA are in 11_research_release/qa; this is not the original single-panel geometry'},indent=2)+'\n',encoding='utf-8')
    (RELEASE/'legacy_alias_manifest.json').write_text(json.dumps(aliases,indent=2)+'\n',encoding='utf-8')


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--aliases',action='store_true');args=parser.parse_args()
    docs=build_docs();html_report(docs)
    if args.aliases:legacy_aliases()
    print(json.dumps({'document_pairs':len(docs),'default_language':'en','scope':'C only','html_languages':2,'legacy_aliases_updated':args.aliases},indent=2))


if __name__=='__main__':main()
