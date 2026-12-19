"""Export trusted Markdown. Put <!-- page --> on its own line for a hard page break."""
import re,sys,subprocess,shutil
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
  if st.type!=1:continue
  st.font.name='Times New Roman'
  h=st.name.startswith('Heading')
  st.font.size=Pt(18 if st.name=='Heading 1' else 14 if h else (11 if zh else 12))
  st.font.color.rgb=RGBColor.from_string('163B53' if h else '172836')
  fonts=st.element.get_or_add_rPr().rFonts
  for key in list(fonts.attrib):
   if 'theme' in key.lower():del fonts.attrib[key]
  fonts.set(qn('w:eastAsia'),'Microsoft YaHei')
  pf=st.paragraph_format;pf.line_spacing=1.0 if zh else 1.06;pf.space_after=Pt(4 if zh else 6);pf.space_before=Pt(5 if h else 0)
  pf.widow_control=True
 for tbl in d.tables:
  if 'Table Grid' in d.styles:tbl.style='Table Grid'
  for i,row in enumerate(tbl.rows):
   if not i:row._tr.get_or_add_trPr().append(OX('w:tblHeader'))
   for c in row.cells:
    sh=OX('w:shd');sh.set(qn('w:fill'),'164462' if not i else 'EEF5F7' if i%2 else 'FFFFFF');c._tc.get_or_add_tcPr().append(sh)
    for p in c.paragraphs:
     p.paragraph_format.space_after=Pt(2);p.paragraph_format.space_before=Pt(2)
     for r in p.runs:
      r.font.size=Pt(10.5)
      if not i:r.font.color.rgb=RGBColor.from_string('FFFFFF');r.bold=True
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
  shutil.copyfile(f,out/ref)
 parts=re.split(r'(?m)^[ \t]*<!-- page -->[ \t]*$',text)
 for fmt,ext,br in [('docx','docx',r'<w:p><w:r><w:br w:type="page"/></w:r></w:p>'),('latex','tex',r'\clearpage'),('typst','typ','#pagebreak()')]:
  target=out/(src.stem+'.'+ext)
  marker='\n\n~~~{='+('openxml' if fmt=='docx' else fmt)+'}\n'+br+'\n~~~\n\n'
  args=[pypandoc.get_pandoc_path(),'-s','-f','markdown+tex_math_dollars+raw_attribute','-t',fmt,'-V','geometry:margin=0.95in','-V','fontsize:12pt','-o',str(target)]
  if fmt=='latex' and zh:args+=['-V','CJKmainfont=Microsoft YaHei']
  subprocess.run(args,cwd=out,input=marker.join(parts).encode(),check=True)
  if fmt=='docx':polish(target,zh)
  if fmt=='latex':
   t=target.read_text(encoding='utf8').replace('−',r'\ensuremath{-}')
   target.write_text(t,encoding='utf8')
 t=target.read_text(encoding='utf8')
 t=t.replace('margin: (x: 1.25in, y: 1.25in)','margin: (x: 0.94in, y: 0.94in)').replace('justify: true','justify: false')
 style='''
#set page(paper:"us-letter", header:context {
 if counter(page).get().first()>1 {
  set text(size:9pt,fill:rgb("426579"),font:"Arial")
  [REPORTLABEL #h(1fr) #counter(page).display("01")]
  line(length:100%,stroke:0.5pt+rgb("9ebac3"))
 }
},numbering:none)
#set text(font:("Times New Roman","Microsoft YaHei","SimSun"),fill:rgb("152d40"))
#set par(leading:0.67em,spacing:0.93em)
#show heading:it=>block(above:12pt,below:9pt)[#text(fill:rgb("123d59"),weight:"bold",size:if it.level==1 {19pt} else {14pt})[#it.body]]
#show table: set text(size:11pt)
#set table(inset:5.5pt,fill:(_,y)=>if y==0 {rgb("d9e9ef")} else if calc.even(y) {rgb("f1f6f8")})
#show link: set text(fill:rgb("076864"))
'''.replace('REPORTLABEL', 'MCM    /    C                                     '+src.stem.replace('_',' ').replace('#','').upper() if re.fullmatch('[A-Za-z0-9_-]+',src.stem) else 'MCM    /    C')
 at=t.index('  block(below: 1em, width: 100%)')
 t=t[:at]+style.replace("\n#","\n")+t[at:]
 target.write_text(t,encoding='utf8')
 typst.compile(str(target),output=str(target.with_suffix('.pdf')),root=str(out))
if __name__=='__main__':export(Path(sys.argv[1]).resolve(),Path(sys.argv[2]).resolve())




