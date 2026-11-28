from playwright.sync_api import sync_playwright
BASE='file:///workspace/naya-landing/naya-beta.html?lang='
DONE="localStorage.setItem('naya-cookie-choice',JSON.stringify({essential:true,analytics:false}))"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for L in ('zh-Hant-HK','zh-Hans'):
        for name,vp,sc in [('m',(375,812),2),('d',(1400,900),1)]:
            c=b.new_context(viewport={'width':vp[0],'height':vp[1]},device_scale_factor=sc,reduced_motion='reduce')
            pg=c.new_page(); pg.goto(BASE+L); pg.wait_for_timeout(1000); pg.screenshot(path=f'qa/z_{L}_{name}_first.png')
            if name=='m':
                print(L,pg.evaluate('()=>[...document.fonts].filter(f=>f.family.includes("NAYA")).map(f=>f.family+" "+f.weight+" "+f.status).join(", ")'))
            c.close()
        c=b.new_context(viewport={'width':375,'height':812},device_scale_factor=2,reduced_motion='reduce'); c.add_init_script(DONE)
        pg=c.new_page(); pg.goto(BASE+L); pg.wait_for_timeout(1000); pg.screenshot(path=f'qa/z_{L}_m_full.png',full_page=True); c.close()
    b.close()
