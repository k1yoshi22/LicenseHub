import io
from reportlab.pdfgen import canvas
from reportlab.graphics.barcode import qr
from reportlab.graphics.shapes import Drawing
from reportlab.graphics import renderPDF
from reportlab.lib.utils import simpleSplit

def make_pdf(cert,fp,status,url):
 b=io.BytesIO(); c=canvas.Canvas(b,pagesize=(595,842)); c.setTitle('LicenseHub certificate record');c.rect(35,35,525,772);c.setFont('Helvetica-Bold',25);c.drawCentredString(297,750,'LicenseHub');c.setFont('Helvetica-Bold',19);c.drawCentredString(297,705,'CERTIFICATE RECORD');c.setFont('Helvetica',11);c.drawCentredString(297,680,'Imported X.509 certificate — registry information');y=640
 for label,value in [('Subject',cert.subject.rfc4514_string()),('Issuer',cert.issuer.rfc4514_string()),('Serial',hex(cert.serial_number)),('Valid from',str(cert.not_valid_before_utc)),('Valid until',str(cert.not_valid_after_utc)),('Registry status',status),('SHA-256',fp)]:
  c.setFont('Helvetica-Bold',11);c.drawString(65,y,label);y-=17;c.setFont('Helvetica',10)
  for line in simpleSplit(value,'Helvetica',10,465)[:5]:c.drawString(65,y,line);y-=13
  y-=10
 q=qr.QrCodeWidget(url);x0,y0,x1,y1=q.getBounds();d=Drawing(100,100,transform=[100/(x1-x0),0,0,100/(y1-y0),0,0]);d.add(q);renderPDF.draw(d,c,247,105);c.setFont('Helvetica',9);c.drawCentredString(297,90,'Scan to view registry record');c.drawCentredString(297,65,'Not proof of public trust or a substitute for the X.509 certificate.');c.save();b.seek(0);return b
