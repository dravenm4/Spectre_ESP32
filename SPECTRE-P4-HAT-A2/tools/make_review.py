from pathlib import Path
import json,html,pcbnew as k,collections,re
R=Path(__file__).resolve().parents[1];d=json.loads((R/'hardware/design.json').read_text());b=k.LoadBoard(str(R/'hardware/spectre_hat_a2.kicad_pcb'))
svg=['<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1120" viewBox="0 0 232 162"><rect width="232" height="162" fill="#101721"/>']
def text(t,x,y,size=2.1,color='#e9f1f7',anchor='middle'):
 svg.append(f'<text x="{x}" y="{y}" fill="{color}" font-family="DejaVu Sans,sans-serif" font-size="{size}" text-anchor="{anchor}">{html.escape(t)}</text>')
def rect(x,y,w,h,fill,stroke='#789b92',dash=''):
 svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" stroke="{stroke}" stroke-width=".25" stroke-dasharray="{dash}"/>')
text('SPECTRE-P4  /  HAT A2',10,7,4,anchor='start');text('212 × 128 mm • top view • engineering review',10,12,2.5,anchor='start')
svg.append('<g transform="translate(10,18)">');rect(0,0,212,128,'#154b43','#72a99c')
for name,x,y,w,h,status in d['bays']:
 rect(x,y,w,h,'#1e3645' if status=='future' else '#174d5b','#72a4b8','1.2 .8' if status=='future' else '')
 words={'GNSS GPS-18037':['GNSS','GPS-18037'],'LoRa 3 pod':['LoRa 3'],'nRF24 pod':['nRF24'],'CC1101 433':['CC1101','433 MHz'],'CC1101 915':['CC1101','915 MHz'],'C5 board bay':['ESP32-C5'],'Radio hub MCU':['Radio hub'],'HF NFC bay':['HF NFC']}[name]
 for i,t in enumerate(words):text(t,x+w/2,y+8+4*i,2.5)
 text(f'{w} × {h} mm',x+w/2,y+h-8,2.1)
 text('RESERVED' if status=='future' else 'J2 HARNESS',x+w/2,y+h-3.8,1.8,'#aac8d9')
rect(5,65,85,56,'none','#99b4b4','1 1')
for x,y,w,h in d['cutouts']:rect(x,y,w,h,'#101721','#a4c4c0')
text('P4 below',37,81,2.7);text('Module / antenna',37,90,2.1);text('FFC access opening',37,94,2.1)
text('USB /',81,83,2.1);text('Ethernet',81,87,2.1);text('opening',81,91,2.1)
# Actual routed signal copper, faint for legibility; complete detail is in native CAD.
for t in b.GetTracks():
 if isinstance(t,k.PCB_VIA):continue
 a=t.GetStart();c=t.GetEnd();col={k.F_Cu:'#90b7a4',k.In2_Cu:'#738aa8',k.B_Cu:'#497fa9'}.get(t.GetLayer(),'#888')
 svg.append(f'<path d="M{k.ToMM(a.x)-20},{k.ToMM(a.y)-20} L{k.ToMM(c.x)-20},{k.ToMM(c.y)-20}" stroke="{col}" stroke-width=".18" opacity=".4"/>')
for f in b.GetFootprints():
 ref=f.GetReference();p=f.GetPosition();x=k.ToMM(p.x)-20;y=k.ToMM(p.y)-20
 if ref in ['U1','U2']:
  rect(x-7,y-10,14,20,'#ba7834','#f9c875');text(ref,x,y-2,2.6,'#101721');text('E22',x,y+2,2.3,'#101721');text('900M22S',x,y+5.5,1.7,'#101721')
 elif ref in ['J2','J3','J4']:
  count={'J2':5,'J3':6,'J4':4}[ref];rect(x-1.4,y-2.1,(count-1)*1.25+2.8,4.2,'#d9e3e8','#fff');text(ref,x+(count-1)*.625,y+6,2)
 elif ref=='U3':rect(x-1.5,y-1.5,3,3,'#333','#aab');text('3.3 V LDO',x+9,y+4,1.7)
 if ref.startswith('H'):
  svg.append(f'<circle cx="{x}" cy="{y}" r="1.5" fill="#101721" stroke="#b0c4c0" stroke-width=".3"/>');continue
 for pad in f.Pads():
  p=pad.GetPosition();xx=k.ToMM(p.x)-20;yy=k.ToMM(p.y)-20;sz=pad.GetSize();sx=k.ToMM(sz.x);sy=k.ToMM(sz.y)
  if ref=='J1':
   svg.append(f'<circle cx="{xx}" cy="{yy}" r=".85" fill="#d6b65c"/><circle cx="{xx}" cy="{yy}" r=".5" fill="#101721"/>')
  elif not ref.startswith('U'):
   svg.append(f'<rect x="{xx-sx/2}" y="{yy-sy/2}" width="{sx}" height="{sy}" fill="#c0b474"/>')
text('J1  •  P4 GPIO socket on underside',37.5,74.5,2.1);text('1',13.37,64.3,2.2,'#ffdb66');text('39',61.63,64.3,2,'#ffdb66')
text('DUAL LoRa RECEIVE CORE',34,36.8,2.2);text('Expansion UART',59.8,50.5,1.7);text('I2C',76.8,54,1.7)
svg.append('</g>');text('Solid bays: defined core • dashed bays: space only; mounting / wiring not finalized',10,151,2.5,anchor='start')
text('NOT FOR FABRICATION • LF interface / coil placement and expansion power remain open',10,157,2.4,'#ffc078',anchor='start');svg.append('</svg>')
(R/'review/SPECTRE-P4-HAT-A2-layout.svg').write_text('\n'.join(svg))
# Complete placement BOM; generic values deliberately remain unqualified procurement entries.
rows=['# HAT A2 — engineering BOM','', 'Not a purchasing release. Generic passives require final voltage, tolerance, effective capacitance and supplier selection. Hardware/connector mating and radio revision checks remain open.','', '| Ref | Value / module | MPN / status | Package | Fit |','|---|---|---|---|---|']
for c in d['components']:
 if c['ref'].startswith('H'):continue
 rows.append('| '+ ' | '.join([c['ref'],c['value'],c['mpn'] or 'PCB feature',c['footprint'].replace('Spectre:',''),'DNP' if c['dnp'] else 'Fit'])+' |')
rows += ['', 'External: SparkFun GPS-18037; Waveshare ESP32-P4-Module-DEV-KIT with its display/FFC; appropriate antennas and strain-relieved coax pigtails; J2/J3/J4 mating harnesses; insulating supports. Expansion modules are not included as fitted BOM items.','', 'TPS7A2033PDBVR: IN=1, GND=2, EN=3, NC=4, OUT=5. E22 land geometry follows the consolidated Ebyte module manual; the physical module revision must match.']
(R/'docs/BOM.md').write_text('\n'.join(rows)+'\n')
