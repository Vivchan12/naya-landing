from playwright.sync_api import sync_playwright
URL='file:///workspace/naya-landing/naya-beta.html'
DONE="localStorage.setItem('naya-cookie-choice',JSON.stringify({essential:true,analytics:false}))"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    # first visit shots
    for name,vp,sc in [('m',(375,812),2),('d',(1400,900),1)]:
        c=b.new_context(viewport={'width':vp[0],'height':vp[1]},device_scale_factor=sc,reduced_motion='reduce')
        pg=c.new_page(); pg.goto(URL); pg.wait_for_timeout(800); pg.screenshot(path=f'qa/s_{name}_first_banner.png'); c.close()
    # full mobile without banner
    c=b.new_context(viewport={'width':375,'height':812},device_scale_factor=2,reduced_motion='reduce')
    c.add_init_script(DONE); pg=c.new_page(); pg.goto(URL); pg.wait_for_timeout(800)
    pg.screenshot(path='qa/s_m_full.png',full_page=True); c.close()
    # design sheet section crops at larger size (desktop 1400 @2x, no banner)
    c=b.new_context(viewport={'width':1400,'height':900},device_scale_factor=2,reduced_motion='reduce')
    c.add_init_script(DONE); pg=c.new_page(); pg.goto(URL); pg.wait_for_timeout(800)
    pg.locator('.hero').screenshot(path='qa/s_sec_hero.png')
    pg.locator('#beta').screenshot(path='qa/s_sec_beta.png')
    pg.locator('#start-steps').screenshot(path='qa/s_sec_steps.png')
    c.close()
    # mobile cookie settings crop @2x
    c=b.new_context(viewport={'width':375,'height':812},device_scale_factor=2,reduced_motion='reduce')
    pg=c.new_page(); pg.goto(URL); pg.wait_for_timeout(500); pg.click('#ck-settings'); pg.wait_for_timeout(200)
    pg.screenshot(path='qa/s_m_cookie_settings.png'); pg.locator('#cookie').screenshot(path='qa/s_cookie_el.png'); c.close()
    b.close()
