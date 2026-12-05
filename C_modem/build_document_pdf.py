"""Build parallel PDF reports with the bundled ReportLab runtime; no plotting or audio acquisition."""
from pathlib import Path
import html
import re
import textwrap

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (BaseDocTemplate,Frame,PageTemplate,Paragraph,Spacer,PageBreak,
                               Table,TableStyle,Image,Preformatted,KeepTogether)
from reportlab.platypus.tableofcontents import TableOfContents
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from C_modem.bilingual_content import DOCUMENTS,CAPTIONS

ROOT=Path(__file__).resolve().parents[1]
RELEASE=ROOT/'materials/C/11_research_release'


def markup(text):
    text=text.replace('–','-').replace('—','-').replace('‑','-')
    text=html.escape(text)
    text=re.sub(r'\*\*([^*]+)\*\*',r'<b>\1</b>',text)
    text=re.sub(r'`([^`]+)`',r'<font name="Code">\1</font>',text)
    return text


class Report(BaseDocTemplate):
    def beforeDocument(self):self.bookmark_counter=0
    def afterFlowable(self,f):
        if isinstance(f,Paragraph) and f.style.name in ('H1','H2'):
            if f.getPlainText() in ('Contents','目录'):return
            key=f'section_{self.bookmark_counter}';self.bookmark_counter+=1
            level=0 if f.style.name=='H1' else 1
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(f.getPlainText(),key,level=level,closed=False)
            if level==0:self.notify('TOCEntry',(level,f.getPlainText(),self.page,key))


def parse_md(source,styles,width):
    out=[];lines=source.splitlines();i=0
    while i<len(lines):
        line=lines[i]
        if not line.strip():i+=1;continue
        if line.startswith('```'):
            block=[];i+=1
            while i<len(lines) and not lines[i].startswith('```'):
                block.extend(textwrap.wrap(lines[i],width=100,replace_whitespace=False,drop_whitespace=False) or ['']);i+=1
            out.extend([Preformatted('\n'.join(block),styles['Code']),Spacer(1,8)]);i+=1;continue
        if line.startswith('|'):
            rows=[]
            while i<len(lines) and lines[i].startswith('|'):
                row=[s.strip() for s in lines[i].strip().strip('|').split('|')]
                if not all(re.fullmatch(r'[-: ]+',s) for s in row):rows.append(row)
                i+=1
            n=max(len(r) for r in rows)
            cells=[[Paragraph(markup(c),styles['CellHead' if j==0 else 'Cell']) for c in row] for j,row in enumerate(rows)]
            table=Table(cells,colWidths=[width/n]*n,repeatRows=1,hAlign='LEFT')
            table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#eaf1f7')),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,0),(-1,0),.7,colors.HexColor('#9db4c9')),('LINEBELOW',(0,1),(-1,-1),.35,colors.HexColor('#d9e1e8')),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),7)]))
            out.extend([table,Spacer(1,12)]);continue
        if line.startswith('#'):
            n=len(line)-len(line.lstrip('#'));out.append(Paragraph(markup(line[n:].strip()),styles['H1' if n==1 else 'H2']));i+=1;continue
        if line.startswith('- '):
            out.append(Paragraph('• '+markup(line[2:]),styles['Body']));i+=1;continue
        para=[line];i+=1
        while i<len(lines) and lines[i].strip() and not lines[i].startswith(('#','|','```','- ')):
            para.append(lines[i]);i+=1
        out.append(Paragraph(markup(' '.join(para)),styles['Body']))
    return out


