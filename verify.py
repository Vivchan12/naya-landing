from playwright.sync_api import sync_playwright
import json,re,sys
BASE='file:///workspace/naya-landing/naya-beta.html'
LANG=sys.argv[1] if len(sys.argv)>1 else 'en'
URL=BASE+'?lang='+LANG
res={}
CONTRAST_JS='''()=>{
function rgb(s){const m=s.match(/[\\d.]+/g);return m?m.map(Number):[0,0,0,0]}
function lum(c){const a=c.slice(0,3).map(v=>{v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4)});return .2126*a[0]+.7152*a[1]+.0722*a[2]}
function bg(e){while(e){const c=rgb(getComputedStyle(e).backgroundColor);if(c[3]===undefined||c[3]>0.5)return c;e=e.parentElement}return [252,229,178]}
const bad=[];let n=0;
document.querySelectorAll('body *').forEach(e=>{
 if(!e.offsetParent&&getComputedStyle(e).position!=='fixed')return;
 const own=[...e.childNodes].some(x=>x.nodeType===3&&x.textContent.trim());if(!own)return;
 const s=getComputedStyle(e);if(s.visibility==='hidden')return;
 const f=rgb(s.color),b=bg(e);const L1=lum(f),L2=lum(b);const r=(Math.max(L1,L2)+.05)/(Math.min(L1,L2)+.05);
 const size=parseFloat(s.fontSize),w=parseInt(s.fontWeight);const large=size>=24||(size>=18.66&&w>=700);
 n++; if(r<(large?3:4.5))bad.push([e.tagName,e.className,e.textContent.trim().slice(0,40),r.toFixed(2)]);
});return {checked:n,bad}}'''
def overflow(pg):
    return pg.evaluate('()=>({sw:document.documentElement.scrollWidth,cw:document.documentElement.clientWidth})')
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome')
    for name,vp,rm in [('mobile',(375,812),'no-preference'),('desktop',(1400,900),'no-preference'),('mobile-reduced',(375,812),'reduce')]:
        ctx=b.new_context(viewport={'width':vp[0],'height':vp[1]},reduced_motion=rm)
        pg=ctx.new_page(); errs=[]; ext=[]
        pg.on('pageerror',lambda e:errs.append(str(e)))
        pg.on('console',lambda m:errs.append(m.text) if m.type=='error' else None)
        pg.on('request',lambda r:ext.append(r.url) if not r.url.startswith(('file:','data:')) else None)
        pg.goto(URL); pg.wait_for_timeout(1500)
        r={}
        r['overflow']=overflow(pg)
        r['banner_visible']=pg.is_visible('#cookie')
        hb=pg.locator('#start').bounding_box(); h1=pg.locator('h1').bounding_box(); ck=pg.locator('#cookie').bounding_box()
        r['h1_box']=h1; r['button_box']=hb; r['banner_top']=ck['y']
        r['button_in_first_screen']=hb['y']+hb['height']<=vp[1]
        r['button_not_covered_by_banner']=hb['y']+hb['height']<=ck['y'] or hb['x']+hb['width']<=ck['x']
        r['h1_in_first_screen']=h1['y']+h1['height']<=vp[1]
        r['contrast']=pg.evaluate(CONTRAST_JS)
        r['animations']=pg.evaluate('()=>document.getAnimations().length')
        r['analytics_scripts']=pg.evaluate('()=>[...document.scripts].filter(s=>s.src).length')
        if name=='mobile':
            pg.screenshot(path=f'qa/v_{LANG}_m_banner.png'); r['banner_texts']=[pg.inner_text('#ck-title'),pg.inner_text('#ck-reject'),pg.inner_text('#ck-accept'),pg.inner_text('#ck-settings')]
            # settings open, toggle analytics, save
            pg.click('#ck-settings'); r['prefs_open']=pg.is_visible('#ck-prefs')
            r['essential_locked']=pg.get_attribute('.pref .switch','aria-disabled')
            pg.screenshot(path=f'qa/v_{LANG}_m_settings.png'); r['settings_texts']=[pg.inner_text('#lb-ana'),pg.inner_text('#ds-ana'),pg.inner_text('#ck-settings')]
            pg.click('#sw-ana'); r['ana_toggled']=pg.get_attribute('#sw-ana','aria-checked')
            pg.click('#ck-save'); r['saved']=pg.evaluate('()=>localStorage.getItem("naya-cookie-choice")'); r['banner_hidden_after_save']=not pg.is_visible('#cookie')
            pg.reload(); pg.wait_for_timeout(500); r['banner_stays_hidden_on_reload']=not pg.is_visible('#cookie')
            pg.screenshot(path=f'qa/v_{LANG}_m_nobanner.png')
            # footer reopen
            pg.click('#open-cookies'); pg.wait_for_timeout(200); r['reopen_from_footer']=pg.is_visible('#cookie') and pg.is_visible('#ck-prefs'); r['reopen_reflects_choice']=pg.get_attribute('#sw-ana','aria-checked')
            pg.click('#ck-reject'); r['after_reject']=json.loads(pg.evaluate('()=>localStorage.getItem("naya-cookie-choice")'))['analytics']
            r['focus_back_to_footer']=pg.evaluate('()=>document.activeElement.id')
            # accept all path in fresh context
            # tabs
            pg.locator('#tab-ios').scroll_into_view_if_needed()
            pg.click('#tab-and'); r['android_tab_click']=(pg.is_visible('#p-and'), pg.is_hidden('#p-ios'))
            pg.focus('#tab-and'); pg.keyboard.press('ArrowLeft'); r['arrow_left_to_ios']=(pg.is_visible('#p-ios'), pg.evaluate('()=>document.activeElement.id'))
            pg.keyboard.press('End'); r['end_key']=pg.evaluate('()=>document.activeElement.id')
            pg.locator('.step').nth(1).screenshot(path=f'qa/v_{LANG}_m_tabs.png')
            # lang soon
            pg.click('.lang button[data-lang="zh-Hans"]'); r['switch_to_hans']=(pg.evaluate('()=>document.documentElement.lang'),pg.evaluate('()=>localStorage.getItem("naya-lang")'),pg.inner_text('h1'))
            pg.goto(BASE); pg.wait_for_timeout(300); r['remembered_after_reload']=pg.evaluate('()=>document.documentElement.lang')
            pg.click('.lang button[data-lang="zh-Hant-HK"]'); r['switch_to_hant']=(pg.evaluate('()=>document.documentElement.lang'),pg.inner_text('h1'))
            pg.click('.lang button[data-lang="en"]'); r['switch_to_en']=(pg.evaluate('()=>document.documentElement.lang'),pg.inner_text('h1'))
            pg.click('a[data-ph] >> nth=0'); r['ph_toast_en']=pg.inner_text('#toast')
            # keyboard focus visible
            pg.goto(URL); pg.wait_for_timeout(300)
            r['lang_after_url']=pg.evaluate('()=>document.documentElement.lang')
            pg.keyboard.press('Tab'); r['first_tab']=pg.evaluate('()=>document.activeElement.textContent.trim()')
            pg.keyboard.press('Tab');pg.keyboard.press('Tab')
            r['focus_outline']=pg.evaluate('()=>{const s=getComputedStyle(document.activeElement);return s.outlineStyle+" "+s.outlineWidth+" "+s.outlineColor}')
            # FAQ open via keyboard
            pg.focus('#faq summary >> nth=1'); pg.keyboard.press('Enter'); r['faq_keyboard_open']=pg.evaluate('()=>document.querySelectorAll("#faq details")[1].open')
            # 200% text
            pg.evaluate('()=>document.documentElement.style.fontSize="200%"'); pg.wait_for_timeout(300)
            r['text200_overflow']=overflow(pg)
            r['text200_offenders']=pg.evaluate('''()=>{const W=document.documentElement.clientWidth;return [...document.querySelectorAll('body *')].filter(e=>{const r=e.getBoundingClientRect();return r.width>0&&r.right>W+1&&!e.closest('.shots')}).slice(0,8).map(e=>e.tagName+'.'+e.className)}''')
            pg.screenshot(path=f'qa/v_{LANG}_m_text200.png',full_page=False)
            pg.evaluate('()=>window.scrollTo(0,2600)'); pg.screenshot(path=f'qa/v_{LANG}_m_text200_b.png')
        if name=='desktop':
            pg.click('#ck-accept'); r['accept_all']=json.loads(pg.evaluate('()=>localStorage.getItem("naya-cookie-choice")'))
            r['toast']=pg.inner_text('#toast')
        r['html_lang']=pg.evaluate('()=>document.documentElement.lang'); r['banner_text']=pg.inner_text('#ck-title') if pg.is_visible('#cookie') else None
        r['errors']=errs; r['external_requests']=ext
        res[name]=r; ctx.close()
    b.close()
print(json.dumps(res,indent=1))
