"""Editable Word export and shared chart artwork for individual-team reports."""
from io import BytesIO
from xml.etree import ElementTree as ET
import base64
import os
os.environ.setdefault('MPLCONFIGDIR','/tmp/iq12-matplotlib')
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

FOREST='344237'; OLIVE='536747'; BODY='2F3A31'; SECONDARY='59634F'
POSITIVE='536747'; ORANGE='C25E1F'; PALE='EFF3E9'; LINE='D5DCCB'


def _rgb(hex_value):return RGBColor.from_string(hex_value)


def chart_bytes(document, kind):
    data=document['chart_data']
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'text.color':'#'+BODY,
                         'axes.labelcolor':'#'+BODY,'xtick.color':'#'+SECONDARY,'ytick.color':'#'+BODY})
    if kind=='gap':
        rows=data['gap'];fig,ax=plt.subplots(figsize=(6.7,3.35),dpi=200)
        gaps=[r['gap'] for r in rows]
        labels=[f"{r['question']} {r['short']}" for r in rows]
        positions=list(range(len(rows)))
        ax.barh(positions,gaps,color=['#'+POSITIVE if g>=0 else '#'+ORANGE for g in gaps],height=.58)
        ax.set_yticks(positions,labels);ax.invert_yaxis()
        ax.axvline(0,color='#'+FOREST,linewidth=.8)
        ax.set_xlim(min(-1.7,min(gaps)-.12),max(1.1,max(gaps)+.12))
        for i,r in enumerate(rows):
            ax.text(1.04,i,f"{r['mean']:.1f} vs {r['benchmark_mean']:.1f}  {r['gap']:+.1f}",
                    transform=ax.get_yaxis_transform(),ha='left',va='center',fontsize=8,color='#'+BODY)
        for label,gap in zip(ax.get_yticklabels(),gaps):
            if abs(gap)>=.45:label.set_fontweight('bold')
        for pos in [1.5,4.5,8.5]:ax.axhline(pos,color='#'+LINE,linewidth=.5)
        ax.set_xticks([]);ax.tick_params(axis='y',length=0,pad=6)
        for spine in ax.spines.values():spine.set_visible(False)
        fig.subplots_adjust(left=.37,right=.69,top=.97,bottom=.04)
    else:
        rows=data['trend'];fig,ax=plt.subplots(figsize=(4.4,2.0),dpi=200)
        years=[r['year'] for r in rows]
        team=[r['overall'] for r in rows];benchmark=[r['benchmark_overall'] for r in rows]
        ax.plot(years,team,color='#'+FOREST,marker='o',linewidth=2,label='Team')
        ax.plot(years,benchmark,color='#'+SECONDARY,linestyle='--',linewidth=1.5,label='Benchmark')
        ax.set_xticks(years);ax.set_ylim(min(team+benchmark)-.12,max(team+benchmark)+.12)
        ax.spines[['top','right']].set_visible(False);ax.grid(axis='y',color='#'+LINE,linewidth=.6)
        ax.text(years[-1]+.05,team[-1],'Team',color='#'+FOREST,va='center',fontsize=9)
        ax.text(years[-1]+.05,benchmark[-1],'Benchmark',color='#'+SECONDARY,va='center',fontsize=9)
        ax.set_xlim(years[0]-.1,years[-1]+.85)
        fig.tight_layout()
    buffer=BytesIO();fig.savefig(buffer,format='png',dpi=200,facecolor='white');plt.close(fig)
    return buffer.getvalue()


def chart_data_urls(document):
    return {kind:'data:image/png;base64,'+base64.b64encode(chart_bytes(document,kind)).decode() for kind in ('gap','trend')}


def _shade(cell,fill):
    tcPr=cell._tc.get_or_add_tcPr();shd=OxmlElement('w:shd');shd.set(qn('w:fill'),fill);tcPr.append(shd)


