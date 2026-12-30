"""CSS-only layout test of the game's controls, independent of WebGL.
This fixture exercises extreme text widths and viewports. For the end-to-end
test with actual interaction on the exported game, use check_game.py.
"""
from pathlib import Path
import argparse,shutil,json
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
SIZES=[(320,568),(360,640),(375,667),(390,844),(412,915),(430,932),
       (568,320),(640,360),(667,375),(736,414),(812,375),(844,390),
       (896,414),(915,412),(932,430),(768,1024),(810,1080),(1024,768),
       (900,580),(1071,728),(1280,800),(1366,768),(1920,1080)]
def main():
    arg=argparse.ArgumentParser(description=__doc__)
    arg.add_argument('--chromium',default=shutil.which('chromium'))
    arg.add_argument('--output',type=Path,default=ROOT/'checks/controls.json')
    arg.add_argument('--shots',type=Path)
    args=arg.parse_args()
    if args.shots:args.shots.mkdir(parents=True,exist_ok=True)
    t=(ROOT/'src/play.html.in').read_text(encoding='utf8').split('<noscript>')[0]
    t=t.replace('@@CSS@@',(ROOT/'src/play.css').read_text(encoding='utf8')).replace('@@COVER@@','data:,')
    t=t.replace('id="cover"','id="cover" hidden').replace('id="hud" hidden','id="hud"')
    t=t.replace('<strong id="name">行政楼','<strong id="name">虚构几何教室').replace('id="hint"></span>','id="hint">跳起接住「穿堂风」</span>')
    t=t.replace('id="floating" hidden></div>','id="floating" hidden>拖动旋转 · 滚轮缩放 · F 返回</div>')
    log=[];bad=[]
    with sync_playwright()as pw:
        b=pw.chromium.launch(executable_path=args.chromium,headless=True,args=['--disable-webgl','--disable-background-networking'])
        ctx=b.new_context(offline=True,locale='zh-CN')
        pg=ctx.new_page()
        pg.set_content(t+'</body></html>')
        for w,h in SIZES:
            pg.set_viewport_size(dict(width=w,height=h))
            for touch in (False,True):
                for over,toast in ((False,False),(True,False),(False,True),(True,True)):
                    row=pg.evaluate("""([touch,over,toast])=>{
                     const q=s=>document.querySelector(s);
                     document.body.classList.toggle('touch',touch);document.body.classList.toggle('over',over);
                     q('#locator').hidden=over;q('#floating').hidden=!over;
                     q('#toast').textContent='48 架全部拾齐！去收藏册看看这趟旅程。相册仍可继续拍照。';
                     q('#toast').hidden=!toast;
                     const all=Array.from(document.querySelectorAll('#toast,#score,#places,.controls,#locator,#snap,#jump,#run,.stick,#floating,#coach'));
                     const active=all.filter(x=>x.offsetWidth&&x.offsetHeight);
                     const rects=active.map(x=>x.getBoundingClientRect()),errors=[];
                     active.forEach((el,i)=>{
                       let r=rects[i],id=el.id||el.className;
                       if(r.left<-.3||r.top<-.3||r.right>innerWidth+.3||r.bottom>innerHeight+.3)errors.push(id+' outside');
                       for(let j=0;j<i;j++){
                         const a=rects[j];
                         if(Math.min(r.right,a.right)>Math.max(r.left,a.left)+2 && Math.min(r.bottom,a.bottom)>Math.max(r.top,a.top)+2)
                           errors.push(id+' overlaps '+(active[j].id||active[j].className));
                       }
                     });
                     if(touch&&(!q('#leftStick').offsetWidth||!q('#rightStick').offsetWidth))errors.push('missing sticks');
                     if(over && q('#floating').offsetWidth && q('#floating').getBoundingClientRect().top<innerHeight*.7)errors.push('tip over image');
                     if(q('#name').scrollWidth>q('#name').clientWidth+1)errors.push('name overflow');
                     return [active.length,errors];
                    }""",[touch,over,toast])
                    label=f'{w}x{h}-'+('touch'if touch else'key')+('-overview'if over else'-roam')+('-message' if toast else '')
                    if row[1]:
                        bad.append([label,row[1]])
                        if args.shots:pg.screenshot(path=str(args.shots/(label+'.png')))
                    log.append([label,row[0]])
        version=b.version;b.close()
    print('CSS fixtures',len(log),'layouts',len(bad),'failures',flush=True)
    if bad:raise ValueError(bad)
    if args.output:
        args.output.parent.mkdir(parents=True,exist_ok=True)
        args.output.write_text(json.dumps(dict(scope='CSS fixtures only. See game-browser.json for gameplay.',
            chromium=version,viewports=SIZES,combinations=len(log),tested=['stick and keyboard layouts','roam and overview','both with and without a long toast'],overlapFailures=bad),
            indent=2,ensure_ascii=False)+'\n',encoding='utf8')
if __name__=='__main__':main()
