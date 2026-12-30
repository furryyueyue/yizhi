"""Daylight composition. Broad relationships from the user's illustrated diagram.

Each architectural group has its own compositional proportions. The fictional
stage is elongated, with no coordinate conversion, street system or site data.
X is across the maquette, Y goes up the picture. Angles are in degrees.
"""
from math import sin,cos,pi,radians
BASE=(342,638)
DECK_BEVEL=(6,.475)
DRIVING=(-94.5,18.85,12.14)
CARS=[(-96.46,19.53,-17),(-21.8,-275.7,83)]
def silhouette(inset=0):
    """A soft six-sided book board with a diagonal cut, without real boundaries."""
    w,d=BASE[0]/2-inset,BASE[1]/2-inset
    point,angle=DECK_BEVEL
    p=[(-115+inset,-d),(point+inset*.245,-d),(w,-d+angle*(w-point-inset*.245)),(w,d),(-w,d),(-w,-140+inset*.21)]
    # Fillet the graphic outline by quadratic curves, independent of the model.
    out=[]
    for j,(x,y) in enumerate(p):
        radius=[19,14,16,19,22,22][j]-inset
        def cut(other):
            dx,dy=other[0]-x,other[1]-y
            k=radius/(dx*dx+dy*dy)**.5
            return (x+k*dx,y+k*dy)
        a,b=cut(p[j-1]),cut(p[(j+1)%len(p)])
        for i in range(15):
            t=i/14
            out.append(tuple(a[u]*(1-t)**2+p[j][u]*2*(1-t)*t+b[u]*t*t for u in range(2)))
    return out
HEROES={'A':(0,-181.5,37.5),'B':(-12,91,-90),'C':(83,174,0),'D':(90,24.5,0)}
HERO_NAMES={'A':'行政楼 · 门楼','B':'1、2 号教学楼 · 白廊','C':'乐膳坊 · 弧楼','D':'体育馆 · 风雨操场'}
# Three adjoining wings, a diagonal two-wing court and two studio blocks.
# Each family stores its own gallery count, free span and display label.
COURTS=[
    (-87,83,0,'trio',63,30,('3 号教学楼','4 号教学楼','5 号教学楼')),
    (-35,11,35,'pair',48,27,('6 号教学楼','7 号教学楼')),
    (-15.5,-45,16,'trade',50,26,('商贸楼','经管楼'))
]
SLABS=[
 ('R09','善信楼',-68,285,0,42,17,5,'frame'),
 ('R10','高职宿舍楼',-3,285,0,49.2,19,6,'loggia'),
 ('R11','善贤园',74,285,0,50.2,17,6,'balcony'),
 ('L2','珍膳坊',83,249,0,51.2,20.7,3,'dining'),
 ('L3','滋膳坊',-127,174,90,40,16.5,3,'dining'),
 ('N1','志德楼',83,214,0,47.4,10.3,3,'work'),
 ('U2','机电楼二',-4.8,-130,-7,52,14,4,'work'),
 ('U4','信息楼',102,-237,0,56,16,5,'glass'),
 ('W3','烹饪楼',-61,-230,0,47.3,12.55,4,'dining'),
 ('W2','机电楼一',-61,-252,0,47.3,11.9,3,'shed'),
 ('W1','汽车楼',-61,-274,0,47.3,12.16,3,'work'),
 ('W0','新能源汽车产教融合中心',-61,-296,0,48,13.4,3,'shed')
]
for j,(west,east) in enumerate((('善洁园','善思园'),('善雅园','善真园'),('善巧园','善和园'),('善静园','善悦园'))):
    for i,(x,title) in enumerate([(-74,west),(-4,east)]):
        no=(3,1)[i]+(j//2)*4+j%2
        SLABS.append(('R%02d'%no,title,x,154+j*32,0,
                      47.4 if i==0 else 48.5,12.6,6 if j%2==0 else 5,
                      'balcony' if (i+j)%2 else 'loggia'))
ARENA=(91,-89)
BALL=[(42.18+i*20.14,y)for y in (118,78)for i in range(6)]
VOLLEY=[(55.4+i*12.348,y)for y in (-182,-207)for i in range(7)]
FUTSAL=(148,-195)
OVAL=(-6.4,-94,1)
WATER=(-101,-42)
PAVILIONS=[(-88.3,-107.1,1.12),(-134.6,-34,.737)]
FAN=(-83.7,-60.7)
def pool(t,m=1):
    r=1+.067*sin(3*t+.47)+.124*sin(2*t-1.11)+.055*cos(5*t+1.29)
    return (WATER[0]+35*r*m*cos(t),WATER[1]+37*m*r*sin(t)+1.8*cos(t))
def banks(m=1,n=156):return [pool(i*2*pi/n,m)for i in range(n)]
def lower(t,m=1):
    r=1+.074*sin(5*t+.21)+.133*sin(2*t-.245)
    return (-100+34*r*m*cos(t),-123+63*m*r*sin(t))
def outer(m=1,n=146):return [lower(i*2*pi/n,m)for i in range(n)]
def island(t,m=1):
    r=1+.086*sin(3*t-.772)+.085*sin(2*t+.73)
    return (-100+23*r*m*cos(t),-123+47*r*m*sin(t))
def islet(m=1,n=128):return [island(i*2*pi/n,m)for i in range(n)]
def river(t):
    return (-151.7+4.301*sin(2*pi*t+.36)+2.615*sin(5*pi*t+.55)+53*t**5+5*(1-t)**9,302-605*t,5.841+1.982*sin(3*pi*t+1.2)+2.14*sin(7*pi*t)**2)
def ribbon(m=1,n=112):
    a=[river(i/n)for i in range(n+1)]
    return [(x-w*m,y)for x,y,w in a]+[(x+w*m,y)for x,y,w in reversed(a)]
def fixtures():
    import json
    from pathlib import Path
    f=Path(__file__).resolve().parents[1]/'assets'/'design'/'pavement.json'
    if not f.is_file():return []
    return json.loads(f.read_text('utf8'))['landscape']['furniture']
def context_rows():
    def rough(poly):return [[round(x,4),round(y,4)]for x,y in poly]
    return dict(furniture=fixtures(),extents=BASE,cut=DECK_BEVEL,shoulder=(-115,-140),training=DRIVING,cars=CARS,studies=HEROES,courts=COURTS,blocks=SLABS,field=ARENA,
                sports=BALL,volley=VOLLEY,mini=FUTSAL,oval=OVAL,pavilions=PAVILIONS,fan=FAN,
                ponds=[rough(banks(1.054,78)),rough(outer(1.021,88)),rough(ribbon(1.044,74))])
