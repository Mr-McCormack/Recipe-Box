import json, re, sys, os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, ListFlowable, ListItem, KeepTogether
from reportlab.graphics.shapes import Drawing, Rect
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import inch
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping

FD="/usr/share/fonts/truetype/google-fonts/ofl/"
for n,f in [("Fira",FD+"firasans/FiraSans-Regular.ttf"),("Fira-B",FD+"firasans/FiraSans-Bold.ttf"),("Fira-I",FD+"firasans/FiraSans-Italic.ttf"),("Fira-BI",FD+"firasans/FiraSans-BoldItalic.ttf"),("Crimson-B",FD+"crimsontext/CrimsonText-Bold.ttf")]:
    pdfmetrics.registerFont(TTFont(n,f))
addMapping("Fira",0,0,"Fira"); addMapping("Fira",1,0,"Fira-B"); addMapping("Fira",0,1,"Fira-I"); addMapping("Fira",1,1,"Fira-BI")

GREY=colors.HexColor('#9a9a9a'); TAN=colors.HexColor('#f4f1ea'); INK=colors.HexColor('#222222')
OUT=sys.argv[1] if len(sys.argv)>1 else "site/pdf"
os.makedirs(OUT,exist_ok=True)
R=json.load(open("recipes.json"))
esc=lambda s:s.replace("&","&amp;").replace("<","&lt;")

def box():
    d=Drawing(10,10); d.add(Rect(0,0,10,10,strokeColor=colors.HexColor('#555555'),fillColor=None,strokeWidth=0.9)); return d

def meta(r):
    return " · ".join(x for x in [r["source"],r["yield"],r["time"]] if x)

def full(r):
    fn=f"{OUT}/{r['id']}.pdf"
    def footer(c,d):
        c.saveState(); c.setFont("Fira",7.5); c.setFillColor(GREY)
        if r["url"]: c.drawString(0.9*inch,0.45*inch,r["url"][:110])
        c.drawRightString(letter[0]-0.9*inch,0.45*inch,f"Page {d.page}"); c.restoreState()
    doc=SimpleDocTemplate(fn,pagesize=letter,leftMargin=0.9*inch,rightMargin=0.9*inch,topMargin=0.7*inch,bottomMargin=0.75*inch,title=r["title"],author=r["source"])
    T=ParagraphStyle('t',fontName='Crimson-B',fontSize=28,leading=31,spaceAfter=3,textColor=INK)
    S=ParagraphStyle('s',fontName='Fira-I',fontSize=9.5,leading=12,textColor=colors.HexColor('#777777'),spaceAfter=8)
    H=ParagraphStyle('h',fontName='Crimson-B',fontSize=17,leading=20,spaceBefore=8,spaceAfter=5,textColor=INK)
    SH=ParagraphStyle('sh',fontName='Fira-B',fontSize=9,leading=11,spaceBefore=5,spaceAfter=2,textColor=colors.HexColor('#8a6d3b'))
    B=ParagraphStyle('b',fontName='Fira',fontSize=11,leading=14.5,textColor=INK)
    N=ParagraphStyle('n',parent=B,fontSize=10,leading=13.5)
    st=[Paragraph(esc(r["title"]),T),Paragraph(esc(meta(r)),S)]
    ingf=[Paragraph("Ingredients",H)]
    for g,items in r["ingredients"]:
        if g: ingf.append(Paragraph(esc(g).upper(),SH))
        ingf.append(Table([[box(),Paragraph(esc(i),B)] for i in items],colWidths=[0.28*inch,None],
            style=TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(0,-1),4.5),('TOPPADDING',(1,0),(1,-1),1),('BOTTOMPADDING',(0,0),(-1,-1),3),('LEFTPADDING',(0,0),(0,-1),0),('LEFTPADDING',(1,0),(1,-1),3)])))
    img=os.path.join(OUT,"..","img",r["id"]+".jpg")
    if os.path.exists(img):
        from reportlab.platypus import Image as RLImage
        from PIL import Image as PILImage
        iw,ih=PILImage.open(img).size; w=2.6*inch
        pic=RLImage(img,width=w,height=w*ih/iw)
        st.append(Table([[ingf,pic]],colWidths=[None,w+0.2*inch],style=TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),0),('RIGHTPADDING',(0,0),(-1,-1),0),('TOPPADDING',(1,0),(1,0),14),('ALIGN',(1,0),(1,0),'RIGHT')])))
    else:
        st+=ingf
    st.append(Paragraph("Instructions",H))
    k=0
    for g,steps in r["steps"]:
        if g: st.append(Paragraph(esc(g).upper(),SH))
        st.append(ListFlowable([ListItem(Paragraph(esc(s),B),value=k+i+1,spaceAfter=5) for i,s in enumerate(steps)],bulletType='1',start=k+1,bulletFontName='Fira-B',bulletFontSize=10.5,leftIndent=18))
        k+=len(steps)
    notes=r["notes"]+([r["chart"]["post"]] if r["chart"].get("post") and r["chart"]["post"] not in " ".join(r["notes"]) else [])
    if notes:
        txt="<b>Notes</b><br/>"+"<br/>".join("• "+esc(n) for n in notes)
        st+= [Spacer(1,8),Table([[Paragraph(txt,N)]],colWidths=[None],style=TableStyle([('LINEBEFORE',(0,0),(0,0),3,colors.HexColor('#c9a25a')),('BACKGROUND',(0,0),(-1,-1),colors.HexColor('#faf6ee')),('LEFTPADDING',(0,0),(-1,-1),10),('TOPPADDING',(0,0),(-1,-1),7),('BOTTOMPADDING',(0,0),(-1,-1),8)]))]
    doc.build(st,onFirstPage=footer,onLaterPages=footer)
    return fn