def _line(cell):
    tcPr=cell._tc.get_or_add_tcPr();borders=tcPr.first_child_found_in('w:tcBorders')
    if borders is None:borders=OxmlElement('w:tcBorders');tcPr.append(borders)
    bottom=OxmlElement('w:bottom');bottom.set(qn('w:val'),'single')
    bottom.set(qn('w:sz'),'4');bottom.set(qn('w:color'),LINE);borders.append(bottom)


def _cell_padding(cell):
    tcPr=cell._tc.get_or_add_tcPr();margins=tcPr.first_child_found_in('w:tcMar')
    if margins is None:margins=OxmlElement('w:tcMar');tcPr.append(margins)
    for side in ('left','right'):
        edge=OxmlElement('w:'+side);edge.set(qn('w:w'),'75');edge.set(qn('w:type'),'dxa')
        margins.append(edge)
    for side in ('top','bottom'):
        edge=OxmlElement('w:'+side);edge.set(qn('w:w'),'55');edge.set(qn('w:type'),'dxa')
        margins.append(edge)


def _keep(row):
    trPr=row._tr.get_or_add_trPr();trPr.append(OxmlElement('w:cantSplit'))


def _header(row):
    row._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))


def _field(paragraph,name):
    run=paragraph.add_run();begin=OxmlElement('w:fldChar');begin.set(qn('w:fldCharType'),'begin')
    code=OxmlElement('w:instrText');code.set(qn('xml:space'),'preserve');code.text=f' {name} '
    separate=OxmlElement('w:fldChar');separate.set(qn('w:fldCharType'),'separate')
    text=OxmlElement('w:t');text.text='1'
    end=OxmlElement('w:fldChar');end.set(qn('w:fldCharType'),'end')
    for part in (begin,code,separate,text,end):run._r.append(part)


def _table(doc,columns,rows,kind='table',compact=False):
    table=doc.add_table(rows=1, cols=len(columns));table.alignment=WD_TABLE_ALIGNMENT.CENTER
    table.autofit=False
    widths=[7.0/len(columns)]*len(columns)
    if len(columns)==5:widths=[2.05,1.25,1.25,1.25,1.2] if kind!='followup' else [1.75,1.75,1.15,1.4,.95]
    if len(columns)==4:widths=[1.05,1.35,3.65,.95] if kind=='actions' else [1.3,1.5,2.1,2.1]
    if len(columns)==6:widths=[2.2,.8,.8,.7,1.2,1.3]
    for i,width in enumerate(widths):table.columns[i].width=Inches(width)
    for i,(cell,text) in enumerate(zip(table.rows[0].cells,columns)):
        cell.width=Inches(widths[i]);cell.text=str(text);_shade(cell,PALE);_line(cell);_cell_padding(cell)
        for p in cell.paragraphs:
            p.style='Normal';p.paragraph_format.space_after=Pt(0)
            for run in p.runs:run.bold=True;run.font.size=Pt(9 if compact else 11);run.font.color.rgb=_rgb(FOREST)
    _header(table.rows[0]);_keep(table.rows[0])
    last_group=None
    for record in rows:
        if isinstance(record,dict):
            group=record['group']
            if group!=last_group:
                group_row=table.add_row();_keep(group_row)
                group_row.cells[0].text=group
                for c in group_row.cells:_shade(c,'F6F8F2');_line(c);_cell_padding(c)
                for c in group_row.cells[0].paragraphs[0].runs:c.bold=True;c.font.color.rgb=_rgb(OLIVE)
                last_group=group
            values=[record['item'],record['score'],record['benchmark'],record['gap'],record['change'],record['status']]
        else:values=record
        row=table.add_row();_keep(row)
        for i,(cell,value) in enumerate(zip(row.cells,values)):
            cell.width=Inches(widths[i] if i<len(widths) else widths[-1]);cell.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            cell.text=str(value);_line(cell);_cell_padding(cell)
            for p in cell.paragraphs:
                p.style='Normal';p.paragraph_format.space_after=Pt(0)
                for run in p.runs:
                    run.font.size=Pt(9 if compact else 11)
                    if str(value) in {'Above','Below'}:run.font.color.rgb=_rgb(POSITIVE if value=='Above' else ORANGE)
        if isinstance(record,dict):
            p=row.cells[0].add_paragraph(record['wording']);p.style='Caption';p.paragraph_format.space_after=Pt(0)
            for run in p.runs:run.font.size=Pt(8 if compact else 9.5);run.font.color.rgb=_rgb(SECONDARY)
    return table


