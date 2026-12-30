"""Optional host-side tool to re-cut the ground-design mesh after moving plant beds.

This program uses only local space in the new exhibition model. Nothing here
comes from geodata, orthophotos, GPS, or a measured path. An intermediate
inventory from the P layer captures only the synthetic planters/plaza solids.
"""
from pathlib import Path
import argparse,sys,math,json
sys.dont_write_bytecode=True
from math import cos,sin,radians,hypot,tau,ceil,pi
import shapely as shp
from shapely.geometry import Polygon,LineString,Point,box
from shapely.affinity import rotate
from shapely.ops import unary_union as union
from check_groups import groups
import campus_layout as L

ROOT=Path(__file__).resolve().parent.parent
def tidy(shape):
    return shp.set_precision(shp.make_valid(shape),.001).simplify(.009,preserve_topology=True)
def plaque(x,y,w,d,t=0):
    return rotate(box(x-w/2,y-d/2,x+w/2,y+d/2),t,origin=(x,y))
def polygons(geo):
    if geo.is_empty:return
    if geo.geom_type=='Polygon':yield geo
    elif hasattr(geo,'geoms'):
        for g in geo.geoms:yield from polygons(g)
def clean(geo,minimum=.052):
    return union([p for p in polygons(geo) if p.area>minimum])
