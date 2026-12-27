"""Presentation-only vector revision. No observations or models are generated."""
from pathlib import Path
from archive_paths import data_root, work_root
import csv
import re
import sys, json, math, hashlib
import pymupdf as fitz
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, black, white

SCRIPT_ROOT=Path(__file__).parent
ROOT=work_root()
BASE=data_root()/'source_figures'
OUT=ROOT/'figures'
OUT.mkdir(parents=True,exist_ok=True)
receipts=[]

def text(c,x,y,t,size=16,font='Times-Roman',align='center',color=black):
    c.setFillColor(color); c.setFont(font,size)
    for k,line in enumerate(t.split('\n')):
        yy=y+(len(t.split('\n'))-1)*size*.58-k*size*1.16
        getattr(c,{'center':'drawCentredString','left':'drawString','right':'drawRightString'}[align])(x,yy,line)

def node(c,x,y,label,w=144,h=55,main=False):
    c.setFillColor(HexColor('#eeeeee') if main else white)
    c.setStrokeColor(black);c.setLineWidth(1.8)
    c.roundRect(x-w/2,y-h/2,w,h,13,fill=1,stroke=1)
    text(c,x,y-5,label,17 if main else 15,'Times-Bold' if main else 'Times-Roman')

def arrow(c,points,sign,sx,sy,kind='positive',dashed=False):
    colors={'positive':'#187f4b','negative':'#a32f32','uncertain':'#986215'}
    c.setStrokeColor(HexColor(colors[kind]));c.setFillColor(HexColor(colors[kind]))
    c.setLineWidth(2); c.setDash([7,5] if dashed else [])
    p=c.beginPath();p.moveTo(*points[0])
    for xy in points[1:]:p.lineTo(*xy)
    c.drawPath(p)
    a,b=points[-2:];angle=math.atan2(b[1]-a[1],b[0]-a[0]);length=10
    tri=c.beginPath();tri.moveTo(*b)
    tri.lineTo(b[0]-length*math.cos(angle-.35),b[1]-length*math.sin(angle-.35))
    tri.lineTo(b[0]-length*math.cos(angle+.35),b[1]-length*math.sin(angle+.35));tri.close()
    c.setDash([]);c.drawPath(tri,fill=1,stroke=0)
    text(c,sx,sy,sign,23,'Times-Bold')

def schematic(filename,feedback):
    c=canvas.Canvas(str(OUT/filename),pagesize=(1000,480))
    # Signs always describe improved safety (lower casualty risk).
    arrow(c,[(213,380),(293,273)],'+',244,342)
    arrow(c,[(164,240),(248,240)],'+/-',205,253,'uncertain',True)
    arrow(c,[(213,100),(293,207)],'+',245,151)
    arrow(c,[(651,380),(639,273)],'+',665,335)
    arrow(c,[(819,347),(693,273)],'+',760,321,'positive',True)
    arrow(c,[(826,240),(723,240)],'-',763,254,'negative',True)
    arrow(c,[(820,111),(683,207)],'+',756,170)
    arrow(c,[(651,100),(639,207)],'-',666,152,'negative')
    if feedback:
        arrow(c,[(390,220),(390,168),(615,168),(615,207)],'+',503,176,'positive',True)
        arrow(c,[(615,273),(615,323),(390,323),(390,273)],'+',503,332,'positive',True)
        text(c,503,355,'NIS (proposed)',15)
        text(c,503,143,'SIN (proposed)',15)
    else:
        arrow(c,[(392,240),(548,240)],'+',475,261,'positive',True)
        text(c,475,212,'SIN',16)
    node(c,320,240,'Walking\ndemand',144,65,True)
    node(c,635,240,'Improved pedestrian\nsafety (lower risk)',174,65,True)
    node(c,180,405,'Urban design',150)
    node(c,90,240,'Socioeconomic\nstatus',148,62)
    node(c,180,75,'Alternative\ntransport costs',158,62)
    node(c,655,405,'Engineering',146)
    node(c,850,367,'Education',146)
    node(c,875,240,'Vehicle exposure',146)
    node(c,850,80,'Enforcement',146)
    node(c,655,75,'Emergency\nresponse time',156,62)
    text(c,500,15,'Solid arrows: stronger literature support     Dashed arrows: limited or mixed evidence',14)
    c.save();receipts.append({'file':filename,'action':'redrawn conceptual diagram; all signs horizontal'})

def timeline():
    import runpy
    runpy.run_path(str(SCRIPT_ROOT/'redraw_timeline.py'),run_name='__main__')
    receipts.append({'file':'FINALSUMMARY.pdf','action':'nominal windows, NTS overlap and conditional prediction sample'})