def _paragraph(doc,text,style=None):
    p=doc.add_paragraph(style=style);p.add_run(text)
    return p


def make_docx(document):
    doc=Document();section=doc.sections[0]
    section.page_width=Inches(8.5);section.page_height=Inches(11)
    short=document['pages']==2
    compact=document['pages']<=5
    section.top_margin=section.bottom_margin=Inches(.65 if short else .68 if compact else .75)
    section.left_margin=section.right_margin=Inches(.75)
    styles=doc.styles
    sizes=([('Normal',9.5,BODY),('Title',22,FOREST),('Heading 1',12.5,FOREST),('Heading 2',10.5,FOREST),('Caption',8.5,SECONDARY)] if short else
           [('Normal',10,BODY),('Title',23,FOREST),('Heading 1',13.5,FOREST),('Heading 2',11,FOREST),('Caption',9,SECONDARY)] if compact else
           [('Normal',11,BODY),('Title',26,FOREST),('Heading 1',15,FOREST),('Heading 2',12,FOREST),('Caption',10,SECONDARY)])
    for name,size,color in sizes:
        st=styles[name];st.font.name='Calibri';st.font.size=Pt(size);st.font.color.rgb=_rgb(color)
        st.paragraph_format.space_after=Pt((1.5 if name=='Normal' else 3) if compact else (3 if name=='Normal' else 5))
        if name=='Normal':st.paragraph_format.line_spacing=1.05 if short else 1.08 if compact else 1.15
        if name.startswith('Heading'):
            st.font.bold=True;st.paragraph_format.keep_with_next=True
        if name=='Caption':st.font.italic=True
    # Word's built-in Title style may carry a theme-colored underline. The
    # report uses the forest-green rule below the metadata instead.
    title_ppr=styles['Title']._element.get_or_add_pPr()
    title_border=title_ppr.find(qn('w:pBdr'))
    if title_border is not None:title_ppr.remove(title_border)
    heading_ppr=styles['Heading 1']._element.get_or_add_pPr()
    heading_border=heading_ppr.find(qn('w:pBdr'))
    if heading_border is not None:heading_ppr.remove(heading_border)
    heading_border=OxmlElement('w:pBdr');heading_bottom=OxmlElement('w:bottom')
    heading_bottom.set(qn('w:val'),'single');heading_bottom.set(qn('w:sz'),'4')
    heading_bottom.set(qn('w:color'),FOREST);heading_border.append(heading_bottom)
    heading_ppr.append(heading_border)
    for band, left, right in (
        (section.header,'IQ¹² · Team engagement report',f"Willowmere Health · {document['scope']['team_name']} · {document['scope']['year']}"),
        (section.footer,'Confidential · team-level results only',None),
    ):
        first=band.paragraphs[0];first.paragraph_format.space_after=Pt(0)
        first.paragraph_format.line_spacing=Pt(1)
        first.add_run().font.size=Pt(1)
        band_table=band.add_table(rows=1,cols=2,width=Inches(7))
        band_table.autofit=False
        for column in band_table.columns:column.width=Inches(3.5)
        left_cell,right_cell=band_table.rows[0].cells
        left_cell.width=right_cell.width=Inches(3.5)
        left_cell.paragraphs[0].add_run(left)
        right_paragraph=right_cell.paragraphs[0]
        right_paragraph.alignment=WD_ALIGN_PARAGRAPH.RIGHT
        if right is None:
            right_paragraph.add_run('Page ');_field(right_paragraph,'PAGE')
            right_paragraph.add_run(' of ');_field(right_paragraph,'NUMPAGES')
        else:right_paragraph.add_run(right)
        for cell in (left_cell,right_cell):
            for paragraph in cell.paragraphs:
                paragraph.paragraph_format.space_after=Pt(0)
                for run in paragraph.runs:
                    run.font.name='Calibri';run.font.size=Pt(8);run.font.color.rgb=_rgb(SECONDARY)
    _paragraph(doc,'Willowmere Health · IQ¹² Team Insights','Caption')
    _paragraph(doc,f"{document['scope']['team_name']} Team Engagement Report · {document['scope']['year']}",'Title')
    audience={'myself':'Team manager','senior_leadership':'Senior leadership','employees':'Our team'}[document['audience']]
    meta=_paragraph(doc,f"Respondents: {document['respondents']}   ·   Benchmark: {document['scope']['year']} healthcare teams   ·   Prepared for: {audience}")
    ppr=meta._p.get_or_add_pPr();borders=OxmlElement('w:pBdr');bottom=OxmlElement('w:bottom')
    bottom.set(qn('w:val'),'single');bottom.set(qn('w:sz'),'6');bottom.set(qn('w:color'),FOREST)
    borders.append(bottom);ppr.append(borders)
    for s in document['sections']:
        if compact and s['title'].startswith('Appendix B'):
            doc.add_page_break()
        elif short and s['title']=='Key findings':
            doc.add_page_break()
        title=f"{s['number']}   {s['title']}" if 'number' in s else s['title']
        _paragraph(doc,title,'Heading 1')
        for para in s.get('paragraphs',[]):_paragraph(doc,para)
        kind=s['kind']
        if kind=='actions' and compact and not short:
            for row in s['rows']:
                _paragraph(doc,f"{row[0]}. {row[1]}: {row[2]} Timing: {row[3]}")
        elif kind in {'table','actions','followup','appendix_table'}:_table(doc,s['columns'],s['rows'],kind,compact)
        elif kind=='detail':
            _table(doc,['Item','Score','Benchmark','Gap','vs prior','Status'],s['rows'],'detail',compact)
        elif kind in {'gap_chart','trend'}:
            p=doc.add_paragraph();p.alignment=WD_ALIGN_PARAGRAPH.CENTER
            image=p.add_run().add_picture(BytesIO(chart_bytes(document,'gap' if kind=='gap_chart' else 'trend')),
                width=Inches((5.8 if short else 6.1 if compact else 6.7) if kind=='gap_chart' else 4.4))
            image._inline.docPr.set('descr','Chart of '+('item score gaps versus the healthcare benchmark' if kind=='gap_chart' else 'team and benchmark engagement by survey year'))
        elif kind in {'findings','themes'}:
            for i,item in enumerate(s['items'],1):
                heading=f"{s['number']}.{i} {item['title']}" if kind=='findings' else item['title']
                _paragraph(doc,heading,'Heading 2');_paragraph(doc,item['paragraph'])
        elif kind in {'questions','guide'}:
            for step in s.get('steps',[]):_paragraph(doc,step,'List Number')
            for question in s['questions']:_paragraph(doc,question,'List Number')
    _paragraph(doc,document['closing'],'Caption')
    output=BytesIO();doc.save(output);return output.getvalue()


