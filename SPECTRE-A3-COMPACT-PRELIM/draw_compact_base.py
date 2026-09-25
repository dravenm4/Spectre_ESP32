from pathlib import Path
from xml.sax.saxutils import escape
import cairosvg
p=Path(__file__).resolve().parent
W,H=102,128
parts=['<svg xmlns="http://www.w3.org/2000/svg" width="153mm" height="192mm" viewBox="-8 -8 118 146">',
'<rect x="-8" y="-8" width="118" height="146" fill="#1a2430"/>',
'<rect x="0" y="0" width="102" height="128" fill="#1d5045" stroke="#b4ede0" stroke-width=".45"/>']
def rect(x,y,w,h,fill,stroke='#d1e8e0',opacity=1,sw=.2,extra=''):
 parts.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{fill}" fill-opacity="{opacity}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')
def txt(s,x,y,n=2,color='#fff'):
 parts.append(f'<text x="{x}" y="{y}" text-anchor="middle" font-family="sans-serif" font-size="{n}" fill="{color}">{escape(s)}</text>')
# Real A2 service windows retained
rect(70,65,22,58,'#1a2430');rect(12,77,50,46,'#1a2430')
for x,y in [(8.5,68.5),(66.5,68.5),(8.5,117.5),(66.5,117.5),(4,4),(98,4),(98,124)]:
 parts.append(f'<circle cx="{x}" cy="{y}" r="1.5" fill="#1a2430" stroke="#e5e7eb" stroke-width=".35"/>')
# dual E22 footprints based on A2 design, pads omitted only in graphic
for num,x in ((1,18),(2,48)):
 rect(x-7,8,14,20,'#d69b51');txt('E22 U'+str(num),x,18,2,'#15191e');txt('900 MHz',x,21,1.6,'#15191e')
# host header, 50.8 x 5.08mm approx body
rect(12.1,63.46,51,5.1,'#202c35')
for i in range(20):
 x=13.37+i*2.54
 for y in (67.27,64.73):parts.append(f'<circle cx="{x}" cy="{y}" r=".72" fill="#d4bb70"/>')
txt('P6 2x20 - underside',38,62,1.7)
# actual original A2 connectors
for name,x,y,w in [('GNSS J2',80,44,7),('UART J3',57,55,8),('I2C J4',75,58,7)]:
 rect(x-2,y-2,9,4,'#e4ddd0');txt(name,x+2.5,y+.5,1.25,'#26323c')
rect(7,39,15,21,'#b8bfbd',opacity=.5);txt('AUX LDO',14.5,51,1.65,'#102c2e')
# Mezzanine footprint projection above core top. Same 88x62mm and does not widen board.
parts.append('<rect x="6" y="1" width="88" height="61" fill="none" stroke="#82b1fe" stroke-width=".85" stroke-dasharray="2 1.5"/>')
txt('88 x 62 mezzanine stacks ABOVE this area',50,34,2.0,'#c5dbff')
# stack text informational outside board
txt('USB / ETH',81,95,1.6,'#c9dbdf');txt('clearance',81,98,1.4,'#c9dbdf')
txt('P4 module',37,97,2,'#c9dbdf');txt('FFC opening',37,101,1.5,'#c9dbdf')
txt('102 mm',51,-2,2.3,'#fff');txt('128 mm',-4,65,2.1,'#fff')
txt('Compact A3 base / original routed core preserved',51,132,2.1,'#fff')
txt('Graphic: physical envelopes only; not a clearance-certified stack',51,136,1.55,'#cbd5e1')
parts.append('</svg>')
svg=p/'COMPACT_BASE_PLACEMENT.svg';svg.write_text('\n'.join(parts));cairosvg.svg2png(url=str(svg),write_to=str(p/'COMPACT_BASE_PLACEMENT.png'),output_width=1200)
print('Created SVG and PNG')