def build(lang):
    cn=lang=='zh-CN';body='ZH' if cn else 'EN';bold='ZHbold' if cn else 'ENbold'
    styles={
      'Title':ParagraphStyle('Title',fontName=bold,fontSize=25,leading=33,textColor=colors.HexColor('#183951'),spaceAfter=22),
      'Deck':ParagraphStyle('Deck',fontName=body,fontSize=12,leading=19,textColor=colors.HexColor('#53677b'),spaceAfter=15),
      'H1':ParagraphStyle('H1',fontName=bold,fontSize=16,leading=22,textColor=colors.HexColor('#183951'),spaceBefore=15,spaceAfter=11,keepWithNext=True),
      'H2':ParagraphStyle('H2',fontName=bold,fontSize=12,leading=17,textColor=colors.HexColor('#2468a2'),spaceBefore=13,spaceAfter=7,keepWithNext=True),
      'Body':ParagraphStyle('Body',fontName=body,fontSize=10,leading=15,spaceAfter=8,wordWrap='CJK' if cn else None),
      'Caption':ParagraphStyle('Caption',fontName=body,fontSize=9.5,leading=14,spaceAfter=10,wordWrap='CJK' if cn else None),
      'Cell':ParagraphStyle('Cell',fontName=body,fontSize=8.8,leading=12,wordWrap='CJK'),
      'CellHead':ParagraphStyle('CellHead',fontName=bold,fontSize=8.8,leading=12,wordWrap='CJK'),
      'Code':ParagraphStyle('Code',fontName='Code',fontSize=8,leading=10.5,backColor=colors.HexColor('#f1f4f7'),borderPadding=7,spaceAfter=10),
      'TOC0':ParagraphStyle('TOC0',fontName=body,fontSize=10,leading=16,spaceBefore=6),
      'TOC1':ParagraphStyle('TOC1',fontName=body,fontSize=9,leading=14,leftIndent=14)}
    filename='C_Research_Report_ZH.pdf' if cn else 'C_Research_Report_EN.pdf'
    path=RELEASE/'reports'/filename;path.parent.mkdir(parents=True,exist_ok=True)
    width,height=A4;margin=48
    doc=Report(str(path),pagesize=A4,leftMargin=margin,rightMargin=margin,topMargin=48,bottomMargin=48,
               title='成员C声学通信科研报告' if cn else 'Member C Acoustic Communication Research Report',
               author='Member C',creator='C research release v2')
    def on_page(canvas,document):
        canvas.saveState();canvas.setStrokeColor(colors.HexColor('#d9e1e8'));canvas.setLineWidth(.45)
        canvas.line(margin,35,width-margin,35)
        canvas.setFont(body,8);canvas.setFillColor(colors.HexColor('#617285'))
        canvas.drawString(margin,23,'成员C · 科研交付v2 · 2026-12-04' if cn else 'Member C · Research release v2 · 4 December 2026')
        canvas.drawRightString(width-margin,23,str(document.page));canvas.restoreState()
    doc.addPageTemplates(PageTemplate(id='body',frames=[Frame(margin,48,width-2*margin,height-96,leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)],onPage=on_page))
    story=[Spacer(1,65),Paragraph('声学文字传输<br/>实验、证据与边界' if cn else 'Acoustic Text Transmission<br/>Experiments, Evidence and Limits',styles['Title']),
           Paragraph('调制、同步、频谱与真实手机录音<br/>中英配套 · 中文版' if cn else 'Modulation, synchronization, spectra and real phone recordings<br/>Bilingual companion edition · English default',styles['Deck']),
           Paragraph('24条已知条件独立录音，另1条距离未知；保留全部批次和失败。' if cn else '24 independent recordings with known conditions, plus one unknown-distance record; all batches and failures retained.',styles['Body']),
           Paragraph('12月8日技术内容本地完成；团队推送、接入和M验收仍待完成。' if cn else 'December 8 technical work is complete locally; repository delivery, team integration and M acceptance remain pending.',styles['Body']),
           Spacer(1,20),Paragraph('原始音频不随交接包分发；本报告使用可追溯派生数据。' if cn else 'Raw microphone audio is not distributed in the handoff package; the report uses traceable derived evidence.',styles['Deck']),PageBreak(),
           Paragraph('目录' if cn else 'Contents',styles['H1'])]
    toc=TableOfContents();toc.levelStyles=[styles['TOC0'],styles['TOC1']];story+=[toc,PageBreak()]
    for key in ('REPORT.md','METHODS.md'):
        source=DOCUMENTS[f'materials/C/11_research_release/{key}'][lang]
        story+=parse_md(source,styles,width-2*margin);story.append(PageBreak())
    for key,value in CAPTIONS.items():
        title=value[2 if cn else 0];caption=value[3 if cn else 1]
        number=key.split('_')[0].replace('Fig','')
        label=('图'+number) if cn else ('Figure '+number)
        story.append(Paragraph(markup(label+' · '+title),styles['H1']))
        picture=Image(str(RELEASE/'figures'/lang/'paper'/f'{key}.png'))
        scale=min((width-2*margin)/picture.imageWidth,430/picture.imageHeight)
        picture.drawWidth=picture.imageWidth*scale;picture.drawHeight=picture.imageHeight*scale
        picture.hAlign='CENTER'
        story.extend([picture,Spacer(1,10),Paragraph(markup(caption),styles['Caption']),PageBreak()])
    story.append(Paragraph('数据、复现与交接' if cn else 'Data, Reproduction and Handoff',styles['H1']))
    handoff=('''## 12月8日技术状态

模拟调制与恢复、相位变化曲线、公共modulate/demodulate初版均已在本地完成。32组32768比特零误码；440 Hz同相恢复NRMSE约5.78e-6。完整逐项清单见C_modem/DELIVERY_CHECKLIST.zh-CN.md。

## 正式交接待办

- 提交并推送约定C文件，用户通知M。
- D1/D2实际接入接口，由M核对共享CRC和前导补充。
- 核对课件本体页码，配合S录制成功演示/备份视频。
- 后续与D2接入A的48 kHz真实冲激响应及测量条件。

## 数据与复现

完整原批和追加记录保留，未知距离首次录音单列。原始音频留在本地、未随包分发；派生绘图数据、机器可读结果、双语图注与方法已包含。科研图复跑使用C_modem.research_figures，软件检查命令见C_modem/README.zh-CN.md。新渲染需重新检查，不能继承旧QA。
''' if cn else '''## December 8 technical status

Internal analog recovery, the phase-response curve and initial public modulate/demodulate functions are complete locally. The 32-case modem check covers 32,768 bits without error; aligned 440 Hz recovery NRMSE is about 5.78e-6. The full itemized checklist is C_modem/DELIVERY_CHECKLIST.md.

## Formal handoff still pending

- Commit/push the agreed C files and notify M.
- Confirm D1/D2 integration; M reconciles CRC and chirp supplements.
- Verify actual course-slide pages and record a successful demonstration/backup video with S.
- Later integrate A's measured 48 kHz impulse response and conditions with D2.

## Data and reproduction

All original/additional records remain, with the first unknown-distance recording separate. Raw microphone audio stays local; derived plot data, machine-readable results, bilingual captions and methods are included. Use C_modem.research_figures to reproduce the figures and C_modem/README.md for software checks. New renders need fresh QA rather than inheriting an earlier pass.
''')
    story+=parse_md(handoff,styles,width-2*margin)
    story.append(Paragraph('完整命令请从Markdown复制；印刷版代码行可能换行。' if cn else 'Copy executable commands from Markdown; printed code lines may wrap.',styles['Caption']))
    doc.multiBuild(story,maxPasses=4)
    print(str(path),flush=True)


def main():
    pdfmetrics.registerFont(TTFont('EN','C:/Windows/Fonts/arial.ttf'))
    pdfmetrics.registerFont(TTFont('ENbold','C:/Windows/Fonts/arialbd.ttf'))
    pdfmetrics.registerFont(TTFont('ZH','C:/Windows/Fonts/msyh.ttc',subfontIndex=0))
    pdfmetrics.registerFont(TTFont('ZHbold','C:/Windows/Fonts/msyhbd.ttc',subfontIndex=0))
    pdfmetrics.registerFont(TTFont('Code','C:/Windows/Fonts/consola.ttf'))
    pdfmetrics.registerFontFamily('EN',normal='EN',bold='ENbold',italic='EN',boldItalic='ENbold')
    pdfmetrics.registerFontFamily('ZH',normal='ZH',bold='ZHbold',italic='ZH',boldItalic='ZHbold')
    build('en');build('zh-CN')


if __name__=='__main__':main()
