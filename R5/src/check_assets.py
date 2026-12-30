"""Verify render plates and the offline gallery against the actual Blender GLB.
The checks read the shipped files; they do not silently regenerate them.
"""
from pathlib import Path
import argparse,sys,base64,hashlib,io,json,re,struct,zlib
from array import array
from PIL import Image,ImageStat,ImageChops
sys.dont_write_bytecode=True
from catalog import PLATES
from campus_book import BOOK,CAMPUS
from print_campus import specification
from pack_game import CARDS,picture as card_image
from make_guide import picture as small_image,ENTRIES
ROOT=Path(__file__).resolve().parents[1]
def digest(f):
    with Path(f).open('rb') as file:
        h=hashlib.sha256()
        for q in iter(lambda:file.read(1048576),b''):h.update(q)
    return h.hexdigest()
def scene_check(data,embedded):
    """Compare decoded linear RGBs and evaluate four affine probes per mesh.
    Quaternion-vector rotation here is independent of pack_geometry.matrix.
    """
    mats=embedded['materials']
    assert 0<len(mats)==len(data['materials'])<=96
    for raw,value in zip(data['materials'],mats):
        assert raw['pbrMetallicRoughness']['baseColorFactor'][:3]==value[:3]
        assert len(value)==4 and value[3] in range(8)
    def cross(a,b):
        return (a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
    def project(m,p):
        return [m[i]*p[0]+m[4+i]*p[1]+m[8+i]*p[2]+m[12+i] for i in range(3)]
    def local(node,p):
        if 'matrix' in node:return project(node['matrix'],p)
        r=node.get('rotation',[0.,0.,0.,1.])
        tr=node.get('translation',[0.,0.,0.])
        pt=[x*y for x,y in zip(p,node.get('scale',[1.,1.,1.]))]
        cp=cross(r,pt);cp2=cross(r,cp)
        return [pt[i]+2*(r[3]*cp[i]+cp2[i])+tr[i] for i in range(3)]
    err=0.;tested=0
    def compare(transform,chain):
        nonlocal err,tested
        assert len(transform)==16 and transform[3::4]==[0,0,0,1]
        for xyz in ((0,0,0),(1,0,0),(0,1,0),(0,0,1)):
            pt=xyz
            for nd in chain:pt=local(nd,pt)
            err=max(err,max(abs(q-a) for q,a in zip(pt,project(transform,xyz))))
            tested+=1
    nodes=data['nodes'];codes=[]
    for main in data['scenes'][data.get('scene',0)]['nodes']:
        top=nodes[main];code=top['name'][0];codes.append(code)
        compare(embedded['display'][code],[top])
        matches=embedded['instances'][code]
        used={}
        def walk(idx,parents):
            item=nodes[idx];chain=[item]+parents
            if 'mesh' in item:
                key=str(item['mesh']);offset=used.get(key,0)
                compare(matches[key][offset],chain);used[key]=offset+1
            for child in item.get('children',[]):walk(child,chain)
        for child in top['children']:walk(child,[])
        assert used=={k:len(v) for k,v in matches.items()}
    assert sorted(codes)==sorted(embedded['instances'])==sorted(embedded['display'])
    assert err<1e-7,err
    return dict(linearPaletteColours=len(mats),allLinearColoursMatch=True,
                affineProbes=tested,maxAbsoluteError=err)

def drawing(glb,compressed):
    assert sys.byteorder=='little'
    h=glb.read_bytes();size=struct.unpack_from('<I',h,12)[0];data=json.loads(h[20:20+size])
    blob=memoryview(h)[size+28:]
    raw=zlib.decompress(compressed)
    n=struct.unpack_from('<I',raw,0)[0];info=json.loads(raw[4:4+n])
    assert info['hash']==hashlib.sha256(h).hexdigest()
    v=info['vertexCount'];i=info['indexCount'];body=memoryview(raw)[4+n:]
    assert len(body)==25*v+2*i
    axes=[body[4*v*k:4*v*(k+1)].cast('I') for k in range(3)]
    normals=body[12*v:24*v];diff=body[24*v:24*v+2*i].cast('H');color=body[24*v+2*i:]
    def get(a):
        ref=data['accessors'][a];view=data['bufferViews'][ref['bufferView']]
        off=view.get('byteOffset',0)+ref.get('byteOffset',0)
        count=ref['count']*(12 if ref['type']=='VEC3' else 2)
        return blob[off:off+count]
    cur=base=0
    assert len(info['meshes'])==len(data['meshes'])
    for k,m in enumerate(data['meshes']):
        prev=0;sv=base;si=cur
        for p in m['primitives']:
            vert=get(p['attributes']['POSITION']).cast('I')
            count=len(vert)//3
            for a in range(3):assert axes[a][base:base+count]==vert[a::3]
            assert normals[base*12:(base+count)*12]==get(p['attributes']['NORMAL'])
            assert color[base:base+count]==bytes([p['material']])*count
            for x in get(p['indices']).cast('H'):
                prev=(prev+diff[cur])%65536
                if prev!=x+(base-sv):raise ValueError('Viewer index mismatch')
                cur+=1
            base+=count
        assert [base-sv,cur-si]==info['meshes'][k]
    assert (cur,base)==(i,v)
    obj=sum('mesh' in node for node in data['nodes'])
    assert sum(len(v) for g in info['instances'].values() for v in g.values())==obj
    return dict(vertices=v,indices=i,evaluatedTriangles=i//3,meshInstances=obj,
                trianglesByExhibit=info['triangles'],embeddedDeflateBytes=len(compressed),
                positionsNormalsMaterialsAndIndicesMatch=True,displayAndMaterials=scene_check(data,info))
def check_font_coverage(blend,root,strict):
    report={}
    try:from fontTools.ttLib import TTFont
    except ImportError:
        if strict:raise
        TTFont=None
    for key,row in blend['packedFonts'].items():
        f=root/'assets'/'type'/(key+'.otf')
        assert row['sha256']==digest(f)
        state={'embeddedFileMatches':True}
        if TTFont:
            font=TTFont(f);cmap=font.getBestCmap()
            missing=[c for c in row['characters'] if ord(c) not in cmap]
            assert not missing,(key,missing)
            state.update(uniqueCharacters=len(row['characters']),missing=missing)
            font.close()
        report[key]=state
    return report
def main():
    ps=argparse.ArgumentParser()
    ps.add_argument('--root',type=Path,default=ROOT)
    ps.add_argument('--draft',action='store_true')
    ps.add_argument('--require-font-tools',action='store_true')
    a=ps.parse_args();root=a.root;checks=root/'checks'
    read=lambda f:json.loads((checks/f).read_text(encoding='utf-8'))
    blend=read('blend.json')
    assert digest(root/'models'/'Yizhi-Daylight.blend')==blend['sha256']
    glyphs=check_font_coverage(blend,root,a.require_font_tools)
    files=read('export.json')['files'];assert len(files)==7
    imports=read('import.json')['files']
    for file,imp in zip(files,imports,strict=True):
        f=(root/'models' if file['roots']==6 else root/'models'/'individual')/file['name']
        assert digest(f)==file['sha256']
        assert imp['file']==f.name and imp['nodes']==file['nodes']==imp['comparedWorldMatrices']
        assert imp['triangles']==file['trianglesWithInstances'] and imp['sizeAndPositionMatched']
    assert len(PLATES)==len(blend['mainPlates'])==24
    assert {k for k,*_ in PLATES}==set(blend['mainPlates'])
    assert {p.stem for p in (root/'renders').glob('*.png')}==set(blend['mainPlates'])
    main=read('campus.json');reopened=read('campus-import.json')
    assert digest(root/'campus'/main['file'])==main['sha256']
    xglb=root/'campus'/main['glb']['name']
    assert digest(xglb)==main['glb']['sha256']==reopened['sha256']
    assert reopened['comparedWorldMatrices']==main['nodes']
    assert set(main['cameras'])=={k for k,*_ in CAMPUS}
    assert {p.stem for p in (root/'campus'/'renders').glob('*.png')}==set(main['cameras'])
    campus_fonts=check_font_coverage(main,root,a.require_font_tools)
    renders=[]
    for key,section,title,description in BOOK:
        f=(root/'campus' if section=='X' else root)/'renders'/(key+'.png')
        with Image.open(f) as im:
            assert im.format=='PNG' and im.mode=='RGB'
            im.verify()
        with Image.open(f) as im:
            im.load()
            w,h=im.size;ratio={'02_Fins':1.82,'19_Elevation':2.18}.get(key,1.6)
            target=3200 if key=='00_Collection' else 2560
            if section=='X':target,_,ratio=specification(key)
            assert round(w/ratio)==h,(key,w,h,ratio)
            if not a.draft:assert w==target
            assert w>=720
            thumb=im.resize((180,116),Image.Resampling.BOX)
            dev=ImageStat.Stat(thumb.convert('L')).stddev[0]
            assert dev>7,(key,dev)
            red,green,blue=thumb.split()
            # Check the daylight palette survived the render and PNG round-trip.
            delta=[ImageStat.Stat(ImageChops.difference(x,y)) for x,y in ((red,green),(red,blue),(green,blue))]
            peak=max(d.extrema[0][1] for d in delta)
            average=max(d.mean[0] for d in delta)
            assert peak>=6 and average>=1.0,(key,peak,average)
            renders.append(dict(key=key,study=section,title=title,size=[w,h],mode=im.mode,sha256=digest(f),
                                channelDeltaPeak=peak,channelDeltaMean=round(average,4)))
    assert len({p['sha256'] for p in renders})==len(BOOK)
    html_path=root/'Yizhi-Daylight-Offline.html';html=html_path.read_text(encoding='utf-8')
    assert 'connect-src \'none\'' in html and 'src="http' not in html and '<iframe' not in html
    mats=re.findall(r'<figure[^>]+data-key="([^"]+)"[^>]+>.*?src="data:image/webp;base64,([^"]+)"',html)
    assert len(mats)==len(BOOK)
    for (k,s),row in zip(mats,renders):
        assert k==row['key']
        with Image.open(io.BytesIO(base64.b64decode(s,validate=True))) as im:
            im.load();assert im.format=='WEBP'
            web=im.convert('L').resize((96,60),Image.Resampling.BOX)
            with Image.open((root/'campus' if k.startswith('X') else root)/'renders'/(k+'.png')) as original:
                ref=original.convert('L').resize((96,60),Image.Resampling.BOX)
            error=ImageStat.Stat(ImageChops.difference(web,ref)).mean[0]
            assert error<2.8,(k,error)
            row.update(embeddedSize=list(im.size),meanPreviewError=round(error,3))
    z=html.split('id="meshdata">',1)[1].split('</script>',1)[0]
    geom=drawing(root/'models'/'Yizhi-Daylight.glb',base64.b64decode(z,validate=True))
    assert geom['trianglesByExhibit']['0']==files[-1]['trianglesWithInstances']
    def part(page,id):
        return base64.b64decode(page.split('id="'+id+'">',1)[1].split('</script>',1)[0],validate=True)
    full=drawing(xglb,part(html,'xdata'))
    assert full['trianglesByExhibit']['X']==reopened['triangles']
    play_path=root/'Yizhi-Daylight-Play.html'
    game=play_path.read_text(encoding='utf-8')
    assert "connect-src 'none'" in game and 'src="http' not in game and '<iframe' not in game
    assert part(game,'xdata')==part(html,'xdata') or zlib.decompress(part(game,'xdata'))==zlib.decompress(part(html,'xdata'))
    from bake_sun import verify as check_sun,decode as sun_parts
    sky_bytes=part(game,'daylightDepth')
    sun=check_sun(sky_bytes,sun_parts(zlib.decompress(part(game,'xdata')))[0])
    sun['encodedBytes']=len(sky_bytes)
    from distance_trees import verify as verify_trees
    vegetation=verify_trees(part(game,'gardenIndices'),xglb)
    actor=root/'play'/'Xiaoyan.glb'
    assert zlib.decompress(part(game,'walker'))==actor.read_bytes()
    config=game.split('<script id="set" type="application/json">',1)[1].split('</script>',1)[0]
    assert json.loads(config)==json.loads((root/'campus'/'exhibit.json').read_text(encoding='utf8'))
    entries=json.loads(game.split('<script id="cardsData" type="application/json">',1)[1].split('</script>',1)[0])
    assert set(entries)==set(CARDS)
    for id,value in entries.items():
        with Image.open(io.BytesIO(base64.b64decode(value.split(',',1)[1],validate=True)))as image:
            assert image.format=='WEBP' and image.width==500
            image.load()
    rooms={}
    for id in ('E','F'):
        model=next((root/'models'/'individual').glob(id+'-*.glb'))
        rooms[id]=drawing(model,part(game,id.lower()+'data'))
        assert rooms[id]['trianglesByExhibit'][id]==geom['trianglesByExhibit'][id]
    with Image.open(root/'Yizhi-Daylight-Index.png') as im:
        assert im.size==(3072,3424) and im.format=='PNG'
        im.verify()
    with Image.open(root/'Yizhi-Daylight-Campus-Index.png') as im:
        assert im.size==(3072,4236) and im.format=='PNG'
        im.verify()
    from make_key import DIMENSIONS as key_size,ZH
    key_path=root/'docs/R5-Key.png'
    with Image.open(key_path) as photo_key:
        assert photo_key.size==key_size and photo_key.format=='PNG' and photo_key.mode=='RGB'
        photo_key.verify()
    if a.require_font_tools:
        from fontTools.ttLib import TTFont
        from make_campus_index import TILES
        with TTFont(root/'assets'/'type'/'YZPlateGothic.otf')as ot:
            captions='校园外观研究     /     非测绘'+''.join(tile[1] for tile in TILES[1:])
            captions+='01 — 19    /    '+''.join(ZH)
            assert set(map(ord,captions))<=set(ot.getBestCmap())
    guide_path=root/'Yizhi-Daylight-Lookbook.html'
    guide=guide_path.read_text(encoding='utf8')
    assert "connect-src 'none'" in guide and 'src="http' not in guide and '<iframe' not in guide
    assert guide.count('class="pin"')==len(ENTRIES)==19
    assert guide.count('data:image/webp;base64,')==len(CAMPUS)==36
    for key,*_ in CAMPUS:
        ref=root/'campus'/'renders'/(key+'.png')
        assert small_image(ref,1780 if key.startswith('X01_') else 1024) in guide,key
    for id,key in CARDS.items():
        ref=(root/'campus' if key[0]=='X' else root)/'renders'/(key+'.png')
        assert entries[id]==card_image(ref,500),(id,key)
    assert card_image(root/'play'/'Postcard.png',2048,92) in game
    actor_check=read('actor.json')
    assert actor_check['sha256']==digest(actor)
    assert actor_check['sourceSHA256']==digest(root/'play'/'Xiaoyan.blend')
    assert actor_check['hierarchyMatch']
    result={'draft':a.draft,'renders':renders,'fonts':glyphs,'viewerSha256':digest(html_path),'geometry':geom}
    result.update(photoKeySha256=digest(key_path),guideSha256=digest(guide_path),guidePrints=36,guideSections=19,exactPlayCards=True,campus=full,campusFontCoverage=campus_fonts,playSha256=digest(play_path),
                 sunlight=sun,plantLevels=vegetation,sharedCampusGeometry=True,playRooms=rooms,packedActorSha256=digest(actor),playCards=len(entries))
    (checks/'assets.json').write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    print('PASS assets',len(renders),'unique RGB PNGs, 9 matched GLBs, 3 model fonts + a caption subset, exact embedded geometry')
if __name__=='__main__':main()
