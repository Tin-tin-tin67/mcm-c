"""Export trusted Markdown. Put <!-- page --> on its own line for a hard page break."""
import re,sys,subprocess
from PIL import Image
from pathlib import Path
import pypandoc,typst
from docx import Document
from docx.shared import Pt, Inches,RGBColor
from docx.oxml import OxmlElement as OX
from docx.oxml.ns import qn
from docx.enum.text import WD_ALIGN_PARAGRAPH
def polish(path,zh):
 d=Document(path);s=d.sections[0]
 s.page_width=Inches(8.5);s.page_height=Inches(11)
 s.left_margin=s.right_margin=Inches(.9);s.top_margin=s.bottom_margin=Inches(.82)
 for st in d.styles:
  if st.type==2:
   st.font.color.rgb=RGBColor.from_string('000000')
   continue
  if st.type!=1:continue
  st.font.name='Times New Roman'
  h=st.name.startswith('Heading')
  st.font.size=Pt(18 if st.name=='Heading 1' else 14 if h else (11 if zh else 12))
  st.font.color.rgb=RGBColor.from_string('000000')
  fonts=st.element.get_or_add_rPr().rFonts
  for key in list(fonts.attrib):
   if 'theme' in key.lower():del fonts.attrib[key]
  fonts.set(qn('w:eastAsia'),'SimHei' if h else 'SimSun')
  pf=st.paragraph_format;pf.line_spacing=1.0 if zh else 1.06;pf.space_after=Pt(4 if zh else 6);pf.space_before=Pt(5 if h else 0)
  pf.widow_control=True
 for tbl in d.tables:
  tbl.style=None
  pr=tbl._tbl.tblPr
  for old in pr.findall(qn('w:tblBorders')):pr.remove(old)
  borders=OX('w:tblBorders');pr.append(borders)
  def edge(root,key,width):
   line=OX('w:'+key);line.set(qn('w:val'),'single' if width else 'nil')
   line.set(qn('w:sz'),str(width));line.set(qn('w:color'),'000000');root.append(line)
  for side in ('top','left','bottom','right','insideH','insideV'):
   edge(borders,side,8 if side in ('top','bottom') else 0)
  from docx.enum.table import WD_TABLE_ALIGNMENT
  tbl.alignment=WD_TABLE_ALIGNMENT.CENTER
  for i,row in enumerate(tbl.rows):
   if not i:row._tr.get_or_add_trPr().append(OX('w:tblHeader'))
   for c in row.cells:
    cp=c._tc.get_or_add_tcPr()
    for node in list(cp):
     if node.tag in (qn('w:shd'),qn('w:tcBorders')):cp.remove(node)
    if not i:
     lines=OX('w:tcBorders');edge(lines,'bottom',4);cp.append(lines)
    for p in c.paragraphs:
     p.paragraph_format.space_after=Pt(2);p.paragraph_format.space_before=Pt(2)
     for r in p.runs:
      r.font.size=Pt(10.5)
      if not i:r.font.color.rgb=RGBColor.from_string('000000');r.bold=True
 for para in list(d.paragraphs)+[p for t in d.tables for row in t.rows for c in row.cells for p in c.paragraphs]:
  if zh:
   for run in para.runs:
    if (run.bold or para.style.name.startswith('Heading')) and re.search('[一-鿿]',run.text):
     run.font.name='Times New Roman'
     run._r.get_or_add_rPr().rFonts.set(qn('w:eastAsia'),'SimHei')
     run.bold=False
  if re.match(r'^(Table |表 )\d+',para.text):
   para.alignment=WD_ALIGN_PARAGRAPH.CENTER;para.paragraph_format.keep_with_next=True
   for run in para.runs:run.font.size=Pt(11)
 if d.paragraphs and d.paragraphs[0].style.name=='Heading 1' and any(p.text.strip() in ('Summary','摘要') for p in d.paragraphs[:3]):
  for p in d.paragraphs[:2]:p.alignment=WD_ALIGN_PARAGRAPH.CENTER
 for shape in d.inline_shapes:
  scale=Inches(6.2)/shape.width;shape.height=int(shape.height*scale);shape.width=Inches(6.2)
 for p in d.paragraphs:
  if p._p.xpath('.//w:br[@w:type="page"]'):
   p.paragraph_format.line_spacing=Pt(1);p.paragraph_format.space_after=Pt(0)
 p=s.footer.paragraphs[0];p.alignment=WD_ALIGN_PARAGRAPH.CENTER
 field=OX('w:fldSimple');field.set(qn('w:instr'),'PAGE');p._p.append(field)
 d.save(path)
