from playwright.sync_api import sync_playwright
import os,re
seen=[]
def onresp(r):
    u=r.url
    if re.search(r'\.(png|jpe?g|webp|ttf|otf|woff2?|svg)(\?|$)',u) and u not in seen:
        seen.append(u)
        try:
            body=r.body(); fn='ref/assets/'+re.sub(r'[^A-Za-z0-9._-]','_',u.split('/')[-1].split('?')[0])[-80:]
            open(fn,'wb').write(body)
        except Exception as e: print('x',u,e)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    pg=b.new_page(viewport={'width':390,'height':844})
    pg.on('response',onresp)
    pg.on('console',lambda m: None)
    pg.goto('https://naya.herbfuturology.com',wait_until='networkidle'); pg.wait_for_timeout(2500)
    pg.get_by_text('Sign in',exact=False).last.click(); pg.wait_for_timeout(3000)
    pg.screenshot(path='ref/live_signin.png'); print('SIGNIN:',pg.url,pg.inner_text('body')[:800])
    pg.goto('https://naya.herbfuturology.com',wait_until='networkidle'); pg.wait_for_timeout(2500)
    pg.get_by_text('Follow Yutu').click(); pg.wait_for_timeout(3000)
    for i in range(4):
        pg.screenshot(path=f'ref/live_flow{i}.png'); print('FLOW',i,pg.url,pg.inner_text('body')[:600]); 
        break
    b.close()
print('\n'.join(seen))
