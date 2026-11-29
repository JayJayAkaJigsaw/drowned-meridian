"""Rebuild both Geometry Dash exports from the scene score."""
import xml.etree.ElementTree as ET
from engine import BASE, Level, Score, PALETTES, legacy
NAME = 'Silk and Cinder'

def write_level(level,score,folder):
    folder.mkdir(parents=True,exist_ok=True)
    colors='|'.join(legacy.color_entry(i,c) for i,c in level.channels.items())
    header={'kS38':colors,'kA2':0,'kA3':0,'kA4':0,'kA6':13,'kA7':8,
            'kA13':score.offset,'kA15':0,'kA16':1,'kA17':1,'kA18':0,'kA22':0,'kA57':1}
    raw=(';'.join([legacy.record(header),*(legacy.record(o) for o in level.objects)])+';').encode()
    root=ET.Element('plist',version='1.0',gjver='2.0')
    data=ET.SubElement(root,'dict')
    for key,tag,value in [
        ('kCEK','i',4),('k2','s',NAME),('k3','s',legacy.b64(b'Follow a silk thread from a glasshouse to first flight.')),
        ('k4','s',legacy.zip_string(raw)),('k8','i',0),('k13','t',None),('k16','i',1),
        ('k17','i',22),('k21','i',2),('k23','i',3),('k45','i',score.song),('k48','i',len(level.objects)),
        ('k50','i',51),('kI6','d',None)]:
        ET.SubElement(data,'k').text=key
        node=ET.SubElement(data,tag)
        if value is not None: node.text=str(value)
    path=folder/(NAME+'.gdlvl')
    path.write_text(legacy.zip_string(ET.tostring(root,encoding='utf-8',xml_declaration=True)))
    root.remove(data)
    container=ET.SubElement(root,'dict')
    ET.SubElement(container,'k').text='root'
    container.append(data)
    (folder/(NAME+'.gmd')).write_bytes(b'<?xml version="1.0"?>'+ET.tostring(root,encoding='utf-8'))
    assert legacy.read_level(path)[3].encode()==raw
    return path

def build():
    import gameplay, scenery, structures, effects
    score, level = Score(), Level()
    gameplay.build(level,score)
    scenery.build(level,score)
    scenery.silk_canopy(level,score)
    structures.build(level,score)
    for i,t in enumerate(score.bounds[1:-1],1):
        for channel,hexcode in enumerate(PALETTES[i],10):
            level.change(score.x(t),channel,hexcode,1.65)
        level.change(score.x(t),1000,PALETTES[i][0],1.65)
    effects.build(level,score)
    level.trigger(3600,score.x(score.end),{})
    return level,score

if __name__=='__main__':
    level,score=build()
    print(write_level(level,score,BASE/'release'),len(level.objects))
