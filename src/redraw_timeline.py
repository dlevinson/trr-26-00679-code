from pathlib import Path
from archive_paths import work_root
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor,black
p=work_root()/'figures'/'FINALSUMMARY.pdf'
p.parent.mkdir(exist_ok=True)
c=canvas.Canvas(str(p),pagesize=(1000,650));c.setTitle('Nominal analysis windows and source aggregation')
def text(x,y,s,size=17,bold=False,align='left'):
 c.setFillColor(black);c.setFont('Times-Bold' if bold else 'Times-Roman',size)
 (c.drawCentredString if align=='center' else c.drawString)(x,y,s)
def arrow(x1,y,x2):
 c.setStrokeColor(black);c.setLineWidth(1.2);c.line(x1,y,x2,y);c.line(x2-8,y+4,x2,y);c.line(x2-8,y-4,x2,y)
x=[170,345,520,695,870]
text(500,613,'Five nominal two-year analysis observations',24,True,'center')
for z,(xx,s) in enumerate(zip(x,['2010/11','2012/13','2014/15','2016/17','2018/19']),1):
 c.setFillColor(black);c.circle(xx,555,5,fill=1);text(xx,577,s,18,True,'center');text(xx,530,f'z = {z}',15,False,'center')
c.line(170,555,870,555);text(35,555,'Levels',18,True)
text(35,473,'Changes',18,True)
for k in range(4):
 c.setFillColor(HexColor('#e9eef2'));c.rect(x[k]+5,455,165,37,fill=1,stroke=0);text((x[k]+x[k+1])/2,467,f'Change {k+1}',17,False,'center')
text(500,428,'Each change = later analysis observation minus earlier analysis observation',17,False,'center')
text(35,382,'Test 1',18,True);text(175,382,'Five pooled levels per unit',18)
text(35,345,'Test 2',18,True);text(175,345,'Four contemporaneous change pairs per unit',18)
text(35,305,'Test 3A',18,True);text(175,305,'Two primary lagged pairs per unit',18)
text(175,274,'Earlier casualty-rate change',16,True);text(610,274,'Later walking-share change',16,True)
for y,a,b in [(241,'2010/11 -> 2012/13','2014/15 -> 2016/17'),(207,'2012/13 -> 2014/15','2016/17 -> 2018/19')]:
 text(175,y,a,18);arrow(470,y+4,580);text(610,y,b,18)
text(500,166,'Two periods = four calendar years between corresponding endpoints',18,True,'center')
text(35,124,'Test 3B',18,True);text(175,124,'Conditional prediction: two pairs per unit for both selected lags',18)
text(500,86,'Shorter-lag bivariate comparison: three pairs per unit; changes share an endpoint',16,False,'center')
text(500,49,'England walking: label 2010/11 averages NTS windows 2009/10 and 2010/11;',16,False,'center')
text(500,26,'successive nominal observations share one underlying NTS survey year.',16,False,'center')
c.save();print(p)
