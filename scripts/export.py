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
from docx.enum.text import WD_TAB_ALIGNMENT as TAB, WD_TAB_LEADER as LEADER
import json,os
TEAM=os.environ.get('MCM_TEAM','0000000')
if not re.fullmatch('[0-9]{7}',TEAM):raise ValueError('MCM_TEAM requires 7 digits')
def outline(parts):
 items=[]
 for n,part in enumerate(parts,1):
  if n==1:continue
  for m in re.finditer(r'(?m)^(#{1,2}) +([^\n]+)|^<!-- entry: (.+?) -->',part):
   h=' '.join((m[2] or m[3]).split())
   if h.endswith(('?', '？')):raise ValueError('Use a descriptive heading: '+h)
   items.append((len(m[1] or '#'),h,n))
 return items
def prepared(parts,fmt,zh):
 title='目录' if zh else 'Contents'
 def raw(s):return '\n\n~~~{='+fmt+'}\n'+s+'\n~~~\n\n'
 rows=outline(parts);toc=[]
 if fmt=='typst':
  toc=['#align(center,text(size:17pt,weight:"bold",'+json.dumps(title,ensure_ascii=False)+'))','#v(12pt)']
  for level,h,n in rows:
   word=json.dumps(h,ensure_ascii=False)
   toc.append(f'#block(width:100%,above:0pt,below:{10 if level==1 else 7}pt)[#grid(columns:(auto,1fr,auto),gutter:6pt,[#h({0 if level==1 else 18}pt)#text(weight:"{"bold" if level==1 else "regular"}",{word})],repeat[.],context str(counter(page).at(<mcmp{n}>).first()))]')
  toc=raw('\n'.join(toc))
 elif fmt=='latex':
  toc=[r'\begin{center}\Large\bfseries '+title+r'\end{center}']
  for level,h,n in rows:
   h=re.sub(r'([%&#_$])',r'\\\1',h)
   toc.append(r'\noindent '+(r'\textbf{'+h+'}' if level==1 else r'\hspace*{1.5em}'+h)+r'\dotfill\pageref{mcmp'+str(n)+r'}\par')
  toc=raw('\\begingroup\\setlength{\\parskip}{2pt}\n'+'\n'.join(toc)+'\n\\endgroup')
 else:
  toc='\n\n'.join(['MCMTITLE']+[f'MCMROW{i}' for i in range(len(rows))])
 result=[]
 for n,p in enumerate(parts,1):
  p=p.replace('<!-- contents -->',toc)
  p=re.sub('<!-- entry: .+? -->','',p)
  if fmt=='typst' and rows:p=raw(f'#metadata({n}) <mcmp{n}>')+p
  if fmt=='latex':p=raw(r'\phantomsection\label{mcmp'+str(n)+'}')+p
  result.append(p)
 return result
def worddetails(d,s,zh,rows):
 hdr=s.header.paragraphs[0];hdr.style=d.styles['Normal']
 hdr.paragraph_format.tab_stops.add_tab_stop(Inches(6.7),TAB.RIGHT)
 hdr.add_run('Team # '+TEAM+'\tPage ')
 for name in ('PAGE','NUMPAGES'):
  if name=='NUMPAGES':hdr.add_run(' of ')
  field=OX('w:fldSimple');field.set(qn('w:instr'),name);hdr._p.append(field)
 b=OX('w:pBdr');line=OX('w:bottom');line.set(qn('w:val'),'single');line.set(qn('w:sz'),'4');b.append(line);hdr._p.get_or_add_pPr().append(b)
 num=0
 for p in d.paragraphs:
  pf=p.paragraph_format
  if p.text=='MCMTITLE':
   p.text='目录' if zh else 'Contents';p.alignment=WD_ALIGN_PARAGRAPH.CENTER;p.runs[0].bold=not zh;p.runs[0].font.size=Pt(17)
  elif re.fullmatch(r'MCMROW\d+',p.text):
   level,text,page=rows[int(p.text[6:])]
   p.text=text+'\t'+str(page);p.runs[0].bold=level==1 and not zh
   if zh and level==1:
    p.runs[0].font.name="Times New Roman";p.runs[0]._r.get_or_add_rPr().rFonts.set(qn("w:eastAsia"),"SimHei")
   pf.tab_stops.add_tab_stop(Inches(6.65),TAB.RIGHT,LEADER.DOTS)
   pf.left_indent=Pt(17 if level==2 else 0);pf.space_after=Pt(3 if level==1 else 1);pf.line_spacing=Pt(15)
  if p._p.xpath('.//w:drawing'):
   p.alignment=WD_ALIGN_PARAGRAPH.CENTER
  for para in p._p.xpath('./m:oMathPara'):
   num+=1;math=para.xpath('./*[local-name()="oMath"]')[0]
   p._p.remove(para);p.alignment=WD_ALIGN_PARAGRAPH.LEFT
   pf.tab_stops.add_tab_stop(Inches(3.35),TAB.CENTER);pf.tab_stops.add_tab_stop(Inches(6.65),TAB.RIGHT)
   p.add_run('\t');p._p.append(math);p.add_run(f'\t({num})')

