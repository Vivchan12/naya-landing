from playwright.sync_api import sync_playwright
import json
urls={'live':'https://naya.herbfuturology.com','staging':'https://d1ore09xgumt2i.cloudfront.net'}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for k,u in urls.items():
        for vw,(w,h) in {'m':(390,844),'d':(1400,900)}.items():
            pg=b.new_page(viewport={'width':w,'height':h})
            try:
                pg.goto(u,wait_until='networkidle',timeout=45000)
            except Exception as e: print(k,e)
            pg.wait_for_timeout(3000)
            pg.screenshot(path=f'ref/{k}_{vw}.png')
            if vw=='m':
                print(k, pg.url)
                print(pg.inner_text('body')[:1500])
                # colours and fonts
                info=pg.evaluate('''()=>{const c={},f={};document.querySelectorAll('*').forEach(e=>{const s=getComputedStyle(e);[s.color,s.backgroundColor,s.borderColor].forEach(v=>{c[v]=(c[v]||0)+1});f[s.fontFamily+'|'+s.fontWeight+'|'+s.fontSize]=(f[s.fontFamily+'|'+s.fontWeight+'|'+s.fontSize]||0)+1});return {c,f, fonts:[...document.fonts].map(x=>x.family+' '+x.weight+' '+x.status)}}''')
                json.dump(info,open(f'ref/{k}_styles.json','w'),indent=1)
            pg.close()
    b.close()
