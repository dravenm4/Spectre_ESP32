from pathlib import Path
import pcbnew as k, json, math, uuid, shutil, os
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'hardware'; LIB=OUT/'Spectre.pretty'
STDLIB=Path(os.environ['KICAD7_FOOTPRINT_DIR'])
B=k.BOARD();B.SetCopperLayerCount(4)
B.GetDesignSettings().m_MinClearance=k.FromMM(.2)
B.GetDesignSettings().m_TrackMinWidth=k.FromMM(.2)
B.GetDesignSettings().m_CopperEdgeClearance=k.FromMM(.4)
netids={};comps=[];fps={};off=20

def pt(x,y):return k.VECTOR2I(k.FromMM(x+off),k.FromMM(y+off))
def local(x,y):return k.VECTOR2I(k.FromMM(x),k.FromMM(y))
def net(n):
 if not n:return None
 if n not in netids:
  ni=k.NETINFO_ITEM(B,n,len(netids)+1);B.Add(ni);netids[n]=ni
 return netids[n]
def line(a,b,layer=k.F_SilkS,w=.15):
 q=k.PCB_SHAPE();q.SetShape(k.SHAPE_T_SEGMENT);q.SetStart(pt(*a));q.SetEnd(pt(*b));q.SetLayer(layer);q.SetWidth(k.FromMM(w));B.Add(q)
def text(s,x,y,size=1,layer=k.F_SilkS):
 t=k.PCB_TEXT(B);t.SetText(s);t.SetPosition(pt(x,y));t.SetTextSize(local(size,size));t.SetTextThickness(k.FromMM(.15));t.SetLayer(layer);B.Add(t)
def rect(x,y,w,h,layer=k.Dwgs_User):
 for a,b in [((x,y),(x+w,y)),((x+w,y),(x+w,y+h)),((x+w,y+h),(x,y+h)),((x,y+h),(x,y))]:line(a,b,layer)
def fpbase(name):
 f=k.FOOTPRINT(B);f.SetFPID(k.LIB_ID('Spectre',name));f.SetValue(name);return f
def fpline(f,a,b,layer=k.F_Fab,w=.1):
 t=k.FP_SHAPE(f);t.SetShape(k.SHAPE_T_SEGMENT);t.SetStart(local(*a));t.SetStart0(local(*a));t.SetEnd(local(*b));t.SetEnd0(local(*b));t.SetWidth(k.FromMM(w));t.SetLayer(layer);f.Add(t)
def fprect(f,x,y,w,h,layer):
 for a,b in [((x,y),(x+w,y)),((x+w,y),(x+w,y+h)),((x+w,y+h),(x,y+h)),((x,y+h),(x,y))]:fpline(f,a,b,layer)
def layers(*ids):
 s=k.LSET()
 for i in ids:s.AddLayer(i)
 return s
def pad(f,n,x,y,sx,sy,drill=0):
 p=k.PAD(f);p.SetNumber(str(n));p.SetPosition(local(x,y));p.SetPos0(local(x,y));p.SetSize(local(sx,sy))
 if drill:
  p.SetAttribute(k.PAD_ATTRIB_PTH);p.SetShape(k.PAD_SHAPE_RECT if n==1 else k.PAD_SHAPE_OVAL);p.SetDrillSize(local(drill,drill));p.SetLayerSet(layers(k.F_Cu,k.In1_Cu,k.In2_Cu,k.B_Cu,k.F_Mask,k.B_Mask))
 else:
  p.SetAttribute(k.PAD_ATTRIB_SMD);p.SetShape(k.PAD_SHAPE_RECT);p.SetLayerSet(layers(k.F_Cu,k.F_Mask,k.F_Paste))
 f.Add(p);return p
def savefp(f,name):
 k.FootprintSave(str(LIB),f);return name