def plain(h): return re.sub(r"<[^>]+>","",h).replace("&amp;","&")

def chart_table(c, W, fs, pad, ingw):
    I=ParagraphStyle('i',fontName='Fira',fontSize=fs,leading=fs*1.2,textColor=INK)
    O=ParagraphStyle('o',parent=I,alignment=1)
    rows=c["rows"]; ops=c["ops"]; n=len(rows); ncol=max(o[4] for o in ops)
    first=[min(o[3] for o in ops if o[1]<=rr<=o[2]) for rr in range(n)]
    from reportlab.pdfbase.pdfmetrics import stringWidth
    def longest(h):
        ws=re.split(r"\s+",plain(h))
        return max(stringWidth(w,'Fira-B',fs) for w in ws if w)+5
    minw=[0.0]*(ncol+1); wts=[0.0]*(ncol+1)
    for t,r0,r1,c0,c1 in ops:
        span=c1-c0+1; L=stringWidth(plain(t),'Fira',fs)
        rowsN=r1-r0+1
        for cc in range(c0,c1+1):
            minw[cc]=max(minw[cc],longest(t)/span)
            wts[cc]=max(wts[cc],(L/span)/max(1,rowsN**0.5))
    rest=W-ingw
    base=sum(minw[1:])
    if base>rest: raise ValueError('columns too narrow')
    else:
        extra=rest-base; tw=sum(wts[1:]) or 1
        cw=[minw[i]+extra*wts[i]/tw for i in range(1,ncol+1)]
    data=[[Paragraph(rows[rr],I)]+[""]*ncol for rr in range(n)]
    s=[('GRID',(0,0),(-1,-1),0.5,GREY),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('TOPPADDING',(0,0),(-1,-1),pad),('BOTTOMPADDING',(0,0),(-1,-1),pad+1),('LEFTPADDING',(0,0),(-1,-1),3),('RIGHTPADDING',(0,0),(-1,-1),3)]
    for t,r0,r1,c0,c1 in ops:
        data[r0][c0]=Paragraph(t,O)
        if r1>r0 or c1>c0: s.append(('SPAN',(c0,r0),(c1,r1)))
    for rr in range(n):
        if first[rr]>1: s.append(('SPAN',(0,rr),(first[rr]-1,rr)))
        s.append(('BACKGROUND',(0,rr),(first[rr]-1,rr),TAN))
    return Table(data,colWidths=[ingw]+cw,style=TableStyle(s))

def card(r):
    fn=f"{OUT}/{r['id']}-card-4x6.pdf"
    PW,PH=6*inch,4*inch; m=0.2*inch; W=PW-2*m; H=PH-0.16*inch-0.12*inch
    c=r["chart"]
    import io
    from pypdf import PdfReader
    def build(fs,pad,target,ingw):
        T2=ParagraphStyle('t2',fontName='Crimson-B',fontSize=min(19,fs*2.2),leading=min(19,fs*2.2)*1.12)
        S2=ParagraphStyle('s2',fontName='Fira-I',fontSize=max(5.6,fs*0.78),leading=max(5.6,fs*0.78)*1.25,textColor=colors.HexColor('#777777'),spaceAfter=3)
        P2=ParagraphStyle('p2',fontName='Fira',fontSize=fs*0.92,leading=fs*1.12,textColor=INK)
        parts=[Paragraph(esc(r["title"]),T2),Paragraph(esc(meta(r)),S2)]
        if c.get("pre"): parts+=[Paragraph("<b>First:</b> "+c["pre"],P2),Spacer(1,3)]
        parts.append(chart_table(c,W,fs,pad,ingw))
        if c.get("post"): parts+=[Spacer(1,3),Paragraph("<b>Tip:</b> "+esc(c["post"]),P2)]
        doc=SimpleDocTemplate(target,pagesize=(PW,PH),leftMargin=m,rightMargin=m,topMargin=0.16*inch,bottomMargin=0.12*inch,title=r["title"])
        doc.build(parts)
    ok=False
    for fs in [9.5,9,8.5,8,7.6,7.2,6.9,6.6,6.3,6.0,5.7]:
        for pad in [max(2,fs*0.75),max(1.5,fs*0.4)]:
            for ingw in [x*inch*(fs/8) for x in (1.5,1.75,2.0,1.3,2.3,1.1)]:
                b=io.BytesIO()
                try: build(fs,pad,b,ingw)
                except Exception: continue
                if len(PdfReader(io.BytesIO(b.getvalue())).pages)==1: ok=True; break
            if ok: break
        if ok: break
    build(fs,pad,fn,ingw)
    return fn, fs, ok

if __name__=="__main__":
    for r in R:
        full(r); fn,fs,ok=card(r)
        print(f"{r['id']:32s} card font {fs}{'' if ok else '  !! OVERFLOW'}")