def polish(path,zh,rows):
 d=Document(path);s=d.sections[0]
 s.page_width=Inches(8.5);s.page_height=Inches(11)
 s.left_margin=s.right_margin=Inches(.9);s.top_margin=Inches(.95);s.bottom_margin=Inches(.75)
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
      r.font.size=Pt(12)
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
   for run in para.runs:run.font.size=Pt(12)
 if d.paragraphs and d.paragraphs[0].style.name=='Heading 1' and any(p.text.strip() in ('Summary','摘要') for p in d.paragraphs[:3]):
  for p in d.paragraphs[:2]:p.alignment=WD_ALIGN_PARAGRAPH.CENTER
 for shape in d.inline_shapes:
  scale=Inches(6.2)/shape.width;shape.height=int(shape.height*scale);shape.width=Inches(6.2)
 for p in d.paragraphs:
  if p._p.xpath('.//w:br[@w:type="page"]'):
   p.paragraph_format.line_spacing=Pt(1);p.paragraph_format.space_after=Pt(0)
 worddetails(d,s,zh,rows)
 d.save(path)
def export(src,out):
 if src.suffix.lower()!='.md':raise ValueError('Expected Markdown')
 out.mkdir(exist_ok=True,parents=True)
 if any(out.iterdir()):raise FileExistsError('Choose a new or empty directory')
 text=src.read_text(encoding='utf-8-sig').replace('{{TEAM}}',TEAM)
 if re.search(r'(?m)^#+ [^\n]+[?？]\s*$',text):raise ValueError('Use descriptive headings')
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
   white.save(out/ref,dpi=(300,300),quality=98)
 parts=re.split(r'(?m)^[ \t]*<!-- page -->[ \t]*$',text)
 for fmt,ext,br in [('docx','docx',r'<w:p><w:r><w:br w:type="page"/></w:r></w:p>'),('latex','tex',r'\clearpage'),('typst','typ','#pagebreak()')]:
  target=out/(src.stem+'.'+ext)
  marker='\n\n~~~{='+('openxml' if fmt=='docx' else fmt)+'}\n'+br+'\n~~~\n\n'
  args=[pypandoc.get_pandoc_path(),'-s','-f','markdown+tex_math_dollars+raw_attribute','-t',fmt,'-V','geometry:margin=0.95in','-V','fontsize:12pt','-o',str(target)]
  if fmt=='latex':args+=['-V','mainfont=Times New Roman','-V','mathfont=Cambria Math']
  if fmt=='latex' and zh:args+=['-V','CJKmainfont=SimSun']
  subprocess.run(args,cwd=out,input=marker.join(prepared(parts,fmt,zh)).encode(),check=True)
  if fmt=='docx':polish(target,zh,outline(parts))
  if fmt=='latex':
   t=target.read_text(encoding='utf8').replace('−',r'\ensuremath{-}')
   t=t.replace(r'\begin{document}',r'\hypersetup{hidelinks}\setlength{\heavyrulewidth}{1pt}\setlength{\lightrulewidth}{0.5pt}'+'\n'+r'\begin{document}')
   if r'\toprule' not in t:t=t.replace(r'\setlength{\heavyrulewidth}{1pt}\setlength{\lightrulewidth}{0.5pt}','')
   t=re.sub(r'(?m)^(\\textbf\{(?:Table |表 )\d+\.?\}[^\n]*)$',lambda m:r'\par{\centering\small '+m[1]+r'\par}\nopagebreak',t)
   t=re.sub(r'(?ms)^\\\[(.*?)\\\]',lambda m:r'\begin{equation}'+m[1]+r'\end{equation}',t)
   header=r'\usepackage{fancyhdr,lastpage}\pagestyle{fancy}\fancyhf{}\fancyhead[L]{Team \# '+TEAM+r'}\fancyhead[R]{Page \thepage\ of \pageref{LastPage}}\setlength{\headheight}{16pt}'
   t=t.replace(r'\begin{document}',header+'\n'+r'\begin{document}')
   target.write_text(t,encoding='utf8')
 t=target.read_text(encoding='utf8')
 t=t.replace('margin: (x: 1.25in, y: 1.25in)','margin: (x: 0.94in, y: 0.94in)')
 style='''
#set page(paper:"us-letter", header:context {
 {
  set text(size:12pt,fill:black,font:"Times New Roman")
  [TEAMID #h(1fr) Page #counter(page).display("1") of #counter(page).final().first()]
  line(length:100%,stroke:0.5pt+black)
 }
},numbering:none)
#set text(font:("Times New Roman","TeX Gyre Termes","Liberation Serif","SimSun","Noto Serif CJK SC"),fill:black)
#set math.equation(numbering:"(1)",number-align:end)
#set par(leading:0.58em,spacing:0.78em)
#show heading:it=>block(above:12pt,below:9pt)[#text(fill:black,weight:"bold",size:if it.level==1 {17pt} else {14pt})[#it.body]]
#show table: set text(size:12pt)
#set table(inset:4pt,stroke:none,fill:none)
#show link: set text(fill:black)
'''.replace('TEAMID',r'Team \# '+TEAM)
 t=re.sub(r'(?m)^(#strong\[(?:Table |表 )\d+\.?\][^\n]*)$',lambda m:'#align(center)[#text(size:12pt)['+m[1]+']]',t)
 if re.search(r'(?m)^#strong\[(Summary|摘要)\]$',t):
  t=re.sub(r'(?m)^= (.+)$',lambda m:'#align(center)[#text(size:18pt,weight:"bold")['+m[1]+']]',t,count=1)
  t=re.sub(r'(?m)^#strong\[(Summary|摘要)\]$',lambda m:'#align(center)[#strong['+m[1]+']]',t,count=1)
 # Pandoc bundled with pypandoc_binary 1.17's bundled writer emits one table.hline() below the table header.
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
