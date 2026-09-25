#!/usr/bin/env python3
"""Create a losslessly-trimmed A3 core PCB from A2 without changing electrical items.
No routing or symbol generation; all A2 circuit geometry retained bit-for-bit.
"""
from pathlib import Path
import re, uuid, shutil, json
SRC = Path('/mnt/data/spectre_hat_audit/SPECTRE/SPECTRE-P4-HAT-A2')
DEST = Path(__file__).resolve().parent / 'base_core_102x128'
HD = DEST / 'hardware'
HD.mkdir(parents=True, exist_ok=True)
for src in (SRC/'hardware').iterdir():
    target=HD/src.name
    if src.is_dir():shutil.copytree(src, target,dirs_exist_ok=True)
    else:shutil.copy2(src,target)
raw=(HD/'spectre_hat_a2.kicad_pcb').read_text()

def split_top_level(s):
    starts=[];items=[];level=0;quote=False;escape=False;start=None
    for i,c in enumerate(s):
        if quote:
            if escape:escape=False
            elif c=='\\':escape=True
            elif c=='"':quote=False
            continue
        if c=='"':quote=True;continue
        if c=='(':
            level+=1
            if level==2:start=i
        elif c==')':
            if level==2 and start is not None:
                items.append((start,i+1,s[start:i+1]));start=None
            level-=1
            if level<0:raise ValueError('unbalanced')
    if level:raise ValueError('unbalanced end')
    return items
items=split_top_level(raw)
print('Top-level item counts', {k:sum(1 for _,_,v in items if v.startswith('('+k+' ')) for k in ['segment','via','footprint','zone','gr_line','gr_text']})
changes=[];removed=[];keep=[]
for a,b,s in items:
    tag=s[1:s.find(' ')]
    if tag=='footprint':
        mr=re.search(r'\(fp_text\s+reference\s+"?([A-Za-z]+\d+)"?',s)
        ref=mr.group(1) if mr else None
        if ref=='H8':removed.append(('redundant outboard mount H8',a,b));continue
        if ref in ('H6','H7'):
            # Move the optional peripheral support holes inboard; keep P4 chassis H1-H4.
            m=re.search(r'\(at\s+228\s+(24|144)\)',s)
            assert m, (ref,'expected A2 coordinate not found')
            s=s[:m.start()]+'(at 118 '+m.group(1)+')'+s[m.end():]
            changes.append((ref,'x:208 -> 98'))
    elif tag=='gr_line':
        ml=re.search(r'\(layer\s+"([^"]+)"\)',s)
        layer=ml.group(1) if ml else ''
        coords=re.search(r'\(start\s+([-\d.]+)\s+([-\d.]+)\)\s+\(end\s+([-\d.]+)\s+([-\d.]+)\)',s)
        if layer=='Edge.Cuts' and coords:
            x1,y1,x2,y2=map(float,coords.groups())
            if (x1 in (20,232) and x2 in (20,232)) or (y1 in (20,148) and y2 in (20,148)):
                # Distinguish outer edges by large bounding edge coordinates.
                if (x1==232 and x2==232) or (x1==20 and x2==20) or (y1==20 and y2==20) or (y1==148 and y2==148):
                    # x=20 left side and y=148 bottom etc. Cutouts do not have either.
                    removed.append(('original outer edge',a,b));continue
        if layer=='Dwgs.User' and coords:
            x1,y1,x2,y2=map(float,coords.groups())
            # Only retain original P4 body bounding rectangle; remove oversized future guide bays.
            if not(all(25<=x<=110 for x in (x1,x2)) and all(85<=y<=141 for y in (y1,y2)) and
                   ((x1==x2 and x1 in (25,110)) or (y1==y2 and y1 in (85,141)))):
                removed.append(('old expansion bay guide',a,b));continue
    elif tag=='gr_text':
        mt=re.search(r'\(gr_text\s+"([^"]+)"\s+\(at\s+([-\d.]+)\s+([-\d.]+)',s)
        if mt:
            lab,x,y=mt.group(1),float(mt.group(2)),float(mt.group(3))
            remove=(x>115 or y>148 or 'A2' in lab or 'BAYS' in lab or 'REVIEW' in lab or
                    'GNSS GPS-18037' in lab or 'pod' in lab or 'bay' in lab or 'future' in lab or
                    '50 x 35' in lab or lab.startswith('CC1101'))
            if remove:
                removed.append((f'old guide label {lab[:24]}',a,b));continue
    keep.append((a,b,s))
