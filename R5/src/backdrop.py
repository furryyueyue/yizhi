"""Very distant painted relief for low camera horizons.
No measured profiles. The backdrop belongs only to the photographic set."""
from studio import *
def horizon(sc,group):
    # Two thin silhouette strips, farther than the entire exhibition. Exclude
    # them from the fill, indirect bounce and shadow rays. The same underlying
    # sky remains visible over the ridges in the window reflections.
    for layer,(radius,tint) in enumerate([(1291,(.704,.934,1.067)),(1025,(.445,.683,.739))]):
        mat=MATS['paper'].copy();mat.name='摄影棚 · 远岫 '+str(layer+1);mat['swatch']='haze'
        bs=mat.node_tree.nodes.get('Principled BSDF')
        bs.inputs['Base Color'].default_value=(.011,.012,.015,1)
        bs.inputs['Emission Color'].default_value=(*tint,1)
        bs.inputs['Emission Strength'].default_value=1.
        mat.diffuse_color=(*(min(1,a)for a in tint),1)
        MATS['haze']=mat
        b=Batch()
        def peak(t):
            t+=.971*layer
            r=.029+.011*cos(11*t)+.007*sin(7*t)+.0031*sin(91*t+sin(32*t))+.0021*cos(211*t)
            for f in (9,16,29):
                r+=.023*(.5+.5*sin(t*f+.873*cos(2*t)))**(6 if f==9 else 4)
            return radius*r*(1 if layer==0 else .493)
        for k in range(2881):
            t=tau*k/2880
            x=cos(t)*radius;y=sin(t)*radius
            b.v.extend([(x,y,-5),(x,y,peak(t))])
            j=k*2
            if j:b.face((j-2,j-1,j+1,j),'haze')
        ob=group.part('空中透视 · 远山 '+str(layer+1),b)
        ob.visible_shadow=False;ob.visible_diffuse=False;ob.visible_glossy=False
        ob.visible_transmission=False;ob.visible_volume_scatter=False
        ob.hide_select=True
        ob.hide_set(True)
        ob['studio_backing']=True
