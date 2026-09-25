#!/usr/bin/env python3
"""KiCad A3 RF mezzanine MECHANICAL placement study. No PCB nets or fabricated radio designs."""
import re, uuid, json, csv
from pathlib import Path
from xml.sax.saxutils import escape
SRC = Path('/mnt/data/spectre_hat_audit/SPECTRE/SPECTRE-P4-HAT-A2/hardware/spectre_hat_a2.kicad_pcb').read_text()
OUT = Path(__file__).resolve().parent/'rf_mezzanine_88x62_MECHANICAL_ONLY'; OUT.mkdir(exist_ok=True)
width,height=88,62; ox=20;oy=20

def u():return str(uuid.uuid4())
def gr_line(x1,y1,x2,y2,layer='Dwgs.User',w=.12):
 return f'\n  (gr_line (start {ox+x1} {oy+y1}) (end {ox+x2} {oy+y2}) (stroke (width {w}) (type default)) (layer "{layer}") (tstamp {u()}))'
def label(t,x,y,size=.85,layer='Dwgs.User'):
 return f'\n  (gr_text "{t}" (at {ox+x} {oy+y}) (layer "{layer}") (tstamp {u()}) (effects (font (size {size} {size}) (thickness 0.12))))'
def rect(x,y,w,h,layer='Dwgs.User',linewidth=.1):
 return ''.join(gr_line(*a,layer,linewidth) for a in [((x,y,x+w,y)),((x+w,y,x+w,y+h)),((x+w,y+h,x,y+h)),((x,y+h,x,y))])
# Manufacturer-qualified where shown; other rectangles are intentionally rough placement allocations.
modules=[
 dict(ref='U4',name='LoRa 3 - E22-900M22S',mpn='E22-900M22S',center=[15,16],wh=[14,20],kind='existing-A2-footprint',note='A2 Ebyte footprint copied but delivered module revision still to verify'),
 dict(ref='U5',name='ESP32-C5-MINI-1U',mpn='ESP32-C5-MINI-1U-N8R2',center=[36,14.5],wh=[15.4,15.4],kind='envelope-only',note='Replace prior 32x85 development board with external-antenna SMD module; use W.FL/MHF IV, not U.FL'),
 dict(ref='U6',name='nRF24L01+ RF stage',mpn='TBD nRF24L01+ module or RF reference circuit',center=[60,14],wh=[17,21],kind='unqualified-envelope',note='Bare nRF24+ needs RF front end matching/qualified coax; no source breakout chosen'),
 dict(ref='U7',name='CC1101 433 MHz',mpn='CC1101RGPR plus 433 MHz reference matching',center=[14.5,40],wh=[19,18],kind='RF-stage-envelope',note='TI IC 4x4mm but full matching network needs dedicated 433 MHz layout'),
 dict(ref='U8',name='CC1101 915 MHz',mpn='CC1101RGPR plus 915 MHz reference matching',center=[36.5,40],wh=[19,18],kind='RF-stage-envelope',note='915 MHz RF stage separate from 433 MHz. Each antenna external'),
 dict(ref='U9',name='RP2040 radio hub',mpn='RP2040 plus QSPI flash and crystal',center=[58.5,40],wh=[18,18],kind='unqualified-envelope',note='Serial host interface to P4 and local SPI for third E22/CC1101/nRF24'),
 dict(ref='U10',name='HF NFC controller',mpn='PN532 or other exact controller TBD',center=[77.5,39],wh=[15,18],kind='unqualified-envelope',note='Offboard 13.56 MHz loop; coil/tuning must be verified after selection'),
]
# margin 3.5mm left/right at 85.5 max for last; support holes upper corners only;
# Add connector allocation lines at bottom edge for short harnesses. These are mechanical labels, not copper pads.
connectors=[
 dict(ref='J5',name='P4 UART',pinout=['GND','P4_TX','P4_RX','GND'],x=7,w=13),
 dict(ref='J6',name='5V IN',pinout=['5V_HOST','GND'],x=23,w=11),
 dict(ref='J7',name='LF 125K',pinout=['GND','5V_SW','LF_UART','NC'],x=38,w=13),
 dict(ref='J8',name='HF LOOP',pinout=['COIL_A','COIL_B'],x=54,w=12),
 dict(ref='J9',name='SERVICE',pinout=['GND','SWDIO','SWCLK','3V3'],x=70,w=13),
]
for m in modules:
 x,y=m['center'];w,h=m['wh']; assert 2<=x-w/2 and x+w/2<=width-2 and 2<=y-h/2 and y+h/2<=height-7,(m['ref'],'out of bounds')
for i,m in enumerate(modules):
 ax,ay=m['center'];aw,ah=m['wh']
 for n in modules[i+1:]:
  bx,by=n['center'];bw,bh=n['wh']
  assert abs(ax-bx)>=(aw+bw)/2+.75 or abs(ay-by)>=(ah+bh)/2+.75,(m['ref'],n['ref'],'envelope overlap')
# Header from official A2 board, all 4-copper layers, empty nets
head=SRC[:SRC.find('  (net 0 "")')];assert head.startswith('(kicad_pcb')
contents=head+'\n  (net 0 "")\n'
contents+=''.join(gr_line(*a,'Edge.Cuts',.05) for a in [(0,0,width,0),(width,0,width,height),(width,height,0,height),(0,height,0,0)])
# Reuse unmodified custom E22 real land pattern as optional physical placement model.
def split_top_level(s):
 out=[];level=0;start=None;quote=False;esc=False
 for i,c in enumerate(s):
  if quote:
   if esc:esc=False
   elif c=='\\':esc=True
   elif c=='"':quote=False
  elif c=='"':quote=True
  elif c=='(':
   level+=1
   if level==2:start=i
  elif c==')':
   if level==2 and start is not None:out.append(s[start:i+1]);start=None
   level-=1
 return out