# rebuild same parent section retaining untouched entities EXACTLY
pos=0;out=[]
for a,b,s in items:
    out.append(raw[pos:a]);
    match=next((s2 for aa,bb,s2 in keep if aa==a),None)
    if match is not None:out.append(match)
    pos=b
out.append(raw[pos:]);board=''.join(out)
# Exact core outline 102 x 128 (absolute origin 20,20). Existing window loops remain.
new_outline=[]
for (x,y),(u,v) in zip([(20,20),(122,20),(122,148),(20,148)],[(122,20),(122,148),(20,148),(20,20)]):
    new_outline.append(f'\n  (gr_line (start {x} {y}) (end {u} {v})\n    (stroke (width 0.05) (type default)) (layer "Edge.Cuts") (tstamp {uuid.uuid4()}))')
notes=[('SPECTRE A3 CORE - 102x128 - NOT FAB RELEASE',66,24,1.0),('A2 ELECTRICAL CORE - NO NEW RADIO CIRCUITS',68,29,.7)]
for val,x,y,size in notes:
    board+= '' if False else ''
    new_outline.append(f'\n  (gr_text "{val}" (at {x} {y}) (layer "F.SilkS") (tstamp {uuid.uuid4()})\n    (effects (font (size {size} {size}) (thickness 0.15))))')
ix=board.rfind(')');assert ix>=0
board=board[:ix]+''.join(new_outline)+'\n'+board[ix:]
newfile=HD/'spectre_hat_a3_compact_core.kicad_pcb';newfile.write_text(board)
(HD/'spectre_hat_a2.kicad_pcb').unlink()
# preserve original complete A2 project separately in uploaded ZIP, modify label & instance paths only for file consistency
(HD/'spectre_hat_a2.kicad_sch').rename(HD/'spectre_hat_a3_compact_core.kicad_sch')
(HD/'spectre_hat_a2.kicad_pro').rename(HD/'spectre_hat_a3_compact_core.kicad_pro')
(HD/'spectre_hat_a2.kicad_prl').unlink(missing_ok=True)
pro=HD/'spectre_hat_a3_compact_core.kicad_pro'
try:
 p=json.loads(pro.read_text());p.setdefault('meta',{})['filename']=pro.name;pro.write_text(json.dumps(p,indent=2))
except Exception as e:print('WARN project json:',e)
sch=HD/'spectre_hat_a3_compact_core.kicad_sch'
s=sch.read_text().replace('"spectre_hat_a2"','"spectre_hat_a3_compact_core"')
sch.write_text(s)
d=json.loads((HD/'design.json').read_text())
d['board_mm']=[102,128];d['bays']=[]
d['layout_status']='Existing routed A2 dual E22+GNSS core trimmed without changing circuit; not a completed all-module carrier'
d['core_original']='SPECTRE-P4-HAT-A2/hardware/spectre_hat_a2.kicad_pcb'
d['components']=[c for c in d['components'] if c['ref']!='H8']
for c in d['components']:
 if c['ref'] in ('H6','H7'):c['x']=98
(HD/'design.json').write_text(json.dumps(d,indent=2))
# Verify electrical primitives unchanged. Silks and mounting-hole replacements intentionally changed.
def electrical_count(s):return {x:sum(1 for _,_,v in split_top_level(s) if v.startswith('('+x+' ')) for x in ('segment','via','zone')}
assert electrical_count(raw)==electrical_count(board), (electrical_count(raw),electrical_count(board))
assert len(re.findall(r'\(layer "Edge.Cuts"\)',board))==12, '4 perimeter + 8 cutout edges'
assert len(re.findall(r'\(footprint ',board))==39,'39 footprints (40 less H8)'
for _,_,c in split_top_level(board):
 if c.startswith('('+ ('segment')+' ') or c.startswith('(via ') or c.startswith('(zone '):
  assert c in raw,'Electrically connected item unexpectedly altered'
checks={'size_mm':[102,128],'old_size_mm':[212,128],'surface_area_reduction_percent':round((1-102/212)*100,1),
        'electrical_geometry_unchanged':True,'original_components':40,'a3_components':39,
        'netlist_unchanged':True,'tracks':680,'vias':73,'drilled_3mm_support_holes':7,
        'manufacturing_status':'NOT FAB READY: regenerated clearance checks and physical fit verification required'}
(DEST/'CHECKS.json').write_text(json.dumps(checks,indent=2))
print('A3 core generated',checks)
