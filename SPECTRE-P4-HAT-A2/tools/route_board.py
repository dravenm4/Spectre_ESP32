from pathlib import Path
import pcbnew as k,numpy as np,heapq,math,json,time
ROOT=Path(__file__).resolve().parents[1];P=ROOT/'hardware/spectre_hat_a2.kicad_pcb';b=k.LoadBoard(str(P));S=.1;OX=20;OY=20;NX=940;NY=725
layers=[k.F_Cu,k.In2_Cu,k.B_Cu];occ=np.zeros((3,NX,NY),np.int64);pads={};paditems={};segments=[];vias=[]
def xyz(p):return ((k.ToMM(p.x)-OX)/S,(k.ToMM(p.y)-OY)/S)
def pos(x,y):return k.VECTOR2I(k.FromMM(OX+x*S),k.FromMM(OY+y*S))
def circle(z,x,y,r,n):
 x=int(round(x));y=int(round(y));r=int(math.ceil(r));a=max(0,x-r);c=min(NX,x+r+1);d=max(0,y-r);e=min(NY,y+r+1)
 xx,yy=np.ogrid[a:c,d:e];v=occ[z,a:c,d:e];v[(xx-x)**2+(yy-y)**2<=r*r]|=1<<n
for f in b.GetFootprints():
 for p in f.Pads():
  x,y=xyz(p.GetPosition());n=p.GetNetCode();sz=p.GetSize();sx=k.ToMM(sz.x)/2/S;sy=k.ToMM(sz.y)/2/S
  if int(round(p.GetOrientationDegrees()))%180==90:sx,sy=sy,sx
  zs=range(3) if p.GetAttribute() in (k.PAD_ATTRIB_PTH,k.PAD_ATTRIB_NPTH) else ([0] if p.IsOnLayer(k.F_Cu) else [2])
  for z in zs:
   a=max(0,int(math.ceil(x-sx-3.3)));c=min(NX,int(math.floor(x+sx+3.3))+1);d=max(0,int(math.ceil(y-sy-3.3)));e=min(NY,int(math.floor(y+sy+3.3))+1)
   if a<c and d<e:occ[z,a:c,d:e]|=(1<<n) if n else -1
  if n and 0<=x<NX and 0<=y<NY:
   point=(int(round(x)),int(round(y)),list(zs)[0]);pads.setdefault(n,[]).append(point);paditems.setdefault(n,[]).append(p)
# Keep traces away from edges and the mechanical openings. Routing is confined to core upper section.
occ[:,:6,:]=-1;occ[:,-6:,:]=-1;occ[:,:,:6]=-1;occ[:,:,-6:]=-1
for x,y,w,h in [[70,65,22,58],[12,77,50,46]]:
 a=max(0,int((x-.6)/S));c=min(NX,int((x+w+.6)/S));d=max(0,int((y-.6)/S));e=min(NY,int((y+h+.6)/S));occ[:,a:c,d:e]=-1

def free(z,x,y,n):return 0<=x<NX and 0<=y<NY and occ[z,x,y] in (0,1<<n)
def viaok(x,y,n):
 for pp in paditems.get(n,[]):
  if pp.GetAttribute()==k.PAD_ATTRIB_PTH:
   px,py=xyz(pp.GetPosition())
   if abs(px-x)<1 and abs(py-y)<1:return True
 for z in range(3):
  for dx,dy in [(0,0),(4,0),(-4,0),(0,4),(0,-4),(3,3),(-3,3),(3,-3),(-3,-3)]:
   if not free(z,x+dx,y+dy,n):return False
 return True

def trk(a,c,z,n,width):
 if a==c:return
 t=k.PCB_TRACK(b);t.SetStart(pos(*a));t.SetEnd(pos(*c));t.SetWidth(k.FromMM(width));t.SetLayer(layers[z]);t.SetNetCode(n);b.Add(t);segments.append((a,c,z,n,width))
 dx=c[0]-a[0];dy=c[1]-a[1];steps=max(abs(dx),abs(dy),1)
 for j in range(steps+1):circle(z,a[0]+dx*j/steps,a[1]+dy*j/steps,(width/2+.2+.15)/S,n)
def via(x,y,n):
 for pp in paditems.get(n,[]):
  if pp.GetAttribute()==k.PAD_ATTRIB_PTH:
   px,py=xyz(pp.GetPosition())
   if abs(px-x)<1 and abs(py-y)<1:return
 v=k.PCB_VIA(b);v.SetPosition(pos(x,y));v.SetWidth(k.FromMM(.6));v.SetDrill(k.FromMM(.3));v.SetViaType(k.VIATYPE_THROUGH);v.SetLayerPair(k.F_Cu,k.B_Cu);v.SetNetCode(n);b.Add(v);vias.append((x,y,n))
 for z in range(3):circle(z,x,y,.65/S,n)