# Host mating pin numbering follows the Waveshare top-view electrical pinout.
f=fpbase('P4_P6_Mating_2x20_Bottom');f.SetAttributes(k.FP_THROUGH_HOLE)
for n in range(1,41):pad(f,n,((n-1)//2)*2.54,0 if n%2 else -2.54,1.7,1.7,1)
fprect(f,-1.27,-3.81,50.8,5.08,k.F_Fab);fprect(f,-1.55,-4.09,51.36,5.64,k.F_CrtYd)
savefp(f,'P4_P6_Mating_2x20_Bottom')
# Ebyte consolidated 2026 manual p8 top view. Land widths extend past castellations.
f=fpbase('E22_900M22S_2026');f.SetAttributes(k.FP_SMD)
ys=[-8,-6.73,-5.46,-4.19,-2.92,-1.65,-.38,.89,6.46,7.73,9]
for n,y in zip(range(12,23),ys):pad(f,n,-6.95,y,1.6,.8)
for n,y in zip(range(11,0,-1),ys):pad(f,n,6.95,y,1.6,.8)
fprect(f,-7,-10,14,20,k.F_Fab);fprect(f,-8.1,-10.4,16.2,20.8,k.F_CrtYd)
for a,b in [((-6,-10),(6,-10)),((-6,10),(6,10))]:fpline(f,a,b,k.F_SilkS,.15)
savefp(f,'E22_900M22S_2026')

def add(ref,value,fpname,x,y,pins,angle=0,mpn='',dnp=False,notes=''):
 if ':' in fpname:
  lib,name=fpname.split(':');f=k.FootprintLoad(str(STDLIB/(lib+'.pretty')),name)
  if f is None:raise RuntimeError(fpname)
  # Store local footprint copies so no installed library is needed to open the PCB.
  f.SetFPID(k.LIB_ID('Spectre',name));k.FootprintSave(str(LIB),f);name=name
 else:name=fpname;f=k.FootprintLoad(str(LIB),name)
 f.SetFPID(k.LIB_ID('Spectre',name))
 B.Add(f)
 if ref=='J1':f.Flip(local(0,0),False)
 f.SetReference(ref);f.SetValue(value);f.SetPosition(pt(x,y));f.SetOrientationDegrees(angle)
 f.Reference().SetTextSize(local(.8,.8));f.Reference().SetTextThickness(k.FromMM(.12))
 f.Value().SetVisible(False)
 if ref=='J1':f.Reference().SetPosition(pt(x+25,y+4.5))
 if ref in ['U1','U2']:f.Reference().SetPosition(pt(x,y-11.5))
 for p in f.Pads():
  n=pins.get(p.GetNumber())
  if n:p.SetNet(net(n))
 fps[ref]=f
 comps.append(dict(ref=ref,value=value,footprint='Spectre:'+name,x=x,y=y,angle=angle,pins=pins,mpn=mpn,dnp=dnp,notes=notes))
 return f
P6={1:'5V_HOST',3:'5V_HOST',5:'GND',10:'GND',13:'GND',19:'GND',26:'GND',29:'GND',33:'GND',40:'GND',14:'SPI_CLK_P4',12:'SPI_MOSI_P4',11:'SPI_MISO',8:'R1_NSS',17:'R1_IRQ',15:'R1_BUSY',16:'R1_RST',32:'R2_NSS',37:'R2_IRQ',25:'R2_BUSY',30:'R2_RST',35:'GNSS_TX_P4',38:'GNSS_RX_P4',34:'GNSS_PPS',22:'EXP_RX_P4',20:'EXP_TX_P4',24:'EXP_SDA',21:'EXP_SCL'}
add('J1','P4 GPIO - SOCKET ON BOTTOM','P4_P6_Mating_2x20_Bottom',13.37,67.27,{str(n):v for n,v in P6.items()},mpn='SSW-120-01-G-D',notes='Mating header exact orderable height still needs stack check; do not substitute RPi numbering')
for i,x in [(1,18),(2,48)]:
 pins={str(n):'GND' for n in [1,2,3,4,5,10,11,12,20,22]}
 pins.update({'6':f'R{i}_RXEN','7':'GND','9':f'3V3_R{i}','13':f'R{i}_IRQ','14':f'R{i}_BUSY','15':f'R{i}_RST','16':'SPI_MISO','17':'SPI_MOSI','18':'SPI_CLK','19':f'R{i}_NSS'})
 add(f'U{i}','E22-900M22S','E22_900M22S_2026',x,18,pins,mpn='E22-900M22S',notes='Pad21 ANT unconnected on carrier; use module coax; pad8 DIO2 unused')
# Regulator and power links.
add('U3','TPS7A2033PDBVR','Package_TO_SOT_SMD:SOT-23-5',10,47,{'1':'5V_FUSED','2':'GND','3':'5V_FUSED','5':'3V3_AUX'},mpn='TPS7A2033PDBVR')
rFP='Resistor_SMD:R_0603_1608Metric';cFP='Capacitor_SMD:C_0603_1608Metric';c8='Capacitor_SMD:C_0805_2012Metric'
def r(ref,val,x,y,a,b,angle=0,dnp=False):return add(ref,val,rFP,x,y,{'1':a,'2':b},angle,mpn='GENERIC_0603_'+val,dnp=dnp)
def c(ref,val,x,y,a,large=False):return add(ref,val,c8 if large else cFP,x,y,{'1':a,'2':'GND'},mpn='GENERIC_X7R_'+val+'_10V')
# F1 prototype resettable fuse, 1206, 0.25 A hold; exact validated vendor model pending thermal/current sign-off.
add('F1','0.25A PTC','Fuse:Fuse_1206_3216Metric',8,57,{'1':'5V_HOST','2':'5V_FUSED'},mpn='MF-NSMF025/30X-2',notes='Prototype HAT load budget 150mA; verify hold-current derating')
c('C1','4.7uF',5,47,'5V_FUSED',True);c('C2','4.7uF',15,47,'3V3_AUX',True)
c('C3','100nF',10,41,'5V_FUSED')
r('R1','33R',24,55,'SPI_CLK_P4','SPI_CLK')
r('R2','33R',31,55,'SPI_MOSI_P4','SPI_MOSI')
for i,x in [(1,18),(2,48)]:
 r(f'R{3+i*4}','0R',x+9,34,'3V3_AUX',f'3V3_R{i}')
 c(f'C{2*i+2}','10uF',x+11,18,f'3V3_R{i}',True)
 c(f'C{2*i+3}','100nF',x+10,13,f'3V3_R{i}')
 r(f'R{4+i*4}','10k',x+11,24,f'3V3_R{i}',f'R{i}_RXEN',90)
 r(f'R{5+i*4}','10k',x-11,24,f'3V3_R{i}',f'R{i}_NSS',90)
 r(f'R{6+i*4}','10k',x-11,15,f'3V3_R{i}',f'R{i}_RST',90)
# GNSS cable is 5 pin to prevent confusion with the 6-pin expansion UART cable.
r('R20','0R',69,39,'3V3_AUX','3V3_GNSS')
c('C10','10uF',75,39,'3V3_GNSS',True)
add('J2','GNSS 3V3 UART PPS','Connector_Molex:Molex_PicoBlade_53047-0510_1x05_P1.25mm_Vertical',80,44,{'1':'GND','2':'3V3_GNSS','3':'GNSS_TX_P4','4':'GNSS_RX_P4','5':'GNSS_PPS'},mpn='53047-0510',notes='Mating 51021-0500; wire to breakout pads GND,3V3,RX,TX,PPS')
add('J3','EXP UART SIGNAL ONLY','Connector_Molex:Molex_PicoBlade_53047-0610_1x06_P1.25mm_Vertical',57,55,{'1':'GND','3':'EXP_TX_P4','4':'EXP_RX_P4','6':'GND'},mpn='53047-0610',notes='Mating 51021-0600; pins2,5 NC; externally powered coprocessor, common ground')
add('J4','EXP I2C 3V3','Connector_Molex:Molex_PicoBlade_53047-0410_1x04_P1.25mm_Vertical',75,58,{'1':'GND','2':'3V3_AUX','3':'EXP_SDA','4':'EXP_SCL'},mpn='53047-0410',notes='Mating 51021-0400; custom pinout, NOT Qwiic; aggregate rail limit remains 150mA')
r('R21','4.7k',80,64,'3V3_AUX','EXP_SDA',dnp=True);r('R22','4.7k',87,64,'3V3_AUX','EXP_SCL',dnp=True)
# Board perimeter plus cutouts exposing P4 module/antenna and DSI connectors.
outline=[(0,0),(212,0),(212,128),(70,128),(70,74),(92,74),(92,73),(70,73),(70,128),(0,128)]
# Use a simple perimeter; internal clearance windows avoid a self-intersecting edge.
outline=[(0,0),(212,0),(212,128),(0,128)]
for a,b in zip(outline,outline[1:]+outline[:1]):line(a,b,k.Edge_Cuts,.05)
# P4 tall-connector clearance window, and module/antenna/FFC service window.
rect(70,65,22,58,k.Edge_Cuts);rect(12,77,50,46,k.Edge_Cuts)
# Confirmed mainboard mounting pattern from manufacturer drawing: 58 x 49, 3mm holes.
for idx,(x,y) in enumerate([(8.5,68.5),(66.5,68.5),(8.5,117.5),(66.5,117.5),(4,4),(208,4),(208,124),(98,124)],1):
 add(f'H{idx}','M2.5 / 3.0mm NPTH','MountingHole:MountingHole_3mm',x,y,{},notes='H1-H4 mate published Waveshare pattern; other holes support extended carrier')
# P4 body in mechanical layer, using manufacturer 85x56mm outline; connector overhang to x93.
rect(5,65,85,56,k.Dwgs_User)
text('P4 BELOW / GPIO J1 ON BOTTOM',37,73,.85,k.Dwgs_User)
# Keepout windows have no copper; future areas are intentionally defined envelopes, not invented footprints.
bays=[('GNSS GPS-18037',75,5,50,35,'populated via J2'),('LoRa 3 pod',133,5,27,29,'future'),('nRF24 pod',166,5,37,29,'future'),('CC1101 433',96,42,30,30,'future'),('CC1101 915',130,42,30,30,'future'),('C5 board bay',175,38,32,85,'future'),('Radio hub MCU',96,77,30,45,'future'),('HF NFC bay',130,73,42,55,'future')]
for name,x,y,w,h,status in bays:
 rect(x,y,w,h,k.Dwgs_User);text(name,x+w/2,y+3,.8,k.Dwgs_User);text(f'{w} x {h} mm / {status}',x+w/2,y+6,.65,k.Dwgs_User)
 # No copper under future RF bays until their exact board and antenna keepouts are known.
text('SPECTRE-P4 / HAT A2',41,5,1.2)
text('RX ONLY - 3V3 LOGIC',42,39,.85)
text('GNSS',82,49,.85)
text('NO BATTERY INPUT',36,61,.8)
text('EXPANSION BAYS: UNPOPULATED',151,126,.9)
text('REVIEW BUILD - NOT FAB RELEASE',105,2.5,.8)
text('1=GND',81,40,.65)
# Test points: exposed pads only, not extra branches with long loops.
for idx,(n,x,y) in enumerate([('5V_FUSED',3,53),('3V3_AUX',18,43),('GND',3,39)],1):
 add(f'TP{idx}',n,'TestPoint:TestPoint_Pad_D1.5mm',x,y,{'1':n})
# Add mechanical notes in project and self-contained footprint library.
(OUT/'fp-lib-table').write_text('(fp_lib_table\n (lib (name "Spectre")(type "KiCad")(uri "${KIPRJMOD}/Spectre.pretty")(options "")(descr "Local board footprints"))\n)\n')
(OUT/'spectre_hat_a2.kicad_pro').write_text(json.dumps({'meta':{'filename':'spectre_hat_a2.kicad_pro','version':1},'board':{'design_settings':{'rules':{'min_clearance':.2,'min_track_width':.2,'min_via_diameter':.6,'min_through_hole_diameter':.3,'min_copper_edge_clearance':.4}}},'net_settings':{'classes':[{'name':'Default','clearance':.2,'track_width':.25,'via_diameter':.6,'via_drill':.3,'bus_width':12,'line_style':0,'microvia_diameter':.3,'microvia_drill':.1,'pcb_color':'rgba(0, 0, 0, 0.000)','schematic_color':'rgba(0, 0, 0, 0.000)','wire_width':6}],'meta':{'version':3}}},indent=2))
k.SaveBoard(str(OUT/'spectre_hat_a2.kicad_pcb'),B)
(OUT/'design.json').write_text(json.dumps({'board_mm':[212,128],'origin_mm':[20,20],'components':comps,'bays':bays,'nets':list(netids),'cutouts':[[70,65,22,58],[12,77,50,46]],'status':'engineering_review'},indent=2))
print('Created',len(comps),'components',len(netids),'nets')