def coefficients():
    c=canvas.Canvas(str(OUT/'betas1.pdf'),pagesize=(900,480))
    x0,x1=355,805
    def xx(b):return x0+(b+.5)/2.1*(x1-x0)
    text(c,450,444,'Reported Test 1 rate-share elasticities',24,'Times-Bold')
    for b in [-.5,0,.5,1,1.5]:
        c.setStrokeColor(HexColor('#bbbbbb') if b not in (0,1) else HexColor('#555555'))
        c.setDash([4,4] if b in (0,1) else [1,4]);c.line(xx(b),104,xx(b),405)
        text(c,xx(b),80,f'{b:g}',16)
    with (data_root()/'expected_coefficients.csv').open() as f:
        targets={r['setting']:r['reported'] for r in csv.DictReader(f) if r['test']=='log_levels'}
    for y,label,key in [(365,'Pennsylvania (KSI)','penn'),(295,'England (KSI)','ksi'),(225,'England (fatalities)','england'),(155,'US (fatalities)','us')]:
        b=float(targets[key])
        text(c,x0-25,y-5,label,19,align='right')
        c.setFillColor(black);c.circle(xx(b),y,6,fill=1,stroke=0)
        text(c,xx(b)+14,y-5,targets[key],17,align='left')
    c.setDash([]);text(c,580,41,'Casualty-rate / walking-share elasticity',18)
    text(c,450,12,'Equal marker sizes; no significance encoding. Zero and one are descriptive reference values.',14)
    c.save();receipts.append({'file':'betas1.pdf','action':'existing four main-table point estimates; no external estimands mixed; no new inference'})

def lines(page):
    for b in page.get_text('dict')['blocks']:
        for l in b.get('lines',[]):
            yield l,''.join(x['text'] for x in l['spans'])


def restore_pennsylvania_tick(doc):
    """Restore the missing exponent in Figure A2(a) from the adjacent tick."""
    page = doc[0]
    labels = page.get_text().splitlines()
    if '−3x10−5' in labels:
        return
    if '−3x10−' not in labels or '−2x10−5' not in labels:
        raise ValueError('Unexpected vertical axis in sinpenn.pdf')

    # The original plot stores each tick as a separate PDF text object.
    # Keep the bottom baseline and use the next tick's alignment and exponent.
    stream, = page.get_contents()
    content = doc.xref_stream(stream)
    objects = re.findall(rb'(?ms)^BT\n.*?^ET$', content)

    def negative_tick(mantissa):
        # The embedded maths font encodes both minus signs as a zero byte.
        tick, = (item for item in objects if mantissa in item and item.count(b'(\x00) Tj') == 2)
        return tick

    lowest = negative_tick(b'(3x10)')
    adjacent = negative_tick(b'(2x10)')
    # The first Td after BT and the font selection positions the tick.
    baseline = lowest.splitlines()[2].split()[1]
    template = adjacent.splitlines()
    left, _, operator = template[2].split()
    template[2] = b' '.join((left, baseline, operator))
    corrected = b'\n'.join(template).replace(b'(2x10)', b'(3x10)')
    doc.update_stream(stream, content.replace(lowest, corrected, 1))


