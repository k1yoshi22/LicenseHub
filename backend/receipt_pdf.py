import io, os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from xml.sax.saxutils import escape

def make_receipt(order, lang='ru'):
    candidates=[('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),(r'C:\Windows\Fonts\arial.ttf',r'C:\Windows\Fonts\arialbd.ttf'),('/System/Library/Fonts/Supplemental/Arial.ttf','/System/Library/Fonts/Supplemental/Arial Bold.ttf')]
    fonts=next(((a,b) for a,b in candidates if Path(a).exists() and Path(b).exists()),None)
    regular,bold='Helvetica','Helvetica-Bold'
    if fonts:
        pdfmetrics.registerFont(TTFont('LHRegular',fonts[0]));pdfmetrics.registerFont(TTFont('LHBold',fonts[1]));regular,bold='LHRegular','LHBold'
    else: lang='en'
    labels={'ru':['Электронный чек','Подписка активирована','Номер заказа','Клиент','Тариф','Период','Дата оформления','Действует до','Способ оформления','Стоимость тарифа','месяц','год','Подтверждение подписки. Реальный платёж не проводился.','Банковская карта'], 'kk':['Электрондық чек','Жазылым белсенді','Тапсырыс нөмірі','Клиент','Тариф','Мерзім','Рәсімдеу күні','Жарамдылық мерзімі','Рәсімдеу тәсілі','Тариф құны','ай','жыл','Жазылым растамасы. Нақты төлем жүргізілген жоқ.','Банк картасы'], 'en':['Electronic receipt','Subscription activated','Order number','Customer','Plan','Period','Issued on','Valid until','Method','Plan price','month','year','Subscription confirmation only. No actual payment processed.','Bank card']}[lang if lang in ('ru','kk','en') else 'ru']
    def p(s,size=11,weight=False,color='#252D22'):
        return Paragraph(escape(str(s)),ParagraphStyle('x',fontName=bold if weight else regular,fontSize=size,leading=size*1.4,textColor=colors.HexColor(color),splitLongWords=True))
    def date(v):
        if not v:return '—'
        return datetime.fromisoformat(v).astimezone(timezone(timedelta(hours=5))).strftime('%d.%m.%Y %H:%M')+' (UTC+5)'
    buf=io.BytesIO(); doc=SimpleDocTemplate(buf,pagesize=(420,590),leftMargin=30,rightMargin=30,topMargin=28,bottomMargin=25,title='LicenseHub | Electronic receipt')
    story=[p('LicenseHub',23,True,'#566B43'),Spacer(1,12),p(labels[0],17,True),Spacer(1,7),p(labels[1],11,True,'#566B43'),Spacer(1,20)]
    values=['LH-%06d'%order['id'],order['email'],order['plan'],labels[11] if order['months']==12 else labels[10],date(order['paid']),date(order['expires']),order['brand'] if order['brand'] in ('Visa','Mastercard') else labels[13]]
    rows=[[p(k,10,False,'#596451'),p(v,10,True)] for k,v in zip(labels[2:9],values)]
    table=Table(rows,colWidths=[135,225]);table.setStyle(TableStyle([('VALIGN',(0,0),(-1,-1),'TOP'),('BOTTOMPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),8),('LINEBELOW',(0,0),(-1,-1),.35,colors.HexColor('#D1D8C9'))]));story.extend([table,Spacer(1,16)])
    total=Table([[p(labels[9],12,True,'#FFFFFF'),p(f"{order['amount']:,}".replace(',',' ')+' KZT',19,True,'#FFFFFF')]],colWidths=[135,225]);total.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,-1),colors.HexColor('#566B43')),('VALIGN',(0,0),(-1,-1),'MIDDLE'),('TOPPADDING',(0,0),(-1,-1),12),('BOTTOMPADDING',(0,0),(-1,-1),12)]));story.extend([total,Spacer(1,8),p(labels[12],9,False,'#596451')]);doc.build(story);buf.seek(0);return buf
