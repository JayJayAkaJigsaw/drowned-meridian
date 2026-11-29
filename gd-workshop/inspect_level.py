"""Inspect GDShare single-level exports; optionally render an editor-space crop."""
import argparse, base64, gzip, json, tempfile
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DB = ROOT/'silk-and-cinder/tools/simulator/gdgen/data/objects_2.2081.json'

def unpack(text):
    return gzip.decompress(base64.urlsafe_b64decode(text.strip()+'==='))
def fields(node):
    return {k.text:v for k,v in zip(node[::2],node[1::2])}
def pairs(record):
    tokens=record.split(',')
    return dict(zip(tokens[::2],tokens[1::2]))
def load(path):
    source=path.read_bytes()
    xml=source if source.lstrip().startswith(b'<') else unpack(source.decode('ascii'))
    node=ET.fromstring(xml)
    if node.tag=='plist':node=node.find('dict')
    data=fields(node)
    if 'root' in data:node=data['root'];data=fields(node)
    raw=unpack(data['k4'].text).decode('ascii')
    header,*records=raw.rstrip(';').split(';')
    return node,data,pairs(header),[pairs(r) for r in records if r]
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('input',type=Path);p.add_argument('--crop',type=float,nargs=2,metavar=('LEFT','CENTER_Y'))
    p.add_argument('--out',type=Path);p.add_argument('--atlas',type=Path)
    args=p.parse_args()
    node,data,h,objects=load(args.input)
    db=json.loads(DB.read_text())['objects']
    counts=Counter(db.get(o['1'],{}).get('type','unknown') for o in objects)
    print(json.dumps(dict(name=data['k2'].text,objects=len(objects),song=data.get('k45',ET.Element('i')).text,
                          offset=h.get('kA13','0'),groups=len({g for o in objects for g in o.get('57','').split('.') if g}),
                          classes=counts.most_common(12)),ensure_ascii=False))
    if args.crop:
        if not args.out:p.error('--crop requires --out')
        from preview_engine import ExportScene,CLASSES
        for k,v in db.items():
            frame=v.get('frame') or ''
            if frame.endswith('_001.png'):CLASSES[int(k)]=frame[:-8]
        with tempfile.TemporaryDirectory() as d:
            ref=Path(d)/'preview.gdlvl';root=ET.Element('plist');root.append(node)
            ref.write_bytes(base64.urlsafe_b64encode(gzip.compress(ET.tostring(root))))
            scene=ExportScene(ref,args.atlas);x,y=args.crop
            scene.frame(scene.time(x+150),(960,540),left=x,center_y=y).save(args.out)