def relabel(filename,kind,place,outcome,walk):
    source=fitz.open(BASE/filename);p=source[0];w,h=p.rect.width,p.rect.height
    if filename == 'sinpenn.pdf':
        restore_pennsylvania_tick(source)
    originals=list(lines(p))
    todo=[];key=[];header=None
    for l,t in originals:
        r=fitz.Rect(l['bbox'])
        if t.startswith('Pedestrian Demand Per Capita') or t.startswith('Change in Pedestrian Demand Per Capita'):
            axis=('Change in '+walk+' (proportion)') if kind!='base' else walk+' (proportion)'
            todo.append((r,l['dir'],axis,'axis'))
        elif t in ['Pedestrian KSI Per Capita','Pedestrian Fatalities Per Capita','Change in Pedestrian KSI Per Capita','Change in Pedestrian Fatalities Per Capita']:
            axis=('Earlier change in ' if kind=='nis' else 'Change in ' if kind=='sin' else '')+outcome+' / person'
            todo.append((r,l['dir'],axis,'axis'))
        elif r.y0<65 and ('Versus' in t or 'Lagged by Two Periods' in t):
            todo.append((r,l['dir'],'','title'))
        elif t.startswith('Points in Time') or t.startswith('Periods (t)'):
            header=r
        elif (' & ' in t or '&' in t) and (t.startswith(('cI','cV','fI','fV','∆c','∆f'))) and r.x0>w*.65:
            key.append((r,t))
    assert len([v for v in todo if v[3]=='axis'])==2,(filename,todo)
    assert header and len(key)=={'base':5,'sin':4,'nis':2}[kind],(filename,key)
    for r,dr,t,what in todo:
        # A thin strip through each glyph removes the label without touching
        # neighbouring tick labels whose font bounding boxes can overlap.
        if dr[0]>.5:
            cut=fitz.Rect(r.x0,r.y0+r.height*.45,r.x1,r.y0+r.height*.55)
        else:
            cut=fitz.Rect(r.x0+r.width*.45,r.y0,r.x0+r.width*.55,r.y1)
        p.add_redact_annot(cut,fill=False,cross_out=False)
    # Cover the old period key and its border, keeping all observations and fitted curves.
    keybox=fitz.Rect(header.x0-12,header.y0-6,w, max(k[0].y1 for k in key)+10)
    p.add_redact_annot(keybox,fill=(1,1,1),cross_out=False)
    p.apply_redactions(images=0,graphics=0,text=0)
    dest=fitz.open();q=dest.new_page(width=max(w,header.x0+190),height=h)
    q.show_pdf_page(fitz.Rect(0,0,w,h),source,0)
    # Titles and axes use the original coordinate system; data paths remain vector objects.
    title=f'{place}: '+('levels' if kind=='base' else 'contemporaneous changes' if kind=='sin' else 'earlier safety and later walking changes')
    q.insert_textbox(fitz.Rect(85,4,w-90,45),title,fontname='tiro',fontsize=20,align=1)
    for r,dr,t,what in todo:
        if what!='axis':continue
        if dr[0]>.5:
            q.insert_textbox(fitz.Rect(115,r.y0-1,w-110,r.y1+10),t,fontname='tiro',fontsize=20,align=1)
        else:
            # A rotated label occupies a wide unrotated textbox after rotation.
            q.insert_text((26,(h+fitz.get_text_length(t,fontname='tiro',fontsize=20))/2),t,fontname='tiro',fontsize=20,rotate=90)
    q.insert_textbox(fitz.Rect(header.x0,header.y0-3,w+200,header.y0+20), 'Two-year period' if kind=='base' else 'Change window' if kind=='sin' else 'Lagged pair',fontname='tiro',fontsize=14)
    base_labels=['2010/11','2012/13','2014/15','2016/17','2018/19']
    # The clipped legend needs only marker paths. Strip the original text from
    # its copy so PDF readers see only the revised labels, as in the R2 figures.
    legend = fitz.open(BASE/filename)
    stream, = legend[0].get_contents()
    legend.update_stream(stream, re.sub(rb'(?ms)^BT\n.*?^ET$', b'', legend.xref_stream(stream)))
    for j,(r,old) in enumerate(key):
        # Reuse the exact marker glyph from the original legend; no symbol inference.
        marker=fitz.Rect(r.x0-33,r.y0-1,r.x0-8,r.y1+1)
        q.show_pdf_page(marker,legend,0,clip=marker)
        label=base_labels[j] if kind=='base' else base_labels[j]+' -> '+base_labels[j+1] if kind=='sin' else f'Pair {j+1} (see timeline)'
        q.insert_textbox(fitz.Rect(r.x0,r.y0-1,w+200,r.y1+7),label,fontname='tiro',fontsize=13)
    legend.close()
    newtxt = q.get_text()
    if filename == 'sinpenn.pdf' and '−3x10−5' not in newtxt.splitlines():
        raise ValueError('Figure A2(a) needs a complete lower tick label')
    dest.save(OUT/filename,garbage=4,deflate=True)
    assert 'Demand Per Capita' not in newtxt, filename
    receipts.append({'file':filename,'action':'vector axis/title/calendar-key replacement; observations, fitted paths and units retained','new_axes':[x[2] for x in todo if x[3]=='axis']})
    dest.close();source.close()

schematic('litrevmodel.pdf',False)
schematic('discussionmodel.pdf',True)
timeline();coefficients()
for kind,names in [('base',['basepenn.pdf','baseksi.pdf','baseengland.pdf','baseus.pdf']),('sin',['sinpenn.pdf','sinksi.pdf','sinengland.pdf','sinus.pdf']),('nis',['nis2penn.pdf','nis2ksi.pdf','nis2england.pdf','nis2us.pdf'])]:
    for filename,place,outcome,walk in zip(names,['Pennsylvania','England (KSI)','England (fatalities)','US states and DC'],['KSI','KSI','Fatalities','Fatalities'],['Walk-to-work share','Walking share of all trips','Walking share of all trips','Walk-to-work share']):
        relabel(filename,kind,place,outcome,walk)
(ROOT/'figure_receipts.json').write_text(json.dumps(receipts,indent=2))
print('Revised',len(receipts),'vector figures without estimation')
