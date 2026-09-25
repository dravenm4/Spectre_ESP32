from pathlib import Path
import pcbnew as k,json,xml.etree.ElementTree as E,re,collections
R=Path(__file__).resolve().parents[1];b=k.LoadBoard(str(R/'hardware/spectre_hat_a2.kicad_pcb'));d=json.loads((R/'hardware/design.json').read_text());xml=E.parse(R/'review/schematic.xml').getroot()
actual={(f.GetReference(),p.GetNumber()):p.GetNetname().lstrip("/") for f in b.GetFootprints() for p in f.Pads() if p.GetNetCode()}
schematic={(node.attrib['ref'],node.attrib['pin']):net.attrib['name'].lstrip('/') for net in xml.findall('./nets/net') for node in net.findall('node') if not net.attrib['name'].startswith('unconnected-')}
expected={(c['ref'],pin):net for c in d['components'] for pin,net in c['pins'].items()}
assert actual==expected,(set(actual.items())^set(expected.items()))
assert schematic==expected,(set(schematic.items())^set(expected.items()))
# Persist schematic paths, including root UUID, so Update PCB from Schematic can identify footprints.
sch=(R/'hardware/spectre_hat_a2.kicad_sch').read_text();root=re.search(r'\(uuid ([a-f0-9-]+)\)',sch).group(1)
for c in xml.findall('./components/comp'):
 f=next(f for f in b.GetFootprints() if f.GetReference()==c.attrib['ref']);f.SetPath(k.KIID_PATH('/'+root+'/'+c.findtext('tstamps')))
# Restore qualified footprint library IDs on the custom footprints.
for f in b.GetFootprints():
 fc=next(c for c in d['components'] if c['ref']==f.GetReference())
 f.SetFPID(k.LIB_ID('Spectre',fc['footprint'].split(':')[1]))
for ni in b.GetNetInfo().NetsByNetcode().values():
 if ni.GetNetCode() and not ni.GetNetname().startswith('/'):ni.SetNetname('/'+ni.GetNetname())
b.BuildConnectivity()
k.SaveBoard(str(R/'hardware/spectre_hat_a2.kicad_pcb'),b)
result={'connected_pin_net_comparisons':len(expected),'schematic_equals_pcb':True,'pcb_equals_design_json':True,'physical_hardware_tested':False,'erc_run':False}
(R/'review/netlist-check.json').write_text(json.dumps(result,indent=2));print(result)
