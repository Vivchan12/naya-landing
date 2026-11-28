from playwright.sync_api import sync_playwright
import sys
url='file:///workspace/naya-landing/naya-beta.html'
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for name,vp in [('m',(375,812)),('d',(1400,900))]:
        pg=b.new_page(viewport={'width':vp[0],'height':vp[1]})
        pg.goto(url); pg.wait_for_timeout(1200)
        pg.screenshot(path=f'qa/{name}_first_'+sys.argv[1]+'.png')
        pg.screenshot(path=f'qa/{name}_full_'+sys.argv[1]+'.png',full_page=True)
    b.close()
