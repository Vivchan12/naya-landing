from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for lab,choice in (('hant','繁體中文'),('hans','简体中文')):
        pg=b.new_page(viewport={'width':390,'height':844})
        pg.goto('https://d1ore09xgumt2i.cloudfront.net',wait_until='networkidle'); pg.wait_for_timeout(2000)
        pg.get_by_text('Follow Yutu').click(); pg.wait_for_timeout(1500)
        pg.get_by_text(choice,exact=True).click(); pg.wait_for_timeout(1500)
        pg.screenshot(path=f'ref/staging_lang_{lab}.png'); print(lab,'|',pg.inner_text('body').replace('\n',' / ')[:400])
        pg.get_by_text('返回').last.click() if pg.get_by_text('返回').count() else None
        pg.wait_for_timeout(1500); print(lab,'welcome |',pg.inner_text('body').replace('\n',' / ')[:300])
        pg.screenshot(path=f'ref/staging_welcome_{lab}.png'); pg.close()
    b.close()