def export(src,out):
 if src.suffix.lower()!='.md':raise ValueError('Expected Markdown')
 out.mkdir(exist_ok=True,parents=True)
 if any(out.iterdir()):raise FileExistsError('Choose a new or empty directory')
 text=src.read_text(encoding='utf-8-sig')
 zh=bool(re.search('[\u4e00-\u9fff]{3}',text))
 refs=re.findall(r'!\[[^\]]*\]\(([^)]+)\)',text)
 if text.count('![')!=len(refs):raise ValueError('Use inline image paths')
 for ref in set(refs):
  if not re.fullmatch(r'[\w.-]+\.(?:png|jpg|jpeg)',ref,re.I):raise ValueError('Local image filename required: '+ref)
  f=src.parent/ref
  if f.is_symlink() or f.resolve().parent!=src.parent:raise ValueError(ref)
  with Image.open(f) as im:
   rgba=im.convert('RGBA')
   white=Image.new('RGB',im.size,'white');white.paste(rgba,mask=rgba.getchannel('A'))
   white.convert('L').save(out/ref,dpi=(300,300),quality=98)
 parts=re.split(r'(?m)^[ \t]*<!-- page -->[ \t]*$',text)
 for fmt,ext,br in [('docx','docx',r'<w:p><w:r><w:br w:type="page"/></w:r></w:p>'),('latex','tex',r'\clearpage'),('typst','typ','#pagebreak()')]:
  target=out/(src.stem+'.'+ext)
  marker='\n\n~~~{='+('openxml' if fmt=='docx' else fmt)+'}\n'+br+'\n~~~\n\n'
  args=[pypandoc.get_pandoc_path(),'-s','-f','markdown+tex_math_dollars+raw_attribute','-t',fmt,'-V','geometry:margin=0.95in','-V','fontsize:12pt','-o',str(target)]
  if fmt=='latex':args+=['-V','mainfont=Times New Roman','-V','mathfont=Cambria Math']
  if fmt=='latex' and zh:args+=['-V','CJKmainfont=SimSun']
  subprocess.run(args,cwd=out,input=marker.join(parts).encode(),check=True)
  if fmt=='docx':polish(target,zh)
  if fmt=='latex':
   t=target.read_text(encoding='utf8').replace('−',r'\ensuremath{-}')
   t=t.replace(r'\begin{document}',r'\hypersetup{hidelinks}\setlength{\heavyrulewidth}{1pt}\setlength{\lightrulewidth}{0.5pt}'+'\n'+r'\begin{document}')
   if r'\toprule' not in t:t=t.replace(r'\setlength{\heavyrulewidth}{1pt}\setlength{\lightrulewidth}{0.5pt}','')
   t=re.sub(r'(?m)^(\\textbf\{(?:Table |表 )\d+\.?\}[^\n]*)$',lambda m:r'\par{\centering\small '+m[1]+r'\par}\nopagebreak',t)
   target.write_text(t,encoding='utf8')
 t=target.read_text(encoding='utf8')
 t=t.replace('margin: (x: 1.25in, y: 1.25in)','margin: (x: 0.94in, y: 0.94in)')
 style='''
#set page(paper:"us-letter", header:context {
 if counter(page).get().first()>1 {
  set text(size:10pt,fill:black,font:"Times New Roman")
  [REPORTLABEL #h(1fr) Page #counter(page).display("1") of #counter(page).final().first()]
  line(length:100%,stroke:0.5pt+black)
 }
},numbering:none)
#set text(font:("Times New Roman","TeX Gyre Termes","Liberation Serif","SimSun","Noto Serif CJK SC"),fill:black)
#set par(leading:0.62em,spacing:0.83em)
#show heading:it=>block(above:12pt,below:9pt)[#text(fill:black,weight:"bold",size:if it.level==1 {17pt} else {14pt})[#it.body]]
#show table: set text(size:11pt)
#set table(inset:5pt,stroke:none,fill:none)
#show link: set text(fill:black)
'''.replace('REPORTLABEL', 'MCM    /    C                                     '+src.stem.replace('_',' ').replace('#','').upper() if re.fullmatch('[A-Za-z0-9_-]+',src.stem) else 'MCM    /    C')
 t=re.sub(r'(?m)^(#strong\[(?:Table |表 )\d+\.?\][^\n]*)$',lambda m:'#align(center)[#text(size:11pt)['+m[1]+']]',t)
 if re.search(r'(?m)^#strong\[(Summary|摘要)\]$',t):
  t=re.sub(r'(?m)^= (.+)$',lambda m:'#align(center)[#text(size:18pt,weight:"bold")['+m[1]+']]',t,count=1)
  t=re.sub(r'(?m)^#strong\[(Summary|摘要)\]$',lambda m:'#align(center)[#strong['+m[1]+']]',t,count=1)
 # Pandoc 1.17's bundled writer emits one table.hline() below the table header.
 def rules(m):
  body=m[1].replace('table.hline(),','table.hline(stroke:0.5pt+black),',1)
  if 'table.header(' not in body or 'table.hline(stroke:' not in body:raise ValueError('Table needs a header row')
  return 'align(center)[#table('+body.replace('table.header(', 'table.hline(stroke:1pt+black),\n    table.header(',1)+'\n    table.hline(stroke:1pt+black),\n  )]'
 t,count=re.subn(r'align\(center\)\[#table\((.*?)\n  \)\]',rules,t,flags=re.S)
 if count!=t.count('table.header('):raise ValueError('Unsupported table structure')
 at=t.index('  block(below: 1em, width: 100%)')
 t=t[:at]+style.replace("\n#","\n")+t[at:]
 target.write_text(t,encoding='utf8')
 typst.compile(str(target),output=str(target.with_suffix('.pdf')),root=str(out))
if __name__=='__main__':export(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())
