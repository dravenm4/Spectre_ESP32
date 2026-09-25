from pathlib import Path
import json,uuid,math
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'hardware';d=json.loads((OUT/'design.json').read_text());comps=[c for c in d['components'] if not c['ref'].startswith('H')]
def uid():return str(uuid.uuid4())
def q(s):return json.dumps(str(s))
rootid=uid();libs=[];items=[]
# Standardized block symbols retain physical pin numbers and explicit net labels.
names={'U3':{'1':'IN','2':'GND','3':'EN','4':'NC','5':'OUT'},'J2':{'1':'GND','2':'3V3','3':'P4_TX > GPS_RX','4':'P4_RX < GPS_TX','5':'PPS'},'J3':{'1':'GND','2':'NC','3':'P4_TX','4':'P4_RX','5':'NC','6':'GND'},'J4':{'1':'GND','2':'3V3','3':'SDA','4':'SCL'}}
for ref in ['U1','U2']:
 names[ref]={str(n):'GND' for n in [1,2,3,4,5,10,11,12,20,22]};names[ref].update({'6':'RXEN','7':'TXEN','8':'DIO2_NC','9':'VCC','13':'DIO1','14':'BUSY','15':'NRST','16':'MISO','17':'MOSI','18':'SCK','19':'NSS','21':'ANT_NC'})
fixed={'J1':(48,82),'U1':(153,62),'U2':(257,62),'U3':(62,184),'J2':(375,46),'J3':(375,83),'J4':(375,120)}
passives=[c for c in comps if c['ref'] not in fixed]
for i,c in enumerate(passives):fixed[c['ref']]=(60+(i%6)*84,242+(i//6)*34)
for c in comps:
 ref=c['ref'];pins=c['pins'];count={'J1':40,'U1':22,'U2':22,'U3':5,'J2':5,'J3':6,'J4':4}.get(ref,max([int(x) for x in pins] or [1]));x,y=fixed[ref]
 left=list(range(1,(count+1)//2+1));right=list(range((count+1)//2+1,count+1));height=max(7,(max(len(left),len(right))-1)*2.54+5.08);half=height/2
 width=16 if count>6 else 13
 symbol=f'{ref}_BLOCK';libid='Spectre:'+symbol
 parts=[f'(symbol {q(libid)} (pin_names (offset 1.016)) (in_bom yes) (on_board yes)',f'(property "Reference" {q(ref.rstrip("0123456789"))} (at 0 {half+3} 0) (effects (font (size 1.27 1.27))))',f'(property "Value" {q(c["value"])} (at 0 {-half-3} 0) (effects (font (size 1.0 1.0))))',f'(symbol {q(symbol+"_0_1")} (rectangle (start {-width} {half}) (end {width} {-half}) (stroke (width .254) (type default)) (fill (type background))))',f'(symbol {q(symbol+"_1_1")}']
 endpoints=[]
 for side,nums in [('L',left),('R',right)]:
  for i,n in enumerate(nums):
   py=half-2.54-i*2.54;px=-width-5.08 if side=='L' else width+5.08;ang=0 if side=='L' else 180
   name=names.get(ref,{}).get(str(n),str(n) if ref=='J1' else '~');ptype='passive'
   if ref=='U3':ptype={'1':'power_in','2':'power_in','3':'input','4':'no_connect','5':'power_out'}[str(n)]
   if ref in ('U1','U2'):ptype='power_in' if n in [1,2,3,4,5,9,10,11,12,20,22] else ('tri_state' if n==16 else 'passive')
   parts.append(f'(pin {ptype} line (at {px} {py} {ang}) (length 5.08) (name {q(name)} (effects (font (size .9 .9)))) (number {q(n)} (effects (font (size .9 .9)))))')
   endpoints.append((n,x+px,y-py,side))
 parts.append('))');libs.append('\n'.join(parts))
 instid=uid();props=[f'(property "Reference" {q(ref)} (at {x} {y-half-4} 0) (effects (font (size 1.27 1.27))))',f'(property "Value" {q(c["value"])} (at {x} {y+half+3} 0) (effects (font (size 1.0 1.0))))',f'(property "Footprint" {q(c["footprint"])} (at {x} {y} 0) (effects (font (size 1 1)) hide))',f'(property "MPN" {q(c["mpn"])} (at {x} {y} 0) (effects (font (size 1 1)) hide))']
 inst=f'(symbol (lib_id {q(libid)}) (at {x} {y} 0) (unit 1) (in_bom yes) (on_board yes) (dnp {'yes' if c['dnp'] else 'no'}) (uuid {instid})\n'+ '\n'.join(props)
 for n in range(1,count+1):inst+=f'\n(pin {q(n)} (uuid {uid()}))'
 inst+=f'\n(instances (project "spectre_hat_a2" (path "/{rootid}" (reference {q(ref)}) (unit 1))))\n)';items.append(inst)
 for n,px,py,side in endpoints:
  net=pins.get(str(n))
  if net:
   end=px-4 if side=='L' else px+4
   items.append(f'(wire (pts (xy {px} {py}) (xy {end} {py})) (stroke (width 0) (type default)) (uuid {uid()}))')
   # Plain labels name a net across the flat sheet. Text anchored at end of short stub.
   angle=0 if side=='L' else 180
   items.append(f'(label {q(net)} (at {end} {py} {angle}) (effects (font (size .85 .85)) (justify left bottom)) (uuid {uid()}))')
  else:items.append(f'(no_connect (at {px} {py}) (uuid {uid()}))')
notes=[('SPECTRE-P4 HAT A2 - GPIO / TWO SX1262 / GNSS',25,15,2),('ENGINEERING REVIEW: no battery input; no autonomous transmit; custom PicoBlade pinouts',25,22,1.2),('POWER: 5V_HOST -> F1 -> TPS7A2033. 3V3_AUX must never connect to P4 3V3.',25,153,1.2),('P6 numbering follows Waveshare schematic. J1 socket mounts on PCB bottom.',25,160,1.2),('U1/U2: newer Ebyte manual pad12 = GND; pad15 = NRST. ANT pad21 left open; use module coax.',25,167,1.1),('R21/R22 optional I2C pull-ups DNP. Expansion load counts toward 150mA AUX budget.',25,214,1.1),('J3 is signal-only. GNSS J2 harness: GND / 3V3 / RX / TX / PPS at breakout.',25,221,1.1)]
for s,x,y,size in notes:items.append(f'(text {q(s)} (at {x} {y} 0) (effects (font (size {size} {size})) (justify left bottom)) (uuid {uid()}))')
text='(kicad_sch (version 20230121) (generator eeschema)\n'+f'(uuid {rootid})\n(paper "A2")\n(title_block (title "SPECTRE-P4 HAT A2") (date "2026-09-25") (rev "A2-REVIEW"))\n(lib_symbols\n'+ '\n'.join(libs)+')\n'+ '\n'.join(items)+'\n)\n'
(OUT/'spectre_hat_a2.kicad_sch').write_text(text)
print('Schematic symbols',len(comps))
