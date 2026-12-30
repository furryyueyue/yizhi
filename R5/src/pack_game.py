"""Make a self-contained, offline playable daylight campus. No web libraries."""
import sys,base64,zlib,io,json,argparse,hashlib,struct
from pathlib import Path
from PIL import Image,features
sys.dont_write_bytecode=True
from pack_geometry import read_drawing
from bake_sun import atlas
from distance_trees import create as plant_levels
SRC=Path(__file__).resolve().parent
ROOT=SRC.parent
CARDS={'A':'X08_Gates','B':'04_Court','C':'07_Crescent','D':'09_Hall',
       'P':'X12_Park','K':'X03_Teaching','R':'X04_Living','W':'X07_Craft',
       'S':'X05_Field','H':'X10_Ball','L':'X06_Oval','V':'X19_Volley','N':'X21_Halls','T':'X20_Diagonal','E':'11_Dining','F':'13_Classroom'}
def encode(data):return base64.b64encode(data).decode('ascii')
def picture(path,width,quality=84):
    with Image.open(path) as src:
        im=src.convert('RGB')
        im.thumbnail((width,width),Image.Resampling.LANCZOS)
        buf=io.BytesIO()
        im.save(buf,format='WEBP',quality=quality,method=4)
        return 'data:image/webp;base64,'+encode(buf.getvalue())
def geom(model,code,transport=None):
    if transport:
        packed=transport.read_bytes()
        raw=zlib.decompress(packed)
        head=json.loads(raw[4:4+struct.unpack('<I',raw[:4])[0]])
    else:
        head,raw=read_drawing(model)
        packed=zlib.compress(raw,8)
    assert head['hash']==hashlib.sha256(model.read_bytes()).hexdigest()
    assert list(head['instances'])==[code]
    print(code,head['triangles'][code],'triangles',len(packed),'bytes')
    return encode(packed)
def sources(campus):
    return {'X':campus/'Yizhi-Campus-R5.glb',
      'E':ROOT/'models'/'individual'/'E-Dining-fiction.glb',
      'F':ROOT/'models'/'individual'/'F-Classroom-fiction.glb'}
def pack(target,campus,renders,cache):
    if not features.check('webp'):raise RuntimeError('Pillow with WebP support is required.')
    page=(SRC/'play.html.in').read_text(encoding='utf-8')
    for k,f in [('CSS','play.css'),('VERT','play.vert'),('FRAG','play.frag'),
         ('ACTORVERT','play_actor.vert'),('ACTORFRAG','play_actor.frag'),
         ('SKYVERT','play_sky.vert'),('SKYFRAG','play_sky.frag')]:
        page=page.replace('@@'+k+'@@',(SRC/f).read_text(encoding='utf-8'))
    lib='\n'.join((SRC/f).read_text(encoding='utf-8')for f in ['play_logic.js','campus_walk.js','studio_gl.js','play_render.js','play.js'])
    page=page.replace('@@APP@@',lib)
    page=page.replace('@@COVER@@',picture(ROOT/'play'/'Postcard.png',2048,92))
    cards={k:picture((campus/'renders' if f[0]=='X' else renders)/(f+'.png'),500) for k,f in CARDS.items()}
    page=page.replace('@@CARDS@@',json.dumps(cards,separators=(',',':')))
    settings=(campus/'exhibit.json').read_text(encoding='utf8').strip()
    assert '</' not in settings
    page=page.replace('@@PLAN@@',settings)
    page=page.replace('@@WALKER@@',encode(zlib.compress((ROOT/'play'/'Xiaoyan.glb').read_bytes(),9)))
    for code,model in sources(campus).items():
        transport=cache/(code+'.z') if cache else None
        encoded=geom(model,code,transport)
        if code=='X':
            sun=atlas(base64.b64decode(encoded,validate=True),cache)
            page=page.replace('@@SUN@@',encode(sun))
            page=page.replace('@@PLANTS@@',encode(plant_levels(model,cache)))
        page=page.replace('@@'+code+'DATA@@',encoded)
    assert '@@' not in page and 'src="http' not in page and 'href="http' not in page
    target.parent.mkdir(exist_ok=True,parents=True)
    target.write_text(page,encoding='utf-8')
    print('Offline play:',target.name,target.stat().st_size,'bytes')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--output',type=Path,default=ROOT/'Yizhi-Daylight-Play.html')
    p.add_argument('--campus',type=Path,default=ROOT/'campus')
    p.add_argument('--renders',type=Path,default=ROOT/'renders')
    p.add_argument('--cache',type=Path,help='Optional X.z, E.z, F.z already made from the same files by pack_geometry.py')
    a=p.parse_args()
    pack(a.output,a.campus,a.renders,a.cache)
