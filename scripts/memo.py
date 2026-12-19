"""Render a one-page theatre memorandum from trusted local JSON.
python memo.py memo.json memo.png
"""
from pathlib import Path
import sys, json, math, typst
def backdrop():
 s=['<svg xmlns="http://www.w3.org/2000/svg" width="480" height="620" viewBox="0 0 480 620"><defs>']
 for id,a,b in [('night','#0b1835','#2d5268'),('silk','#101939','#395377'),('gold','#8e5527','#f6d398'),('paper','#fffcf3','#f8efdf')]:
  s.append(f'<linearGradient id="{id}" x2="{0 if id in ("night","paper") else 1}" y2="{1 if id in ("night","paper") else 0}"><stop stop-color="{a}"/><stop offset=".55" stop-color="{b}"/><stop offset="1" stop-color="{a}"/></linearGradient>')
 s.append('</defs><rect width="480" height="620" fill="url(#night)"/>')
 for flip in ('','translate(480 0) scale(-1 1)'):
  s.append('<g transform="'+flip+'">')
  for i in range(7):
   x=i*17
   s.append(f'<path d="M{x} 0 Q{x*.3} 100 {i*2} 396 L{i*3} 620 L{i*3+12} 620 Q{i*2} 265 {x+25} 0Z" fill="url(#silk)"/>')
  s.append('<path d="M0 0 V94 Q130 90 196 0" fill="#102544" stroke="#d6ab62" stroke-width="3"/>')
  for i in range(5):
   s.append(f'<path d="M0 {83-i*14} Q98 {84-i*13} {180-i*20} 0" fill="none" stroke="#344c70" stroke-width="3"/>')
  s.append('</g>')
 s.append('<path id="card" d="M17 115 Q36 115 36 92 H444 Q444 115 463 115 V575 Q443 575 443 594 H278 Q240 622 202 594 H37 Q37 575 17 575Z" fill="url(#paper)" stroke="#d2a557" stroke-width="3"/><path d="M23 121 Q42 121 42 99 H438 Q438 121 457 121 V569 Q437 569 437 588 H276 Q240 614 204 588 H43 Q43 569 23 569Z" fill="none" stroke="#ad7841" stroke-width=".9"/>')
 s.append('<rect x="76" y="29" width="328" height="71" rx="18" fill="#102644" stroke="#e3b76a" stroke-width="2"/><rect x="86" y="39" width="308" height="51" rx="11" fill="#173e53" stroke="#ad8454"/>')
 for x in range(94,393,10):
  for y in (34,95):s.append(f'<circle cx="{x}" cy="{y}" r="1.7" fill="#ffe0a1"/>')
 for x in (81,399):
  for y in range(45,89,10):s.append(f'<circle cx="{x}" cy="{y}" r="1.7" fill="#ffe0a1"/>')
 for x,y,r in [(240,17,9),(216,18,4),(264,18,4),(49,66,6),(431,66,6),(240,588,7),(219,588,3),(261,588,3)]:
  pts=' '.join(f'{x+math.sin(i*math.pi/4)*r*(.32 if i%2 else 1)},{y-math.cos(i*math.pi/4)*r*(.32 if i%2 else 1)}' for i in range(8))
  s.append(f'<polygon fill="#d9a758" points="{pts}"/>')
 return ''.join(s)+'</svg>'
def render(data,dest):
 if len(data['sections'])!=3:raise ValueError('Use three short sections')
 code=r'''
#set page(width:480pt,height:620pt,margin:(x:42pt,top:118pt,bottom:47pt),background:image(bytes(__SVG__),format:"svg",width:480pt))
#let m=json(bytes(__DATA__))
#set text(font:("Times New Roman","SimSun"),size:13.2pt,fill:rgb("192F43"))
#set par(leading:0.71em,spacing:5pt)
#place(top+center,dy:-60pt,text(size:24pt,weight:"bold",tracking:1pt,fill:rgb("FFE5B0"),m.title))
#grid(columns:(auto,1fr),column-gutter:13pt,row-gutter:4pt,..m.fields.map(pair=>(text(weight:"bold",fill:rgb("126866"),pair.at(0)),text(pair.at(1)))).flatten())
#v(3pt)
#line(length:100%,stroke:.9pt+rgb("b48349"))
#for (i,sect) in m.sections.enumerate(){
 v(10pt)
 block(above:6pt,below:8pt)[#text(weight:"bold",size:14pt,fill:rgb("136560"))[#sect.at(0)]]
 text(sect.at(1))
 parbreak()
}
#v(1fr)
#if "stats" in m {
 grid(columns:(1fr,1fr),gutter:9pt,..m.stats.map(item=>block(width:100%,fill:rgb("E6EEE8"),inset:8pt)[#align(center)[#text(size:20pt,weight:"bold",fill:rgb("136560"),item.at(0)) #linebreak() #text(size:12.5pt,item.at(1))]]))
}
#v(1fr)
#line(length:100%,stroke:.65pt+rgb("b48349"))
#align(center,text(weight:"bold",size:12.5pt,fill:rgb("91512D"),m.footer))
'''
 code=code.replace('__SVG__',json.dumps(backdrop())).replace('__DATA__',json.dumps(json.dumps(data,ensure_ascii=False),ensure_ascii=False))
 pages=typst.compile(code.encode(),format='png',ppi=300)
 if isinstance(pages,bytes):pages=[pages]
 if len(pages)!=1:raise ValueError('Memo overflow. Shorten text.')
 dest.write_bytes(pages[0])
if __name__=='__main__':render(json.loads(Path(sys.argv[1]).read_text(encoding='utf-8-sig')),Path(sys.argv[2]))
