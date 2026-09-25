from pathlib import Path
import pcbnew as k,math
R=Path(__file__).resolve().parents[1];p=R/'hardware/spectre_hat_a2.kicad_pcb';b=k.LoadBoard(str(p))
def xy(p):return k.ToMM(p.x),k.ToMM(p.y)
def dist(a,c):return math.dist(xy(a),xy(c))
removed=0;alltracks=list(b.GetTracks());removed_ids=set()
# Through-hole pads already connect all copper layers; redundant vias inside them must go.
pads=[p for f in b.GetFootprints() for p in f.Pads() if p.GetAttribute()==k.PAD_ATTRIB_PTH]
for v in alltracks:
 if id(v) in removed_ids:continue
 if not isinstance(v,k.PCB_VIA):continue
 for pad in pads:
  if pad.GetNetCode()==v.GetNetCode() and dist(v.GetPosition(),pad.GetPosition())<.3:
   b.Remove(v);removed_ids.add(id(v));removed+=1;break
# Consolidate same-net vias whose drill centers are too close. Preserve each layer's connectivity.
keep=[]
for v in alltracks:
 if id(v) in removed_ids:continue
 if not isinstance(v,k.PCB_VIA):continue
 near=next((q for q in keep if q.GetNetCode()==v.GetNetCode() and dist(q.GetPosition(),v.GetPosition())<.56),None)
 if near:
  if v.GetPosition()!=near.GetPosition():
   for layer in [k.F_Cu,k.In2_Cu,k.B_Cu]:
    needed=any(not isinstance(t0,k.PCB_VIA) and t0.GetLayer()==layer and t0.GetNetCode()==v.GetNetCode() and any(dist(q,v.GetPosition())<.01 for q in [t0.GetStart(),t0.GetEnd()]) for t0 in alltracks if id(t0) not in removed_ids)
    if not needed:continue
    t=k.PCB_TRACK(b);t.SetStart(v.GetPosition());t.SetEnd(near.GetPosition());t.SetWidth(k.FromMM(.25));t.SetLayer(layer);t.SetNetCode(v.GetNetCode());b.Add(t)
  b.Remove(v);removed_ids.add(id(v));removed+=1
 else:keep.append(v)
# Move small labels away from silkscreen and routed edges.
for t in b.GetDrawings():
 if not isinstance(t,k.PCB_TEXT):continue
 if t.GetText()=='1=GND':t.SetPosition(k.VECTOR2I(k.FromMM(100),k.FromMM(57)));t.SetTextSize(k.VECTOR2I(k.FromMM(.8),k.FromMM(.8)))
for f in b.GetFootprints():
 if f.GetReference().startswith('H'):f.Reference().SetVisible(False)
b.BuildConnectivity();k.ZONE_FILLER(b).Fill(b.Zones());k.SaveBoard(str(p),b)
k.WriteDRCReport(b,str(R/'review/board-drc.rpt'),k.EDA_UNITS_MILLIMETRES,False)
print('Removed redundant vias',removed)
