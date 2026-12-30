"""Open the single-file game offline and take a first-person photo at every card.
Run independently of check_game.py. Checks the download, album capacity and
selection of each outdoor and fictional room view; no scene data are injected.
"""
import argparse,hashlib,io,json,shutil,sys,time
from pathlib import Path
from PIL import Image, ImageStat
from playwright.sync_api import sync_playwright
sys.dont_write_bytecode=True
from pack_game import CARDS
ROOT=Path(__file__).resolve().parent.parent
def run():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--file',type=Path,default=ROOT/'Yizhi-Daylight-Play.html')
    ap.add_argument('--output',type=Path,default=ROOT/'checks'/'all-photos.json')
    ap.add_argument('--chromium',default=shutil.which('chromium'))
    ap.add_argument('--shots',type=Path)
    ap.add_argument('--timeout',type=int,default=540000)
    args=ap.parse_args()
    if not args.chromium:ap.error('Install Chromium or specify --chromium')
    if args.shots:args.shots.mkdir(parents=True,exist_ok=True)
    def sha(data):return hashlib.sha256(data).hexdigest()
    errors=[];unexpected=[];films=[];seen=set();t=time.monotonic()
    def note(*s):print(round(time.monotonic()-t,1),'s',*s,flush=True)
    path=args.file.resolve()
    report=dict(file=path.name,sha256=sha(path.read_bytes()),entry='File API via Blob URL',offline=True,physicalPhoneTested=False)
    with sync_playwright()as pw:
        browser=pw.chromium.launch(executable_path=args.chromium,headless=True,
              args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--disable-dev-shm-usage','--disable-background-networking'])
        ctx=browser.new_context(viewport=dict(width=960,height=600),offline=True,accept_downloads=True,locale='zh-CN')
        page=ctx.new_page()
        page.set_default_timeout(args.timeout)
        page.on('pageerror',lambda e:errors.append(str(e)[:320]))
        page.on('console',lambda m:errors.append(m.text[:300]) if m.type=='error' else None)
        page.on('request',lambda r:unexpected.append(r.url[:96])if r.url.split(':')[0] not in ('blob','about','data')else None)
        page.set_content('<input type="file" accept=".html">')
        widget=page.locator('input')
        widget.set_input_files(str(path))
        url,size=widget.evaluate('x=>[URL.createObjectURL(x.files[0]),x.files[0].size]')
        assert size==path.stat().st_size
        page.goto(url,wait_until='load')
        page.locator('#hero').evaluate('i=>i.decode()')
        page.locator('#begin').click()
        def frame(site,previous,first):
            page.wait_for_function("""([site,prior,mode])=>{
              const canvas=document.querySelector('#world').dataset;
              const key=document.querySelector('#places').dataset.corner;
              const failed=document.querySelector('#app').dataset.reason;
              if(failed)throw Error(failed);
              return canvas.ready==='true'&&key===site&&canvas.mode===mode&&
               canvas.scene===('EF'.includes(site)?site:'X')&&Number(canvas.frame)>prior;
            }""",arg=[site,previous,'first' if first else 'third'],polling=120)
        frame('A',0,False)
        page.keyboard.press('v')
        frame('A',0,True)
        note('Ready, first person')
        for j,code in enumerate(CARDS):
            if j:
                page.locator('#places').click()
                page.locator('.card[data-site="'+code+'"]').wait_for()
                prior=int(page.locator('#world').get_attribute('data-frame'))
                page.locator('.card[data-site="'+code+'"]').click()
                frame(code,prior,True)
            title=page.locator('#name').inner_text().strip()
            assert title
            if code in 'EF':assert '虚构' in title
            with page.expect_download() as dl:
                page.locator('#snap').click()
            assert page.locator('#world').get_attribute('data-photo-mode')=='full'
            assert '.png' in dl.value.suggested_filename and title in dl.value.suggested_filename
            data=dl.value.path().read_bytes();digest=sha(data)
            assert digest not in seen,code
            seen.add(digest)
            with Image.open(io.BytesIO(data)) as im:
                im.load()
                assert im.format=='PNG' and im.size==(960,600)
                thumb=im.convert('RGB').resize((160,100))
                lum=ImageStat.Stat(thumb.convert('L'))
                assert lum.stddev[0]>6,(code,lum.stddev)
                if args.shots:(args.shots/(str(j+1).zfill(2)+'-'+code+'.png')).write_bytes(data)
            row=dict(card=code,title=title,sha256=digest,width=960,height=600,contrast=round(lum.stddev[0],2),bytes=len(data))
            films.append(row);note(code,title,row['contrast'],len(data))
        page.locator('#albumButton').click()
        entries=page.locator('.photo')
        assert entries.count()==12
        titles=entries.locator('b').all_inner_texts()
        assert titles==[row['title'] for row in reversed(films[-12:])],titles
        page.locator('.photo img').evaluate_all('a=>Promise.all(a.map(i=>i.decode()))')
        for i in [0,11]:
            with page.expect_download()as d:entries.nth(i).locator('a').click()
            assert sha(d.value.path().read_bytes())==films[-1-i]['sha256']
        report.update(chromium=browser.version,photos=films,firstPerson=True,fullDetailPhotos=True,albumSize=12,exportMatches=True,
                      oldestExpired=True,latestFirst=True,errors=errors,externalRequests=unexpected)
        ctx.close();browser.close()
    assert len(films)==len(seen)==16 and not errors and not unexpected,(errors,unexpected)
    args.output.parent.mkdir(exist_ok=True,parents=True)
    args.output.write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
    note('PASS all 16 cameras and 12-photo session album')
if __name__=='__main__':run()
