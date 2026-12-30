"""Package a fully local HTML gallery + 3D viewer. Requires Python 3.10+ and Pillow."""
import sys,json,base64,zlib,io,struct,html,hashlib,argparse,tempfile
from pathlib import Path
from PIL import Image,features
sys.dont_write_bytecode=True
from campus_book import BOOK,CATEGORIES
from pack_geometry import pack

SRC=Path(__file__).resolve().parent
ROOT=SRC.parent

def viewer(model,renders,target,transport=None,limit=1536,quality=85,campus=None,xtransport=None):
    campus=campus or ROOT/'campus'
    xmodel=campus/'Yizhi-Campus-R5.glb'
    if not xtransport:
        with tempfile.TemporaryDirectory(prefix='white-x-') as d:
            f=Path(d)/'embedded.z'
            pack(xmodel,f)
            xgeometry=f.read_bytes()
    else:xgeometry=xtransport.read_bytes()
    rawx=zlib.decompress(xgeometry)
    index=json.loads(rawx[4:4+struct.unpack('<I',rawx[:4])[0]])
    assert index['hash']==hashlib.sha256(xmodel.read_bytes()).hexdigest()
    del rawx
    if not features.check('webp'):raise RuntimeError('Pillow with WebP support is required.')
    if not transport:
        with tempfile.TemporaryDirectory(prefix='white-view-') as d:
            f=Path(d)/'embedded.z'
            pack(model,f)
            geometry=f.read_bytes()
    else:geometry=transport.read_bytes()
    raw=zlib.decompress(geometry)
    info=json.loads(raw[4:4+struct.unpack('<I',raw[:4])[0]])
    assert info['hash']==hashlib.sha256(model.read_bytes()).hexdigest()
    assert set(info['triangles'])==set(CATEGORIES)-{'X'}
    del raw
    template=(SRC/'viewer.html.in').read_text(encoding='utf-8')
    figures=[]
    for j,(key,code,title,caption) in enumerate(BOOK):
        path=(campus/'renders' if code=='X' else renders)/(key+'.png')
        with Image.open(path) as src:
            im=src.convert('RGB')
            im.thumbnail((limit,limit),Image.Resampling.LANCZOS)
            matte=im.getpixel((4,4))
            # A single contained RGB image per plate serves both display and filmstrip.
            out=io.BytesIO()
            im.save(out,format='WEBP',quality=quality,method=4)
            data=base64.b64encode(out.getvalue()).decode('ascii')
        name=html.escape(title,quote=True)
        current=' class="current"' if j==0 else ''
        figures.append(f'<figure{current} data-group="{code}" data-key="{key}" data-title="{name}" data-matte="#{matte[0]:02x}{matte[1]:02x}{matte[2]:02x}">'
             +f'<img decoding="async" alt="{name}" width="{im.width}" height="{im.height}" src="data:image/webp;base64,{data}">'
             +f'<figcaption>{html.escape(caption)}</figcaption></figure>')
    for k,filename in (('CSS','viewer.css'),('ORBIT','orbit.js'),('VERTEX','orbit.vert'),('FRAGMENT','orbit.frag'),('APP','viewer.js')):
        piece=(SRC/filename).read_text(encoding='utf-8')
        if k=='ORBIT':piece=(SRC/'studio_gl.js').read_text(encoding='utf-8')+'\n'+piece
        template=template.replace('@@'+k+'@@',piece)
    template=template.replace('@@SECTIONS@@',json.dumps(CATEGORIES,ensure_ascii=False,separators=(',',':')))
    template=template.replace('@@FIGURES@@','\n'.join(figures))
    template=template.replace('@@MESH@@',base64.b64encode(geometry).decode('ascii'))
    template=template.replace('@@XCAMPUS@@',base64.b64encode(xgeometry).decode('ascii'))
    assert '@@' not in template and 'src="http' not in template
    target.parent.mkdir(exist_ok=True,parents=True)
    target.write_text(template,encoding='utf-8')
    print('Offline viewer:',target.name,target.stat().st_size,'bytes,',len(figures),'plates')
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--model',type=Path,default=ROOT/'models'/'Yizhi-Daylight.glb')
    ap.add_argument('--renders',type=Path,default=ROOT/'renders')
    ap.add_argument('--output',type=Path,default=ROOT/'Yizhi-Daylight-Offline.html')
    ap.add_argument('--transport',type=Path,help='Reuse an existing pack_geometry.py stream from the same GLB.')
    ap.add_argument('--width',type=int,default=1536);ap.add_argument('--quality',type=int,default=85)
    ap.add_argument('--campus',type=Path,default=ROOT/'campus')
    ap.add_argument('--xtransport',type=Path)
    a=ap.parse_args();viewer(a.model,a.renders,a.output,a.transport,a.width,a.quality,a.campus,a.xtransport)