def pavement(inventory,thumb=None):
    trunks=inventory['trunks']
    beds=tidy(union([Polygon(b) for b in inventory['beds']]+[Point(x,y).buffer(r+.537,quad_segs=5) for x,y,r in trunks]))
    plazas=tidy(union([Polygon(b) for b in inventory['plaza']]))
    footprint=union([plaque(*q) for tag,q in groups() if tag!='practice']+
      [Point(*L.DRIVING[:2]).buffer(L.DRIVING[2]+.39),plaque(92,118,121.9,37.35),plaque(92,78,121.9,37.35),
       LineString([(91,-56.2),(91,-121.8)]).buffer(43.33),plaque(42.45,-89,10.82,57),plaque(91,26,37.76,44.53)])
    water=tidy(union([Polygon(L.banks(1.10)),Polygon(L.outer(1.062)),Polygon(L.ribbon(1.15))]))
    limit=Polygon(L.silhouette(2.94))
    exclusions=union([beds.buffer(.033,quad_segs=2),footprint.buffer(.099),water.buffer(.064,quad_segs=3)])
    # Splayed ribbons and offset courts. These are composed as a scene for
    # the player character rather than copied real streets.
    widths=[[],[]];joints=[];drain=[];edgepins=[]
    def lane(width,*points,walk=False,center=False):
        a=LineString(points)
        widths[int(walk)].append(a.buffer(width/2,quad_segs=9,join_style='round',cap_style='round'))
        gap=3.57 if walk else 5.08
        n=max(1,round(a.length/gap))
        for j in range(1,n):
            t=a.length*j/n
            p=a.interpolate(t);q=a.interpolate(t+.023)
            h=math.atan2(q.y-p.y,q.x-p.x)
            dx=-sin(h)*(width*.499);dy=cos(h)*(width*.499)
            joints.append(LineString([(p.x+dx,p.y+dy),(p.x-dx,p.y-dy)]))
        if center:joints.append(a)
    def path(w,*pts):lane(w,*pts,walk=True)
    def pad(x,y,w,d,t=0):widths[1].append(plaque(x,y,w,d,t).buffer(.201))
    lane(8.56,(-121,129.07),(-47,129.07),(17,129.07),(29,141.17),(110,141.17),(123.63,146.2),center=True)
    lane(8.35,(-120,45),(-121,129),(-109.33,143),(-109.33,258),(-106,268),(12,268.7),(23.2,266),center=True)
    lane(7.53,(-39.19,129.32),(-38.6,268.38),center=True)
    lane(7.68,(-40,268.28),(-39.98,300.7),(25.2,300.7),(36.79,299.23),(106,299.23))
    lane(8.42,(23,131.6),(27.3,155.1),(25.09,187.04),(24.86,231.12),(25.416,267.3),(27.13,300.96),center=True)
    lane(6.44,(45.92,143),(45.92,223.3),(49.92,231.06),(50.79,267.05),(26.1,269.51))
    lane(6.92,(28.75,268),(101.19,268),(112.4,263),(124.71,250.83),(124.71,161.11),(122.95,144.72),(116.64,141.03))
    for x in (-74,-4):
        for y in (144.18,176.25,208.52,240.71):
            path(2.87,(x-32.12,y),(x+28.31,y))
            path(2.19,(x-1.333,y),(x-1.333,y+2.36))
        for y in (164.39,196.19,228.44,259.53):path(2.2,(x-30.5,y),(x+28.67,y))
    for x in (-67,-2,74):path(3.25,(x,267.31),(x,273.6))
    path(4.8,(22,200.14),(122.03,200.14))
    path(4.3,(45.87,230.23),(123.38,230.23))
    path(3.88,(45.3,148.91),(68.1,148.91),(81,148.1),(113,148.1),(124.8,153.8))
    path(3.2,(-125.89,146),(-123,139.14),(-112,139.3))
    lane(7.26,(-43.625,130.498),(-43.625,67.4),(-42.14,57.83),(-42.14,43.18),(-48.05,37.92))
    lane(8.56,(18.08,129.42),(18.08,68.85),(9.58,54.62),(9.58,36.89),(15.1,12.31),(24.97,.55),(25.91,-20.7),(26.8,-41.91),(26.84,-72.044),(22.81,-97.015),(24.56,-118.76),(27.91,-140.707),(39.839,-154.91),(42.15,-177),(41.45,-220.16),center=True)
    lane(7.5,(-121,42.72),(-118.1,36.79),(-74.13,36.79),(-64.58,35.464),(-55.07,31.39),(-46.43,37.74),(-33.17,44.23),(-15.42,48.38),(9.975,49.59))
    lane(8.41,(9.286,51.6),(62.4,53.14),(124.7,53.14),(153.79,53.14),(154.63,4.1),(148.87,-14.66),(140.67,-36.3),(140.67,-144.11),(148.031,-165.29),center=True)
    lane(6.38,(26.22,.012),(48,-9.67),(74.1,-8.65),(117.18,-8.55),(149.32,-12.43))
    path(4.1,(17.58,96.84),(31.18,96.84),(46.5,98.27),(150.14,98.27))
    path(3.07,(-120.07,67.476),(-44.76,67.476))
    path(3.07,(-120.07,97.217),(-43.76,97.217))
    path(3.41,(-87.2,36.61),(-88.28,40.52))
    path(3.66,(-39.4,91),(17.91,91))
    path(2.79,(-36.6,61.38),(-19.11,61.38),(16.71,61.38))
    path(3.94,(29.61,52.9),(43.42,37),(44.08,3.56),(40.16,-5.97))
    path(4.83,(67.12,-7.71),(67.12,49.81))
    path(4.14,(118.01,-8.81),(118.01,51.97))
    path(4.31,(38,1.03),(68.17,1.03),(110.45,1.03),(127.41,-8.23))
    path(3.37,(135.91,47.31),(135.85,-10.45))
    path(4.16,(123.01,53.69),(124.78,35.1),(123.8,4.28),(123.48,-6.94))
    # A broad bend between the rotating teaching studios and the lake.
    lane(6.59,(-72.61,36.01),(-79.44,25.17),(-77.14,13.38),(-65.44,-1.997),(-55.43,-17.43),(-51.76,-29.27),(-49.78,-40.318),(-43.19,-56.842),(-38.334,-76.01),(-38.839,-118.924),(-35.84,-135.69),(-23.61,-151.18),(-21.161,-162.166))
    path(4.22,(-79.94,26.97),(-87.2,30.5),(-101.93,31.243),(-112.17,26.095),(-116.87,36.68))
    path(3.36,(-64,-.26),(-60,7.1),(-47.32,15.192),(-26.62,29.45),(-20.31,38.72),(-24.26,45.47))
    path(3.88,(-52.02,-26.873),(-42.18,-24.99),(-22.12,-10),(3.27,8.52),(12.02,15.65))
    path(4.04,(-48.91,-38.625),(-26.07,-21.364),(-9.01,-15.24),(14.79,-5.06),(25.12,-4.423))
    path(3.14,(-44.391,-66.86),(-22.712,-70.103),(19.726,-59.061),(26.16,-53.271))
    path(3.42,(-37.21,-115.28),(-21.78,-115.28),(16.433,-115.28),(24.51,-117.17))
    path(3.75,(-38.27,-132.02),(-31.67,-139.3),(-15.487,-144.034),(2.997,-145.981),(22.7,-148.367),(32.29,-145.323))
    path(3.37,(-54.19,-26.74),(-66.22,-14.76),(-72.96,-11.275),(-91.686,2.03),(-118.901,2.12),(-126.94,-4.971),(-136.77,-18.197),(-140.856,-40.4),(-137.394,-60.78),(-129.382,-71.652),(-130.801,-82.099))
    path(2.993,(-137.45,-58),(-133.4,-80.969),(-135.94,-108.662),(-138.38,-139.703),(-134.039,-158.991),(-119.107,-176.616),(-108.71,-186.861),(-95.48,-191.223),(-81.16,-189.89),(-68.74,-180.004),(-62.32,-160.444),(-57.59,-135.924),(-54.838,-121.335),(-44.98,-116.94),(-38.7,-114.033))
    path(3.66,(-43.411,-57.24),(-50.47,-75.19),(-53.03,-90.97),(-52.97,-108.05),(-50.286,-122.06),(-44.56,-137.39),(-29.82,-150.43))
    path(3.39,(-58.4,-133.292),(-58.377,-154.66),(-59.757,-169.65),(-58.093,-186.256),(-54.687,-191.42),(-41.867,-198.23))
    lane(6.344,(-108.551,-188.22),(-84.28,-201.79),(-68.09,-206.68),(-40.39,-203.47),(-26.39,-181.79),(-18.732,-165.328),(1.05,-153.37),(21.52,-147.29),(32.971,-145.69))
    lane(6.96,(-32.15,-207.94),(-31.81,-224.637),(-32.635,-265.636),(-32.866,-299.01),(-43.35,-306.35),(-88.61,-306.36),(-88.5,-226.39),(-83.94,-211.464),(-74.38,-207.43))
    lane(6.37,(-34.308,-221.67),(-11.14,-231.81),(19.4,-252.057),(26.066,-266.442),(33.03,-274.761),(56.15,-259.831),(81.54,-252.707))
    lane(6.832,(38.8,-224.12),(48.364,-223.36),(64.66,-222.514),(90.15,-222.076),(126.16,-222.33),(137.17,-224.61),(137.93,-244.72),(125.5,-250.336),(98.76,-251.17),(74.07,-251.37))
    path(3.92,(72.496,-251.25),(71.79,-225.95))
    path(4.13,(-32.2,-297.17),(-11.9,-292.812),(13.96,-281.09),(29.94,-273.96))
    path(3.53,(-19.633,-291.313),(-19.133,-271.984),(-25.114,-263.03),(-30.52,-261.69))
    for y in (-219.48,-241.17,-263.15,-285.55):
        path(3.04,(-89.531,y+.303),(-32.86,y+.303))
    # Forecourt diagonal, promenade and cool grey stair apron.
    def fore(x,y):
        gx,gy,ga=L.HEROES['A'];t=radians(ga)
        return (gx+x*cos(t)-y*sin(t),gy+x*sin(t)+y*cos(t))
    lane(7.174,fore(-51.509,-20.3),fore(-44.804,-44.91),fore(-31.251,-55.871),fore(-4.416,-57.41),fore(13.57,-57.434),fore(32.86,-42.096),fore(50.23,-32.661))
    path(5.44,fore(3.3,-56.19),fore(3.3,-72.697),fore(-11.392,-75.461),fore(-25.18,-72.482))
    path(5.52,fore(-44.75,-16.08),fore(-25.69,-11.82),fore(3.27,-10.18),fore(37,-13.09),fore(45.814,-24.51))
    pad(*fore(-1.2,-10.77),26,7.13,37.5)
    pad(*fore(.4,-62.82),18.753,13.59,37.5)
    path(4.31,(33.03,-124.298),(40.63,-128.797),(53.67,-148.411),(68.591,-159.491),(95.019,-166.901),(141.86,-165.951))
    path(4.189,(41.87,-169.298),(58.54,-167.441),(77.04,-167.441),(141.391,-167.441))
    path(3.508,(133.163,-224.093),(133.24,-167.88))
    path(3.88,(34.72,-143.485),(34.716,-120.451),(34.888,-57.251),(36.01,-34.24),(50.109,-15.901),(74.39,-9.29))
    path(4.64,(107.88,-8.45),(128.678,-19.03),(138.653,-37.631))
    path(3.99,(49.77,-40.223),(42.18,-44.293),(36.48,-59.65))
    primary=clean(tidy(union(widths[0]).buffer(1.05,quad_segs=6).buffer(-1.05,quad_segs=6)))
    secondary=clean(tidy(union(widths[1]).buffer(.82,quad_segs=5).buffer(-.82,quad_segs=5)))
    allp=clean(tidy(union([primary,secondary]).buffer(.682,quad_segs=4).buffer(-.682,quad_segs=4).intersection(limit).difference(exclusions).difference(plazas.buffer(-.147))),.84)
    major=clean(tidy(allp.intersection(primary)))
    minor=clean(tidy(allp.difference(major)))
    # Do not raise vertical kerbs across entrances or sport edges.
    outer=allp.boundary.difference(plazas.buffer(.34)).difference(footprint.buffer(.57)).difference(beds.buffer(.34))
    rim=clean(tidy(outer.buffer(.208,quad_segs=3).difference(allp).intersection(limit).difference(exclusions).difference(plazas)),.054)
    strip=clean(tidy(outer.buffer(.176,quad_segs=2).intersection(allp)),.033)
    ps=[j.buffer(.0178,cap_style='flat',quad_segs=1) for j in joints]
    cuts=clean(shp.set_precision(union(ps).intersection(allp.buffer(-.167,quad_segs=2)),.001),.001)
    summary=dict(design='daylight • stage 05',concreteArea=round(major.area,2),sidewalkArea=round(minor.area,2),kerbArea=round(rim.area,2),jointIslands=len(list(polygons(cuts))),
        checkedTrunks=len(trunks),trunkIntersect=sum(allp.contains(Point(x,y)) for x,y,r in trunks),
        buildingOverlap=round(allp.intersection(footprint).area,3),waterOverlap=round(allp.intersection(water).area,3))
    assert summary['trunkIntersect']==0 and summary['buildingOverlap']==0 and summary['waterOverlap']==0,summary
    print(summary)
    if thumb:
        from PIL import Image,ImageDraw
        scale=2.2
        img=Image.new('RGB',(round(350*scale),round(650*scale)),'#fffff9')
        pen=ImageDraw.Draw(img)
        def fill(parts,col):
            for poly in polygons(parts):
                def seq(ex):return [((x+175)*scale,(325-y)*scale)for x,y in ex.coords]
                pen.polygon(seq(poly.exterior),fill=col)
                for ring in poly.interiors:pen.polygon(seq(ring),fill='#dce4b0')
        for q,c in [(limit,'#dce4b0'),(water,'#5b9f9c'),(beds,'#618140'),(plazas,'#ada7a0'),(footprint,'#b75c37'),(major,'#556071'),(minor,'#909aa3'),(cuts,'#f3f4ef')]:fill(q,c)
        img.save(thumb)
    def layer(geo,title,key,z,edges=False):
        points={};trips=[];boundary=set()
        # Shared vertices across faces, consistent winding and exposed rims.
        def index(x,y):
            p=(round(x*10000),round(y*10000))
            return points.setdefault(p,len(points))
        for q in polygons(geo):
            for face in shp.constrained_delaunay_triangles(q).geoms:
                if face.area<.000001:continue
                tri=[index(x,y)for x,y in list(face.exterior.coords)[:-1]]
                if len(set(tri))<3:continue
                if not face.exterior.is_ccw:tri.reverse()
                trips.append(tri)
                if edges:
                    for a,b in zip(tri,tri[1:]+tri[:1]):
                        if (b,a) in boundary:boundary.remove((b,a))
                        else:boundary.add((a,b))
        print('surface',key,len(points),len(trips),len(boundary))
        return dict(title=title,material=key,area=round(geo.area,3),z=z,xy=list(points),triangles=trips,edges=sorted(boundary))
    from landscape_design import design
    settings=design(limit,allp,water,beds,footprint,plazas,trunks)
    summary['newTrees']=len(settings['trees'])
    summary['lights']=sum(o[0]=='light' for o in settings['furniture'])
    summary['benches']=sum(o[0]=='bench' for o in settings['furniture'])
    summary['blossoms']=sum(o[3]=='flower' for o in settings['trees'])
    print('garden',summary)
    return dict(landscape=settings,summary=summary,surfaces=[
        layer(major,'01 浅灰水泥路','road',.0201,True),layer(minor,'02 支路与人行铺面','walk',.0207,True),
        layer(rim,'03 低矮缘石','kerb',.0915,True),layer(strip,'04 路缘压边','band',.0237),
        layer(cuts,'05 混凝土切缝','joint',.0262)])

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('inventory',type=Path)
    p.add_argument('--dest',type=Path,default=ROOT/'assets'/'design'/'pavement.json')
    p.add_argument('--thumb',type=Path)
    a=p.parse_args()
    out=pavement(json.loads(a.inventory.read_text(encoding='utf8')),a.thumb)
    a.dest.parent.mkdir(exist_ok=True,parents=True)
    a.dest.write_text(json.dumps(out,ensure_ascii=False,separators=(',',':'))+'\n',encoding='utf8')