fps=split_top_level(SRC)
e22=next(e for e in fps if e.startswith('(footprint ') and re.search(r'\(fp_text\s+reference\s+"?U2"?',e))
e22=re.sub(r'\(fp_text\s+reference\s+"?U2"?', '(fp_text reference "U4"',e22, count=1)
e22=e22.replace('(at 68 38)', '(at 35 36)',1) # center relative x15,y16 -> absolute 35,36
# Make sure reused pad nets from original core don't appear connected on mezzanine.
e22=re.sub(r'\s+\(net\s+\d+\s+"[^"]*"\)', '', e22)
e22=re.sub(r'\(tstamp\s+[^)]+\)',lambda m:'(tstamp '+u()+')',e22)
contents+='\n  '+e22+'\n'
for m in modules[1:]:
 x,y=m['center'];w,h=m['wh'];contents+=rect(x-w/2,y-h/2,w,h)
 contents+=label(m['ref'],x,y-2,.75)
 contents+=label(m['name'],x,y+1.5,.64)
 contents+=label('ENVELOPE ONLY',x,y+4,.47)
# U4 copied real footprint only, add mech legend
contents+=label('U4 E22 (existing footprint)',15,28,.65)
for c in connectors:
 x=c['x']; contents+=rect(x,54,c['w'],5)
 contents+=label(c['ref']+' '+c['name'],x+c['w']/2,56.5,.53)
# optional mezz supports; validate no overlap with envelopes
holes=[(3.5,3.5),(84.5,3.5)]
for idx,(x,y) in enumerate(holes,1):
 contents+=f'\n  (gr_circle (center {ox+x} {oy+y}) (end {ox+x+1.5} {oy+y}) (stroke (width 0.1) (type default)) (fill none) (layer "Dwgs.User") (tstamp {u()}))'
 contents+=label(f'S{idx}',x+3,y, .65)
contents+=label('SPECTRE A3 RF MEZZ - 88x62',44,1.7,.78)
contents+=label('MECHANICAL STUDY - NO ELECTRICAL CIRCUIT',44,51.8,.8)
contents+='\n)\n'
(OUT/'spectre_a3_radio_mezz_MECHANICAL_ONLY.kicad_pcb').write_text(contents)
(OUT/'placement.json').write_text(json.dumps({'board_mm':[88,62],'modules':modules,'connectors':connectors,'layer_count':4,'PCB_status':'mechanical study: only U4 has real pads; all other devices are unqualified envelopes'},indent=2))
# SVG dimensions and placement at mm 1:1, intended for printable/visual review.
palette={'existing-A2-footprint':'#cf8a3c','envelope-only':'#64b1aa','unqualified-envelope':'#639dc4','RF-stage-envelope':'#a382ce'}
sv=['<svg xmlns="http://www.w3.org/2000/svg" width="176mm" height="124mm" viewBox="-4 -5 96 72">','<rect x="-4" y="-5" width="96" height="72" fill="#16212e"/>','<rect x="0" y="0" width="88" height="62" fill="#17463f" stroke="#c5e3d9" stroke-width=".35"/>']
for m in modules:
 x,y=m['center'];w,h=m['wh']; color=palette[m['kind']];sv.append(f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" fill="{color}" fill-opacity=".78" stroke="#fff" stroke-width=".2"/>')
 if m['ref'] in ('U6','U9'):
  sv.append(f'<text x="{x}" y="{y-2}" font-family="sans-serif" font-size="2.2" fill="#000" font-weight="bold" text-anchor="middle">{m["ref"]}</text>')
  label2=m['name'].replace(' RF stage','');sv.append(f'<text x="{x}" y="{y+1.2}" font-family="sans-serif" font-size="1.55" fill="#000" text-anchor="middle">{escape(label2)}</text>')
 else:
  sv.append(f'<text x="{x}" y="{y-2}" font-family="sans-serif" font-size="2.2" fill="#000" font-weight="bold" text-anchor="middle">{m["ref"]}</text>')
  for k,t in enumerate([m['name'][:24]]):sv.append(f'<text x="{x}" y="{y+1.2+k*2.3}" font-family="sans-serif" font-size="1.55" fill="#000" text-anchor="middle">{escape(t)}</text>')
for c in connectors:
 x=c['x']; w=c['w'];sv.append(f'<rect x="{x}" y="54" width="{w}" height="5" fill="#e8e2d0" stroke="#31383a" stroke-width=".15"/>')
 sv.append(f'<text x="{x+w/2}" y="57" font-family="sans-serif" font-size="1.6" fill="#101b24" text-anchor="middle">{c["ref"]} {c["name"]}</text>')
sv+=['<text x="44" y="51.5" font-family="sans-serif" font-size="1.95" text-anchor="middle" fill="#fff">MECHANICAL / NOT A ROUTED PCB</text>','<text x="44" y="-1.5" font-family="sans-serif" font-size="2" fill="#fff" text-anchor="middle">SPECTRE A3 - 88 × 62 mm mezzanine</text>','<text x="44" y="64.5" font-family="sans-serif" font-size="1.9" fill="#fff" text-anchor="middle">Stacked above compact base with separate antenna pigtails</text>','</svg>']
(OUT/'MEZZANINE_PLACEMENT.svg').write_text('\n'.join(sv))
print('Created A3 expansion mechanical placement',len(modules),'module envelopes',len(connectors),'harness connector allocations')
