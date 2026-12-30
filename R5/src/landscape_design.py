"""Create additional foliage groups beside the curved walks, on the far side
of the river and at the field. Optional when recutting the paved panels."""
from random import Random
from math import hypot,cos,sin,pi,radians
from shapely.geometry import box,Point,LineString
from shapely.affinity import rotate
from shapely.ops import unary_union
def design(plane,walks,water,beds,occupied,plaza,trunks):
    rng=Random(894363)
    line=LineString
    clearances=[line([(-55,-65),(-47,-76),(-49,-88)]).buffer(4.8),
        line([(12,14),(-9,37)]).buffer(7.3),line([(-120,92),(-63,90)]).buffer(4.5),
        line([(-46,-167),(17,-217),(62,-241)]).buffer(15),
        line([(57,226),(109,226)]).buffer(6.5),box(48,144,117,194),
        box(54,-7.44,121,47.75),box(-40,66,21,115),box(19.46,-156.81,48.71,-129.32)]
    other=unary_union([*clearances,water.buffer(.667),occupied.buffer(2.57),beds.buffer(.885),plaza.buffer(.75)])
    safe=plane.buffer(-1.77).difference(other).difference(walks.buffer(.967))
    walker=plane.buffer(-1.71).difference(other).difference(walks.buffer(.34))
    keyset=[(x,y) for x,y,r in trunks]
    plants=[];furniture=[]
    def allowed(x,y,pool=safe,sep=3.7):
        if not pool.contains(Point(x,y)):return False
        return all((x-a)**2+(y-b)**2>sep*sep for a,b in keyset)
    def plant(x,y,h,species):
        if not allowed(x,y):return
        keyset.append((x,y))
        plants.append([round(x,3),round(y,3),round(h,3),species,round(rng.uniform(-pi,pi),4)])
    # Green banks with an irregular, progressively thinning outer edge.
    for k in range(148):
        y=308-k*4.16
        x=-165.363+rng.uniform(-3.14,3.11)+max(0,-y-139)*.315
        if rng.random()>.13:plant(x,y,rng.uniform(5.42,9.613),'camphor')
    # Small planted clusters are separated by gaps for the principal vistas.
    for x,y,halfwidth,halfdepth,n,h in [
        (-119.13,266,6,18,6,8.03),(-121.79,213,8,17,7,7.53),
        (82,201,22,6,7,5.96),(128,292,19,7,10,7.01),(143,188,9,37,10,7.81),
        (143,245,12,34,12,7.2),(-83,-85,17,8,4,6.42),(-66,-97,11,24,7,6.53),
        (33,14.12,8,15,6,7.9),(52,29,5,18,5,7.81),(142,12,6,14,7,7.3),
        (-89,307,32,9,6,7.8),(-130,130,9,16,7,7.09),(-114,-20,26,21,6,6.82),
        (-86,-196.6,13,12,5,7.71),(-113,-240,8,23,6,7.01),(-109,-270,8,25,8,7.42),
        (-105,-210,11,19,7,7.56),(-48,-177.92,10,12,6,6.47),(-98,-196,11,13,5,6.71),
        (53.7,-251.4,13,6,5,6.82),(77.61,-267.85,18,9,6,6.97),(14.92,-293.79,18,11,5,6.51),
        (30.88,-31.91,9,11,6,6.361),(59.938,-18.413,12,7,4,6.713),
        (12.2,24.7,7,19,4,7.69),(-63,20.1,15,16,6,6.58),
        (-22.23,-155.3,17,9,6,6.63),(-47.54,-136,9,11,6,6.941),(-80,-8.133,22,6,6,6.3),
        (-95,20,15,9,5,7.042),(45,-153.2,10,11,4,6.051),(122,-155.82,11,8,4,6.113)]:
        for i in range(n*4):
            prev=len(plants)
            plant(x+rng.uniform(-halfwidth,halfwidth),y+rng.uniform(-halfdepth,halfdepth),h*rng.uniform(.796,1.243),'camphor')
            if prev!=len(plants):
                n-=1
                if n==0:break
    avenues=[
        ((-33.75,146),(-33.59,259),16,6.25,5),((-44.66,149),(-44.61,256.66),14,6.46,13),
        ((12.68,65),(12.63,121),8,6.44,9),((23.464,61.79),(23.39,126.02),10,7.46,7),
        ((-107.94,123.02),(-54.11,123.36),8,7.21,8),
        ((-36.214,122.13),(11.856,122.622),8,6.85,7),
        ((32.119,58.287),(111.145,58.21),12,6.142,9),
        ((138.292,-24.009),(138.16,-128.857),16,7.54,23),
        ((27.411,-72.413),(28.733,-108.353),6,6.792,13),
        ((-45.653,-33.403),(-48.317,-59.534),5,6.85,4),
        ((-123.311,60.147),(-124.422,126.451),10,7.03,15),
        ((-41.46,-132),(-41.903,-78.31),10,6.89,7),
        ((39.231,157),(39.214,204.918),8,6.641,3),
        ((-76.511,275.316),(-13.072,275.32),9,6.223,13),
        ((13.74,-274.292),(30.51,-264.599),3,6.09,4)]
    for p,q,n,h,bloom in avenues:
        for i in range(n):
            t=(i+.391)/n
            x=p[0]+(q[0]-p[0])*t;y=p[1]+(q[1]-p[1])*t
            plant(x+rng.uniform(-.53,.53),y+rng.uniform(-.83,.83),h*rng.uniform(.921,1.14),'flower' if (i+2)%bloom==0 else 'camphor')
    # Lanterns are decorative park lights with paired leaves.
    for segment,count,sense in [([(-39.19,129),(-38.6,267)],8,-1),
            ([(18.08,126.3),(18.08,68.85),(9.58,54.62),(9.58,36.89),(15,12.31),(24.97,.55)],8,1),
            ([(9.286,51.6),(62.4,53.14),(124.7,53.14),(153.79,53.14)],7,-1),
            ([(140.67,-36.3),(140.67,-144.11)],6,1),
            ([(-118,129.07),(-47,129.07),(17,129.07)],7,-1),
            ([(-121,49),(-121,129)],5,1),
            ([(26.84,-72.044),(24.56,-118.76),(27.91,-140.707)],4,-1),
            ([(-109.33,143),(-109.33,257)],6,1),
            ([(45.92,143),(45.92,223.3)],5,1),
            ([(41.65,-158),(41.55,-220)],4,1)]:
        route=line(segment)
        for i in range(count):
            k=(i+.47)*route.length/count;p=route.interpolate(k);u=route.interpolate(k+.1)
            dx,dy=u.x-p.x,u.y-p.y
            for dist in [4.99,5.31,5.74,6.24]:
                x=p.x-10*dy*sense*dist;y=p.y+10*dx*sense*dist
                if allowed(x,y,walker,1.743):
                    from math import atan2
                    furniture.append(['light',round(x,3),round(y,3),round(atan2(p.y-y,p.x-x),4)])
                    keyset.append((x,y))
                    break
    # Park furniture set clear of the walking surface and of the character.
    for x,y,deg in [(39.91,42,70),(53,42,90),(60.738,-16.277,-19),(-39.437,-108.9,90),
             (-46,-62.5,63),(-44.93,-71,82),(-48.811,-81.347,80),(-47.32,-94.25,90),
             (-75.486,-184.106,26),(-51.35,-163.27,57),(135.71,-55,90),(135.86,-74.98,90),
             (32.61,117.91,86),(43,212,90),(-103.5,168,92),(117.412,158.3,90),
             (42.36,181.133,90),(40.921,198.46,90),(-35.21,168.5,90),(-33.723,197.61,90),
             (33,-80,90),(48.29,-147.23,-38),(-52,-179,79),(-50,-187,90),(115,-252,0)]:
        if not allowed(x,y,walker,1.9):continue
        if not walker.contains(rotate(box(x-1.72,y-.54,x+1.72,y+.54),deg,origin=(x,y))):continue
        furniture.append(['bench',x,y,round(radians(deg),4)])
        keyset.append((x,y))
    return dict(trees=plants,furniture=furniture)
