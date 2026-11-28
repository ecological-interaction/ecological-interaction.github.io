#!/usr/bin/env python3
"""Deterministic SVGs from the declared annotated-Mermaid subset; no dependencies."""
from pathlib import Path
import hashlib,html,json,re,textwrap
R=Path(__file__).resolve().parent
ASSETS=R.parents[1]/'docs/assets/landing'
T=json.loads((R/'diagram-theme.json').read_text())
E=html.escape

def source(name):
 text=(R/(name+'.mmd')).read_text()
 labels=dict(re.findall(r'^\s*(\w+)(?:\[|\(\()"([^"\n]+)"(?:\]|\)\))',text,re.M))
 return text,labels

class SVG:
 def __init__(self,name,width,height,mobile):
  self.text,self.labels=source(name);self.width=width;self.mobile=mobile;prefix=name+('-mobile' if mobile else '-desktop')
  title=re.search(r'^%% @title (.+)$',self.text,re.M)[1];desc=re.search(r'^%% @description (.+)$',self.text,re.M)[1]
  self.out=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" class="ei-story-diagram ei-story-{ "mobile" if mobile else "desktop" }" role="img" aria-labelledby="{prefix}-title {prefix}-desc">',f'<title id="{prefix}-title">{E(title)}</title><desc id="{prefix}-desc">{E(desc)}</desc>',f'<!-- Source SHA-256: {hashlib.sha256(self.text.encode()).hexdigest()} -->',f'<defs><marker id="{prefix}-arrow" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0 0 L10 5 L0 10z" fill="var(--story-edge,{T["edge"]})"/></marker></defs>',f'<g font-family="{E(T["font"])}">']
  self.marker=prefix+'-arrow'
 def rect(self,x,y,w,h,colour,rx=12):self.out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="var(--story-{colour},{T[colour]})" stroke="var(--story-edge,{T["edge"]})" stroke-width="1.3"/>')
 def text_at(self,x,y,text,size=22,weight=400,muted=False,anchor='middle'):
  colour='muted' if muted else 'ink'
  self.out.append(f'<text x="{x}" y="{y}" text-anchor="{anchor}" font-size="{size}" font-weight="{weight}" fill="var(--story-{colour},{T[colour]})">{E(text)}</text>')
 def path(self,d,dash=False,arrow=True):self.out.append(f'<path d="{d}" fill="none" stroke="var(--story-edge,{T["edge"]})" stroke-width="1.7"'+(' stroke-dasharray="7 5"' if dash else '')+(f' marker-end="url(#{self.marker})"' if arrow else '')+'/>')
 def finish(self):return '\n'.join(self.out+['</g></svg>'])+'\n'