def make_organization_docx(report):
    """Export the existing All Teams narrative and code-owned exhibits, without AI."""
    from .report_design import display, signed
    doc=Document();section=doc.sections[0]
    section.page_width=Inches(8.5);section.page_height=Inches(11)
    section.top_margin=section.bottom_margin=section.left_margin=section.right_margin=Inches(.75)
    for name,size,color in [('Normal',11,BODY),('Title',26,FOREST),('Heading 1',15,FOREST),('Heading 2',12,FOREST),('Caption',10,SECONDARY)]:
        st=doc.styles[name];st.font.name='Calibri';st.font.size=Pt(size);st.font.color.rgb=_rgb(color)
        st.paragraph_format.space_after=Pt(3 if name=='Normal' else 5)
        if name=='Normal':st.paragraph_format.line_spacing=1.15
        if name.startswith('Heading'):st.font.bold=True;st.paragraph_format.keep_with_next=True
    year=report['scope']['year'];audience={'myself':'Team manager','senior_leadership':'Senior leadership','employees':'Our team'}[report['audience']]
    section.header.paragraphs[0].text=f'IQ¹² · Organization engagement report     Willowmere Health · {year}'
    footer=section.footer.paragraphs[0];footer.text='Confidential · organization-level results only      Page '
    _field(footer,'PAGE');footer.add_run(' of ');_field(footer,'NUMPAGES')
    _paragraph(doc,'Willowmere Health · IQ¹² Team Insights','Caption')
    _paragraph(doc,f'Organization Engagement Report · {year}','Title')
    descriptive=report['figures'].get('descriptive') or {}
    _paragraph(doc,f"Respondents: {descriptive.get('respondents','—')} · Benchmark: {year} healthcare teams · Prepared for: {audience}")
    titles={'descriptive':'Organization results','relationships':'Relationship overview',
            'details':'Question-level relationship coverage','questions':'Suggested questions','feedback':'Recent action log'}
    for index,part in enumerate((s for s in report['sections'] if s.get('data_available',True)),1):
        category=part['category'];_paragraph(doc,f"{index}   {titles.get(category,part['heading'])}",'Heading 1')
        for p in part['paragraphs']:_paragraph(doc,p)
        for bullet in part['bullets']:_paragraph(doc,bullet,'List Bullet')
        if category=='descriptive' and descriptive:
            _table(doc,['Measure','Organization','Healthcare benchmark'],[
                ['Engagement (Q01–Q12)',display(descriptive['overall']),display(descriptive['benchmark_overall'])]])
            _table(doc,['Question','Score','Benchmark','Gap'],[[r['question']+' '+r['wording'],display(r['mean']),
                display(r['benchmark_mean']),signed(r['gap'])] for r in descriptive['questions']])
            _paragraph(doc,'Historical engagement','Heading 2')
            _paragraph(doc,' · '.join(f"{h['year']}: {display(h['overall'])}" for h in descriptive['history']))
            _paragraph(doc,'Team progress · findings addressed','Heading 2')
            _table(doc,['Team','Addressed','Displayed issues'],[[r['team_name'],str(r['done']),str(r['total'])]
                for r in descriptive['recorded_progress']])
            _paragraph(doc,'Question-level progress across teams','Heading 2')
            _table(doc,['Question','Change','Addressed','Displayed issues'],[[r['question'],
                signed(r['score_change']) if r['score_change'] is not None else '—',str(r['recorded_addressed']),str(r['recorded_total'])]
                for r in descriptive['question_progress']])
        if category=='relationships':
            data=report['figures'].get('relationships') or {}
            if isinstance(data,dict):_table(doc,['Detection type','Displayed findings'],[[k,str(v)] for k,v in data.get('detection_counts',{}).items()])
        if category=='details':
            data=report['figures'].get('details') or {}
            if isinstance(data,dict):_table(doc,['Question','Teams with displayed relationships'],[[r['question'],
                ', '.join(t['team_name'] for t in r['teams'] if t['displayed_relationships']) or 'None']
                for r in data.get('question_coverage',[])])
        if category=='questions':
            selected={e['id'] for e in part['evidence']}
            for r in (report['figures'].get('questions') or []):
                if r['evidence_id'] in selected:
                    _paragraph(doc,r['label'],'Heading 2')
                    for q in r['suggested_questions']:_paragraph(doc,q,'List Number')
        if category=='feedback':
            for r in (report['figures'].get('feedback') or {}).get('recent_activity',[]):
                _paragraph(doc,f"{r['date']} · {r['team_name']} · {', '.join(r['questions']) or 'Engagement area'} · {r['kind']}",'List Bullet')
        for c in part.get('citations',[]):_paragraph(doc,f"Source: {c['title']}, p. {c['page']}",'Caption')
    _paragraph(doc,'Recorded addressed status does not measure engagement improvement.','Caption')
    output=BytesIO();doc.save(output);return output.getvalue()
