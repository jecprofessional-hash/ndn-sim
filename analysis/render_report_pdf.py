#!/usr/bin/env python3
"""Render the paper-wide Markdown report to a compact, searchable PDF."""
import re
from pathlib import Path
from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Preformatted, KeepTogether

root=Path(__file__).resolve().parents[1]
source=root/'docs/paper-wide-comparison.md'
target=root/'docs/paper-wide-comparison.pdf'
styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='DocTitle',parent=styles['Title'],fontName='Helvetica-Bold',fontSize=19,leading=23,textColor=colors.HexColor('#16324f'),alignment=TA_LEFT,spaceAfter=12))
styles.add(ParagraphStyle(name='H2x',parent=styles['Heading2'],fontName='Helvetica-Bold',fontSize=14,leading=17,textColor=colors.HexColor('#174a70'),spaceBefore=12,spaceAfter=6,keepWithNext=True))
styles.add(ParagraphStyle(name='H3x',parent=styles['Heading3'],fontSize=11,leading=14,textColor=colors.HexColor('#174a70'),spaceBefore=9,spaceAfter=4,keepWithNext=True))
styles.add(ParagraphStyle(name='Bodyx',parent=styles['BodyText'],fontSize=9.2,leading=12.2,spaceAfter=6))
styles.add(ParagraphStyle(name='Tablex',parent=styles['BodyText'],fontSize=7.6,leading=9.2,spaceAfter=0))
styles.add(ParagraphStyle(name='CodeBlockx',fontName='Courier',fontSize=7.2,leading=9,backColor=colors.HexColor('#f3f5f7'),borderPadding=5,spaceBefore=3,spaceAfter=7))

def inline(s):
    s=s.strip()
    s=re.sub(r'\[([^\]]+)\]\([^)]+\)',r'\1',s)
    s=s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
    s=re.sub(r'`([^`]+)`',r'<font name="Courier">\1</font>',s)
    s=re.sub(r'\*\*(.+?)\*\*',r'<b>\1</b>',s)
    s=re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)',r'<i>\1</i>',s)
    s=s.replace(r'\(', '').replace(r'\)', '').replace(r'\gamma','γ').replace('M_{soft}','Msoft').replace('D_{soft}','Dsoft')
    return s

def splitrow(line):
    return [x.strip() for x in line.strip().strip('|').split('|')]

def page(canvas,doc):
    canvas.saveState(); w,h=A4
    canvas.setStrokeColor(colors.HexColor('#c5d0da')); canvas.line(17*mm,14*mm,w-17*mm,14*mm)
    canvas.setFont('Helvetica',8); canvas.setFillColor(colors.HexColor('#586674'))
    canvas.drawString(17*mm,9*mm,'Paper-wide ndnADC comparison')
    canvas.drawRightString(w-17*mm,9*mm,str(doc.page)); canvas.restoreState()

lines=source.read_text().splitlines(); flow=[]; i=0
while i<len(lines):
    line=lines[i].strip()
    if not line: i+=1; continue
    if line.startswith('```'):
        i+=1; buf=[]
        while i<len(lines) and not lines[i].strip().startswith('```'): buf.append(lines[i]); i+=1
        flow.append(Preformatted('\n'.join(buf),styles['CodeBlockx'])); i+=1; continue
    if line.startswith('|'):
        table=[]
        while i<len(lines) and lines[i].strip().startswith('|'):
            row=splitrow(lines[i]);
            if not all(re.fullmatch(r':?-{3,}:?',c.replace(' ','')) for c in row): table.append([Paragraph(inline(c),styles['Tablex']) for c in row])
            i+=1
        if table:
            n=max(len(r) for r in table); table=[r+[Paragraph('',styles['Tablex'])]*(n-len(r)) for r in table]
            avail=A4[0]-34*mm
            widths=[avail/n]*n
            t=Table(table,colWidths=widths,repeatRows=1,hAlign='LEFT')
            t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#e7eef4')),('TEXTCOLOR',(0,0),(-1,0),colors.HexColor('#16324f')),('GRID',(0,0),(-1,-1),.35,colors.HexColor('#9ba8b4')),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),4),('RIGHTPADDING',(0,0),(-1,-1),4),('TOPPADDING',(0,0),(-1,-1),4),('BOTTOMPADDING',(0,0),(-1,-1),4)]))
            flow.extend([t,Spacer(1,6)])
        continue
    if line.startswith('# '): flow.append(Paragraph(inline(line[2:]),styles['DocTitle'])); i+=1; continue
    if line.startswith('## '): flow.append(Paragraph(inline(line[3:]),styles['H2x'])); i+=1; continue
    if line.startswith('### '): flow.append(Paragraph(inline(line[4:]),styles['H3x'])); i+=1; continue
    if re.match(r'^\d+\. ',line):
        flow.append(Paragraph('• '+inline(re.sub(r'^\d+\. ','',line)),styles['Bodyx'])); i+=1; continue
    if line.startswith('- '):
        flow.append(Paragraph('• '+inline(line[2:]),styles['Bodyx'])); i+=1; continue
    paragraph=[line]; i+=1
    while i<len(lines) and lines[i].strip() and not lines[i].lstrip().startswith(('#','|','```','- ')) and not re.match(r'^\d+\. ',lines[i].lstrip()): paragraph.append(lines[i].strip()); i+=1
    flow.append(Paragraph(inline(' '.join(paragraph)),styles['Bodyx']))

doc=SimpleDocTemplate(str(target),pagesize=A4,rightMargin=17*mm,leftMargin=17*mm,topMargin=16*mm,bottomMargin=20*mm,title='Paper-wide ndnADC comparison',author='ndnSIM evaluation')
doc.build(flow,onFirstPage=page,onLaterPages=page)
print(target)