def regional(mobile):
 s=SVG('regional-nodes',640 if mobile else 1080,1070 if mobile else 670,mobile);l=s.labels
 if not mobile:
  s.rect(100,16,880,195,'blue');s.text_at(540,54,l['SYSTEM'].split('<br/>')[0],28,550);s.text_at(540,84,l['SYSTEM'].split('<br/>')[1],20,muted=True)
  for i,k in enumerate(['UNDERSTANDING','INFORMATION','ANALYSIS','SYNTHESIS','INTELLIGENCE','GENERATION']):
   x=123+(i%3)*282;y=103+(i//3)*48;s.rect(x,y,268,38,['blue','green','amber','lavender','teal','warm'][i],7);s.text_at(x+134,y+25,l[k],19,500)
  s.path('M540 211 V226');s.text_at(540,254,l['NODES'].split('<br/>')[0],24,550);s.text_at(540,280,l['NODES'].split('<br/>')[1],18,muted=True)
  for i,k in enumerate(['A','B','C']):
   x=100+i*310;cx=x+130;s.path(f'M540 294 H{cx} V304');s.rect(x,316,260,108,'green');s.text_at(cx,356,l[k].split('<br/>')[0],26,550);s.text_at(cx,391,l[k].split('<br/>')[1],17,muted=True);s.path(f'M{cx} 424 V484')
  s.rect(100,498,880,136,'lavender');s.text_at(540,539,l['ATLAS'].split('<br/>')[0],28,550);s.text_at(540,574,l['ATLAS'].split('<br/>')[1],22,muted=True);s.text_at(540,604,l['ATLAS'].split('<br/>')[2],22,muted=True)
  s.path('M980 565 H1033 V112 H990',dash=True);s.out.append(f'<text x="1060" y="350" text-anchor="middle" transform="rotate(-90 1060 350)" font-size="18" fill="var(--story-muted,{T["muted"]})">{E(l["FEEDBACK"])}</text>')
 else:
  s.rect(70,16,500,245,'blue');s.text_at(320,54,l['SYSTEM'].split('<br/>')[0],29,550);s.text_at(320,85,l['SYSTEM'].split('<br/>')[1],20,muted=True)
  for i,k in enumerate(['UNDERSTANDING','INFORMATION','ANALYSIS','SYNTHESIS','INTELLIGENCE','GENERATION']):
   x=86+(i%2)*239;y=108+(i//2)*47;s.rect(x,y,225,36,['blue','green','amber','lavender','teal','warm'][i],6);s.text_at(x+112.5,y+25,l[k],20,500)
  s.text_at(320,310,l['NODES'].split('<br/>')[0],26,550);s.text_at(320,339,l['NODES'].split('<br/>')[1],19,muted=True)
  s.path('M88 261 H46 V737',arrow=False)
  for i,k in enumerate(['A','B','C']):
   y=373+i*134;s.path(f'M46 {y+48} H82');s.rect(94,y,452,96,'green');s.text_at(320,y+35,l[k].split('<br/>')[0],26,550);s.text_at(320,y+68,l[k].split('<br/>')[1],22,muted=True);s.path(f'M546 {y+48} H586',arrow=False)
  s.path('M586 421 V856 H550')
  s.rect(94,814,452,164,'lavender');s.text_at(320,855,l['ATLAS'].split('<br/>')[0],29,550);s.text_at(320,895,l['ATLAS'].split('<br/>')[1],19,muted=True);s.text_at(320,930,l['ATLAS'].split('<br/>')[2],21,muted=True)
  s.path('M94 944 H18 V126 H60',dash=True);s.out.append(f'<text x="38" y="590" text-anchor="middle" transform="rotate(-90 38 590)" font-size="18" fill="var(--story-muted,{T["muted"]})">Feedback and learning</text>')
 s.text_at(s.width/2,1041 if mobile else 662,'Illustrative regional nodes · Proposed research architecture',17,muted=True)
 return s.finish()

def venn(mobile):
 s=SVG('people-place-production',640 if mobile else 840,530 if mobile else 640,mobile);l=s.labels
 positions=[('PEOPLE',320,180,'blue'),('PLACE',230,330,'green'),('PRODUCTION',410,330,'amber')] if mobile else [('PEOPLE',420,220,'blue'),('PLACE',300,400,'green'),('PRODUCTION',540,400,'amber')]
 for key,cx,cy,colour in positions:
  radius=170 if mobile else 200
  s.out.append(f'<circle cx="{cx}" cy="{cy}" r="{radius}" fill="var(--story-{colour},{T[colour]})" fill-opacity=".67" stroke="var(--story-edge,{T["edge"]})" stroke-width="1.3"/>')
 centre=320 if mobile else 420
 s.text_at(centre,75 if mobile else 100,l['PEOPLE'].split('<br/>')[0],34 if mobile else 30,550)
 s.text_at(centre,113 if mobile else 143,l['PEOPLE'].split('<br/>')[1],23 if mobile else 22,muted=True)
 for key,x in [('PLACE',185 if mobile else 248),('PRODUCTION',455 if mobile else 592)]:
  name,terms=l[key].split('<br/>');terms=terms.split(' · ')
  s.text_at(x,385 if mobile else 465,name,32 if mobile else 30,550)
  s.text_at(x,420 if mobile else 503,' · '.join(terms[:2]),22 if mobile else 21,muted=True)
  s.text_at(x,449 if mobile else 534,terms[2],22 if mobile else 21,muted=True)
 for i,line in enumerate(l['INTERSECTION'].split('<br/>')):s.text_at(centre,(273 if mobile else 337)+i*(27 if mobile else 28),line,23,600)
 return s.finish()


def theory(mobile):
 s=SVG('theory-of-change',640 if mobile else 1080,867 if mobile else 730,mobile);x=32 if mobile else 100;w=576 if mobile else 880;h=230 if mobile else 190;step=278 if mobile else 240
 for i,(key,colour) in enumerate([('LEARN','warm'),('COMBINE','blue'),('DEVELOP','green')]):
  y=14+i*step;s.rect(x,y,w,h,colour);kicker,title,terms=s.labels[key].split('<br/>');s.text_at(s.width/2,y+37,kicker.upper(),18 if mobile else 16,550,True)
  titlelines=textwrap.wrap(title,width=34 if mobile else 64,break_long_words=False)
  for j,line in enumerate(titlelines):s.text_at(s.width/2,y+78+j*31,line,26,550)
  phrases=terms.split(' · ');lines=[' · '.join(phrases[:2]),' · '.join(phrases[2:])]
  base=y+140 if mobile else y+122
  if mobile:
   lines=[part for line in lines for part in textwrap.wrap(line,width=49,break_long_words=False)]
  for j,line in enumerate(lines):s.text_at(s.width/2,base+j*28,line,21 if mobile else 22,muted=True)
  if i<2:s.path(f'M{s.width/2} {y+h+5} V{y+step-12}')
 return s.finish()

def main():
 import argparse
 parser=argparse.ArgumentParser(description=__doc__)
 parser.add_argument('--diagram',choices=['regional-nodes','people-place-production','theory-of-change'])
 args=parser.parse_args()
 for name,fn in [('regional-nodes',regional),('people-place-production',venn),('theory-of-change',theory)]:
  if args.diagram and args.diagram!=name:continue
  for mobile in [False,True]:(ASSETS/(name+('-mobile' if mobile else '')+'.svg')).write_text(fn(mobile))
 print('Generated independent Diagram 02–04 SVG assets and mobile variants.')
if __name__=='__main__':main()
