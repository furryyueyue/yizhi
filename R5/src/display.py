"""Curated arrangement of six independent models on separate plinths.
The compositional offsets and scales below refer only to an exhibition table.
"""
from studio import *

# Translation (centre of each plinth), scale and rotation on the studio table.
DISPLAY={
    'A':((-45.22,36.27),.578,0,(-3.50,-.970)),
    'B':((10.636,36.27),.879,0,(0,1.10)),
    'C':((-51.376,-31.083),.912,0,(0,-4.17)),
    'D':((4.482,-31.083),.895,0,(0,-.68)),
    'E':((55.508,36.27),2.885,0,(0,0)),
    'F':((55.508,-31.083),3.252,0,(0,0)),
}
def transform(letter,bed):
    (x,y),s,a,(cx,cy)=DISPLAY[letter]
    return (x-cx*s,y-cy*s,s*bed-1.20),radians(a),s
def assemble(scene,pieces,beds):
    coll=bpy.data.collections.new('00 / 六座独立展台 · Exhibition')
    scene.collection.children.link(coll)
    for key,root in pieces.items():
        pos,a,s=transform(key,beds[key])
        o=attach(coll,bpy.data.objects.new(key+' / '+root.o.name.split(' · ',1)[-1]+' · 展示引用',None),pos=pos,a=a,scale=s)
        o.instance_type='COLLECTION';o.instance_collection=root.c
        o.empty_display_size=.14
        o['edit_in_scene']=key