def route(start,goal,n,width):
 # A* with actual net obstacles, orthogonal/45-degree moves and through-vias.
 gx,gy,gz=goal;sx,sy,sz=start
 def enc(x,y,z):return (z*NX+x)*NY+y
 def dec(a):y=a%NY;a//=NY;return a%NX,y,a//NX
 def h(x,y,z):dx=abs(x-gx);dy=abs(y-gy);return 10*max(dx,dy)+4*min(dx,dy)+(0 if z==gz else 50)
 st=enc(*start);target=enc(*goal);g={st:0};parent={};heap=[(h(*start),0,st)];visited=set();limit=700000
 while heap and len(visited)<limit:
  _,cost,cur=heapq.heappop(heap)
  if cur in visited:continue
  if cur==target:
   path=[cur]
   while path[-1]!=st:path.append(parent[path[-1]])
   path=[dec(x) for x in reversed(path)]
   # Collapse collinear grid segments; preserve layer transitions.
   anchor=path[0];prev=path[0];direction=None
   for item in path[1:]:
    d=(item[0]-prev[0],item[1]-prev[1],item[2]-prev[2])
    if d[2]:
     trk(anchor[:2],prev[:2],prev[2],n,width);via(prev[0],prev[1],n);anchor=item;direction=None
    elif direction is not None and d!=direction:
     trk(anchor[:2],prev[:2],prev[2],n,width);anchor=prev
    direction=d if not d[2] else None;prev=item
   trk(anchor[:2],prev[:2],prev[2],n,width)
   # endpoints were rounded to grid; add tiny stubs to actual pad centers separately below.
   return True,len(visited)
  visited.add(cur);x,y,z=dec(cur)
  moves=[(1,0,10),(-1,0,10),(0,1,10),(0,-1,10),(1,1,14),(-1,1,14),(1,-1,14),(-1,-1,14)]
  for dx,dy,add in moves:
   xx=x+dx;yy=y+dy
   if not free(z,xx,yy,n):continue
   if dx and dy and (not free(z,xx,y,n) or not free(z,x,yy,n)):continue
   nxt=enc(xx,yy,z);nc=cost+add
   if nc<g.get(nxt,1e15):g[nxt]=nc;parent[nxt]=cur;heapq.heappush(heap,(nc+h(xx,yy,z),nc,nxt))
  if viaok(x,y,n):
   for zz in range(3):
    if zz==z:continue
    nxt=enc(x,y,zz);nc=cost+60
    if nc<g.get(nxt,1e15):g[nxt]=nc;parent[nxt]=cur;heapq.heappush(heap,(nc+h(x,y,zz),nc,nxt))
 return False,len(visited)

failed=[]
gnd=b.FindNet('GND').GetNetCode()
# Route short low-fanout signals first, power trees next; all ground comes from planes and short vias.
order=sorted([n for n in pads if n!=gnd],key=lambda n:(len(pads[n])>4, len(pads[n]), b.FindNet(n).GetNetname()))
for n in order:
 points=list(pads[n]);name=b.FindNet(n).GetNetname();width=.25
 tree=[points.pop(0)]
 while points:
  distance,a,c=min((abs(a[0]-c[0])+abs(a[1]-c[1]),a,c) for a in tree for c in points)
  ok,count=route(a,c,n,width);print(name,'OK' if ok else 'FAIL',count,flush=True)
  if not ok:failed.append((name,a,c))
  tree.append(c);points.remove(c)
# Ground vias off each SMD ground pad, with an A* short neck when required.
for p in paditems[gnd]:
 if p.GetAttribute()==k.PAD_ATTRIB_PTH:continue
 x,y=xyz(p.GetPosition());start=(round(x),round(y),0);done=False
 candidates=[]
 for r in [10,15,20,25]:
  for dx,dy in [(r,0),(-r,0),(0,r),(0,-r)]:candidates.append((round(x)+dx,round(y)+dy))
 for xx,yy in candidates:
  if viaok(xx,yy,gnd):
   ok,_=route(start,(xx,yy,0),gnd,.3)
   if ok:via(xx,yy,gnd);done=True;break
 if not done:failed.append(('GND_VIA',p.GetParent().GetReference(),p.GetNumber()))
# Add exact pad-center stubs for grid rounding. Grid endpoint always remains inside its pad.
for n,ps in paditems.items():
 for p in ps:
  x,y=xyz(p.GetPosition());a=(round(x),round(y));z=0 if p.IsOnLayer(k.F_Cu) else 2
  if abs(x-a[0])>.001 or abs(y-a[1])>.001:
   t=k.PCB_TRACK(b);t.SetStart(p.GetPosition());t.SetEnd(pos(*a));t.SetWidth(k.FromMM(.25));t.SetLayer(layers[z]);t.SetNetCode(n);b.Add(t)
# Ground planes only over populated core, preserving unqualified future RF bays.
for lay in [k.In1_Cu]:
 z=k.ZONE(b);z.SetLayer(lay);z.SetNetCode(gnd);z.SetLocalClearance(k.FromMM(.25));z.SetThermalReliefGap(k.FromMM(.3));z.SetThermalReliefSpokeWidth(k.FromMM(.3));z.SetPadConnection(k.ZONE_CONNECTION_FULL)
 poly=z.Outline();poly.NewOutline()
 for x,y in [(1,1),(94,1),(94,64),(69,64),(69,72),(1,72)]:v=pos(x/S,y/S);poly.Append(v.x,v.y)
 b.Add(z)
b.BuildConnectivity();k.ZONE_FILLER(b).Fill(b.Zones());k.SaveBoard(str(P),b)
(ROOT/'review/routing.json').write_text(json.dumps({'failed_connections':failed,'segments':len(segments),'vias':len(vias),'grid_mm':S},indent=2))
print('FINISHED failures',len(failed),flush=True)
k.WriteDRCReport(b,str(ROOT/'review/board-drc.rpt'),k.EDA_UNITS_MILLIMETRES,False)
