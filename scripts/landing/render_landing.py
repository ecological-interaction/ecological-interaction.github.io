#!/usr/bin/env python3
"""Deterministic annotated-Mermaid subset renderer; standard library only."""
from pathlib import Path
import argparse,hashlib,html,json,re
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parent
REPOSITORY=ROOT.parents[1]
ASSETS=REPOSITORY/'docs/assets/landing'

def render(mobile=False):
 source=(ROOT/'design-system.mmd').read_text();nav=json.loads((ROOT/'navigation.json').read_text())
 labels=dict(re.findall(r'^\s*(\w+)\["([^"\n]+)"\]',source,re.M));descriptions=dict(re.findall(r'^%% @description (\w+) (.+)$',source,re.M))
 roles=dict(re.findall(r'^%% @role (\w+) (\w+)$',source,re.M))
 assert list(labels)==list(nav['blocks']) and len(labels)==6
 columns=2 if mobile else 3;width=640 if mobile else 1080;gap=18;margin=12;cardw=(width-2*margin-gap*(columns-1))/columns;cardh=142 if mobile else 150;rows=6//columns;foundationy=margin+rows*(cardh+gap)+10;height=foundationy+290
 prefix='mobile' if mobile else 'desktop';e=html.escape;foundation=re.search(r'^%% @foundation (.+)$',source,re.M)[1]
 parts=[f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" class="ei-design-map ei-map-{prefix}" role="group" aria-labelledby="{prefix}-map-title {prefix}-map-desc">',f'<title id="{prefix}-map-title">Six building blocks of an open ecological design system</title>',f'<desc id="{prefix}-map-desc">Equivalent, independently accessible building blocks supported by shared infrastructure. Select a building block to read its description and open an available section. Analysis and Synthesis destinations remain unresolved. Situated Ecological Design is a potential outcome, not a compulsory stage.</desc>',f'<!-- Source SHA-256: {hashlib.sha256(source.encode()).hexdigest()} -->','<style>.ei-design-map{font-family:Roboto,Arial,sans-serif;color:#273747}.map-card{fill:var(--card,#e7eff8);stroke:var(--edge,#9caebd);stroke-width:1.2}.map-name{fill:var(--ink,#26394a);font-size:27px;font-weight:550}.map-short{fill:var(--muted,#526374);font-size:18px}.map-action{fill:var(--muted,#526374);font-size:13px;letter-spacing:1px}.map-control{cursor:pointer;text-decoration:none;outline:none}.map-control:hover .map-card,.map-control:focus-visible .map-card,.map-control[aria-pressed="true"] .map-card{stroke:var(--focus,#4051b5);stroke-width:3;fill:var(--active,#e7eafb)}.map-control:focus-visible .map-card{stroke-dasharray:7 3}.foundation{fill:var(--foundation,#eef0f2);stroke:var(--edge,#9caebd);stroke-width:1.2}.foundation-name{fill:var(--ink,#26394a);font-size:23px;font-weight:550}.foundation-copy{fill:var(--muted,#526374);font-size:16px}.map-rule{stroke:var(--edge,#9caebd);stroke-width:1;opacity:.55}</style>']
 for i,(key,label) in enumerate(labels.items()):
  name,short=label.split('<br/>');x=margin+(i%columns)*(cardw+gap);y=margin+(i//columns)*(cardh+gap);role=roles[key];colour={'understanding':'#e6eef8','information':'#e2f0e7','analysis':'#fff0d8','synthesis':'#eee7f5','intelligence':'#e0eff0','generation':'#f3e7df'}[role]
  parts.extend([f'<a class="map-control" href="#block-details" role="button" tabindex="0" data-block="{key}" aria-controls="block-details" aria-pressed="false" aria-label="{e(name)}. {e(short)}. Show description and navigation.">',f'<title>{e(descriptions[key])}</title>',f'<rect class="map-card" x="{x:g}" y="{y:g}" width="{cardw:g}" height="{cardh}" rx="12" style="--card:{colour}"/>',f'<text class="map-action" x="{x+22:g}" y="{y+30:g}">BUILDING BLOCK</text>',f'<text class="map-name" x="{x+22:g}" y="{y+73:g}">{e(name)}</text>',f'<text class="map-short" x="{x+22:g}" y="{y+108:g}">{e(short)}</text>','</a>'])
 parts += [f'<path class="map-rule" d="M12 {foundationy-8:g} H{width-12}"/>',f'<a href="{nav["infrastructure"]}" aria-label="Explore shared research and design infrastructure">',f'<rect class="foundation" x="12" y="{foundationy:g}" width="{width-24}" height="100" rx="12"/>',f'<text class="foundation-name" x="34" y="{foundationy+35:g}">{e(foundation)}</text>']
 lines=['Open repositories · Research networks · Sensing systems','Software and hardware · Data platforms · Interoperability protocols'] if mobile else ['Open repositories · Research networks · Sensing systems · Software and hardware','Data platforms · Interoperability protocols']
 for i,line in enumerate(lines):parts.append(f'<text class="foundation-copy" x="34" y="{foundationy+62+i*22:g}">{e(line)}</text>')
 parts.append('</a>')
 outcome=re.search(r'^%% @outcome (.+)$',source,re.M)[1]
 detail=re.search(r'^%% @outcome-detail (.+)$',source,re.M)[1]
 oy=foundationy+162
 parts.append(f'<path d="M{width/2:g} {foundationy+112:g} V{oy-14:g}" fill="none" stroke="var(--edge,#9caebd)" stroke-width="1.6"/>')
 parts.append(f'<path d="M{width/2-5:g} {oy-20:g} L{width/2:g} {oy-13:g} L{width/2+5:g} {oy-20:g}" fill="none" stroke="var(--edge,#9caebd)" stroke-width="1.6"/>')
 parts.append(f'<rect x="12" y="{oy:g}" width="{width-24}" height="112" rx="12" fill="var(--foundation,#f2eee8)" stroke="var(--edge,#9caebd)" stroke-width="1.2"/>')
 parts.append(f'<text class="foundation-name" x="{width/2:g}" y="{oy+36:g}" text-anchor="middle">{e(outcome)}</text>')
 lines=detail.split(' · ') if mobile else [detail]
 if mobile:lines=[' · '.join(lines[:2]),' · '.join(lines[2:])]
 for i,line in enumerate(lines):parts.append(f'<text class="foundation-copy" x="{width/2:g}" y="{oy+64+i*22:g}" text-anchor="middle">{e(line)}</text>')
 parts.append('</svg>');return '\n'.join(parts)+'\n' 

def fragment(mobile=False,foundation=False):
 svg=ET.fromstring(render(mobile));width=640 if mobile else 1080
 fy=12+(3 if mobile else 2)*((142 if mobile else 150)+18)+10
 for child in list(svg):
  tag=child.tag.rsplit('}',1)[-1]
  if tag in ['title','desc','style']:continue
  is_control=child.get('data-block') is not None
  if is_control==foundation:svg.remove(child)
 prefix=('mobile' if mobile else 'desktop')+('-foundation' if foundation else '-controls')
 svg.set('aria-labelledby',prefix+'-title '+prefix+'-desc')
 for child in svg:
  tag=child.tag.rsplit('}',1)[-1]
  if tag in ['title','desc']:child.set('id',prefix+'-'+tag)
  if tag=='title':child.text='Shared infrastructure and Situated Ecological Design' if foundation else 'Six interactive building blocks'
 svg.set('viewBox',f'0 {fy-8 if foundation else 0} {width} {298 if foundation else fy-18}')
 ET.register_namespace('','http://www.w3.org/2000/svg')
 return ET.tostring(svg,encoding='unicode')+'\n'

def main():
 for mobile,name in [(False,'design-system.svg'),(True,'design-system-mobile.svg')]:
  (ASSETS/name).write_text(render(mobile))
 source=(ROOT/'landing-template.md').read_text();nav=json.loads((ROOT/'navigation.json').read_text());source=source.replace('<!-- INLINE_DESIGN_SYSTEM -->',fragment()+fragment(True))
 source=source.replace('<!-- INLINE_FOUNDATION -->',fragment(False,True)+fragment(True,True))
 for name in ['regional-nodes','people-place-production','theory-of-change']:
  source=source.replace('<!-- INLINE_'+name.upper().replace('-','_')+' -->',(ASSETS/(name+'.svg')).read_text()+(ASSETS/(name+'-mobile.svg')).read_text())
 (REPOSITORY/'docs/about/index.md').write_text(source)
 data={'blocks':{}}
 text=(ROOT/'design-system.mmd').read_text();labels=dict(re.findall(r'^\s*(\w+)\["([^"\n]+)"\]',text,re.M));desc=dict(re.findall(r'^%% @description (\w+) (.+)$',text,re.M))
 for key,label in labels.items():data['blocks'][key]={'name':label.split('<br/>')[0],'description':desc[key],**nav['blocks'][key]}
 (ASSETS/'diagram-data.json').write_text(json.dumps(data,indent=2)+'\n')
 print('Generated deterministic SVGs, inline landing Markdown and interaction data.')
if __name__=='__main__':main()
