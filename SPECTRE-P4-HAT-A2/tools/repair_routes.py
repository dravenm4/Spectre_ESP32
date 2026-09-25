from pathlib import Path
src=Path(__file__).with_name('route_board.py').read_text().split('failed=[]')[0]
src=src.replace('return 10*max(dx,dy)+4*min(dx,dy)+(0 if z==gz else 50)','return 18*max(dx,dy)+7*min(dx,dy)+(0 if z==gz else 50)').replace('limit=700000','limit=1800000')
exec(compile(src,__file__,'exec'))
# Reconstruct occupied copper from previously saved tracks and through vias.
for t in b.GetTracks():
 n=t.GetNetCode()
 if isinstance(t,k.PCB_VIA):
  x,y=xyz(t.GetPosition())
  for z in range(3):circle(z,x,y,.65/S,n)
 else:
  if t.GetLayer() not in layers:continue
  z=layers.index(t.GetLayer());a=xyz(t.GetStart());c=xyz(t.GetEnd());w=k.ToMM(t.GetWidth());steps=max(1,math.ceil(max(abs(c[0]-a[0]),abs(c[1]-a[1]))))
  for j in range(steps+1):circle(z,a[0]+(c[0]-a[0])*j/steps,a[1]+(c[1]-a[1])*j/steps,(w/2+.2+.15)/S,n)
r=json.loads((ROOT/'review/routing.json').read_text());failed=[]
for name,a,c in r['failed_connections']:
 n=b.FindNet('GND' if name=='GND_VIA' else name).GetNetCode()
 if name=='GND_VIA':
  f=next(f for f in b.GetFootprints() if f.GetReference()==a);p=next(p for p in f.Pads() if p.GetNumber()==c);x,y=xyz(p.GetPosition());ok=False
  for rr in range(10,71,10):
   for dx,dy in [(rr,0),(-rr,0),(0,rr),(0,-rr),(rr,rr),(-rr,rr),(rr,-rr),(-rr,-rr)]:
    xx=round(x)+dx;yy=round(y)+dy
    if viaok(xx,yy,n):
     ok,_=route((round(x),round(y),0),(xx,yy,0),n,.25)
     if ok:via(xx,yy,n);break
   if ok:break
 else:ok,count=route(tuple(a),tuple(c),n,.25)
 print(name,ok,flush=True)
 if not ok:failed.append((name,a,c))
b.BuildConnectivity();k.ZONE_FILLER(b).Fill(b.Zones());k.SaveBoard(str(P),b)
(ROOT/'review/routing-repair.json').write_text(json.dumps({'failed_connections':failed},indent=2))
k.WriteDRCReport(b,str(ROOT/'review/board-drc.rpt'),k.EDA_UNITS_MILLIMETRES,False)
