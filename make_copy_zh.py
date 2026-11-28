import json,re
D=json.load(open('build/i18n.json',encoding='utf-8'))
EN=D['en']
SECTIONS=[('頁首 Header',0,1),('1. 主視覺 Hero',2,7),('2. NAYA 可以幫你 What NAYA helps with',8,17),('3. 試用安排 How the beta works',18,30),
('4. 三步開始 Get started in 3 steps',31,69),('5. 測試者指南 Tester guide',70,90),('6. 意見回饋 Feedback',91,101),('7. 合作夥伴 Partner with us',102,108),
('8. 信任與私隱 Trust and privacy',109,120),('9. 常見問題 FAQ',121,130),('10. 候補名單 Waitlist',131,132),('11. 頁尾 Footer',133,138),('Cookie 橫幅 Cookie banner',139,148)]
SECTIONS_HANS={'頁首 Header':'页首 Header','1. 主視覺 Hero':'1. 主视觉 Hero','2. NAYA 可以幫你 What NAYA helps with':'2. NAYA 能帮你做什么 What NAYA helps with','3. 試用安排 How the beta works':'3. 内测安排 How the beta works','4. 三步開始 Get started in 3 steps':'4. 三步开始 Get started in 3 steps','5. 測試者指南 Tester guide':'5. 内测指南 Tester guide','6. 意見回饋 Feedback':'6. 反馈 Feedback','7. 合作夥伴 Partner with us':'7. 合作伙伴 Partner with us','8. 信任與私隱 Trust and privacy':'8. 信任与隐私 Trust and privacy','9. 常見問題 FAQ':'9. 常见问题 FAQ','10. 候補名單 Waitlist':'10. 候补名单 Waitlist','11. 頁尾 Footer':'11. 页脚 Footer','Cookie 橫幅 Cookie banner':'Cookie 横幅 Cookie banner'}
def txt(v):
    if isinstance(v,dict): return ' / '.join(f'{k}: {x}' for k,x in v.items())
    v=re.sub(r'<span class="sr">([^<]*)</span>',r'\1',v)
    v=re.sub(r'<[^>]+>','',v).replace('&amp;','&').replace('|','／')
    return re.sub(r'\s+',' ',v).strip()
def build(L,fn,title,intro,notes,sec_map=None):
    d=D[L]; out=[f'# {title}','',*intro,'']
    out+=['## 頁面資料 Page details' if L.endswith('HK') else '## 页面信息 Page details','','| | EN | 中文 |','|---|---|---|']
    for k,lab in (('meta.title','Title'),('meta.desc','Description')): out.append(f'| {lab} | {txt(EN[k])} | {txt(d[k])} |')
    out.append('')
    for name,a,b in SECTIONS:
        out+=[f'## {sec_map.get(name,name) if sec_map else name}','','| Key | EN | 中文 |','|---|---|---|']
        keys=[f'u{i:03d}' for i in range(a,b+1)]
        if a==91: keys=keys[:6]+['wc.title','wc.body','wc.qrchip','wc.qrtext','wc.id']+keys[6:]
        for k in keys:
            if k not in EN: continue
            zh=d.get(k)
            if zh is None: zh_t='（同英文，不需翻譯）' if L.endswith('HK') else '（同英文，无需翻译）'
            else: zh_t=txt(zh)
            out.append(f'| {k} | {txt(EN[k])} | {zh_t} |')
        out.append('')
    out+=['## 無障礙標籤及提示 Labels and messages' if L.endswith('HK') else '## 无障碍标签及提示 Labels and messages','','| Key | EN | 中文 |','|---|---|---|']
    for k in sorted(x for x in EN if x.startswith('a'))+['wc.qr']: out.append(f'| {k} | {txt(EN[k])} | {txt(d.get(k,EN[k]))} |')
    for k in ('js.saved','js.ph','js.settings','js.hideSettings'): out.append(f'| {k} | {EN[k]} | {d[k]} |')
    out+=['',*notes,'']
    open(fn,'w',encoding='utf-8').write('\n'.join(out))
HANT_INTRO=['繁體中文版（香港讀者），草稿 1，2026 年 11 月 15 日。根據已批准的英文草稿 2 翻譯，意譯而非逐字翻譯。只是本機檔案，沒有發佈。',
'Traditional Chinese for Hong Kong readers. Draft 1, 15 Nov 2026, from approved English draft 2. Local file only, not published.','',
'- 用語跟隨 NAYA 應用程式的繁體中文：玉兔、花園、體質測驗、滋養、我的、檢查、驗證碼、電郵、私隱、登入、應用程式、「養生建議，並非醫療建議」。',
'- 書面語加香港常用詞，不用粵語口語。引號用「」。',
'- 【待確認】To confirm：仍需 Viv 確認的內容。【預留】Placeholder：仍未有的連結或圖片。',
'- 在頁面上切換語言：右上角 EN／繁／简，選擇會被記住；也可在網址加 ?lang=zh-Hant-HK。']
HANT_NOTES=['## 【待確認】To confirm（與英文版相同的 4 項，加上步驟次序）','',
'1. 【待確認】三個步驟的次序（先登入，再試第一天）是否與測試者在應用程式中看到的一致。（只在本文件標示，頁面上沒有標籤。）',
'2. 【待確認】「NAYA 不會保留你檢查時拍的照片」需與更新後的私隱聲明一致。（u112）',
'3. 【待確認】常見問題：用電郵刪除帳戶和資料、「從這次試用中學習改進」、試用後花園一直屬於你。（u128、u130；Google Analytics 一句已確認。）',
'4. 【待確認】「十分鐘以內」完成問卷。（u098）','',
'## 請 Viv 看看的用詞 Wording to check','',
'- 「試用」對應 beta（「開始試用」、「邀請制試用」）。香港也常說「測試版」或「搶先試用」，可以按喜好更換。',
'- 「檢查」沿用應用程式對 check-in（拍舌頭照片）的叫法。這個詞在香港略帶身體檢查的感覺；如想更輕鬆，可考慮「打卡」或「每日觀察」，但要與應用程式一起改。',
'- 「中醫師」：香港的「註冊中醫」是受規管的稱謂，頁面只用「中醫師」作一般稱呼。',
'- 免責聲明用應用程式原句「養生建議，並非醫療建議」，意思與 Viv 指定的「養生建議，並非醫療意見」相同。',
'- iPhone 和 Android 的選單名稱（「分享」、「加至主畫面」、「以網頁 App 開啟」、「編輯動作」、「安裝應用程式」、「安裝並建立捷徑」）是按繁體中文介面翻譯的，並在括號附上英文。最好在設為繁體中文（香港）的手機上核對一次。',
'- 「為甚麼」、「甚麼」用香港常見寫法（台灣多寫「什麼」）。',
'- 微信部分沿用香港常見說法「QR code」和「WeChat ID」，簡體版則用「二維碼」和「微信號」。繁體版 WhatsApp 排在前面。','',
'## 仍未有的內容 Still missing','',
'- WhatsApp 群組連結、微信群組 QR code、WeChat ID、問卷連結、候補名單連結、更新後的私隱聲明（需提及 Google Analytics）、8 張安裝截圖（最好有繁體中文介面版本）。']
HANS_INTRO=['简体中文版（新加坡及中国内地读者），草稿 1，2026 年 11 月 15 日。根据已批准的英文草稿 2 翻译，意译而非逐字翻译。仅为本地文件，未发布。',
'Simplified Chinese for Singapore and mainland readers. Draft 1, 15 Nov 2026, from approved English draft 2. Local file only, not published.','',
'- 产品用语沿用 NAYA App：玉兔、花园、体质测验、滋养、我的、检查、验证码、“养生建议，并非医疗建议”。',
'- 一般用语按新加坡和内地读者习惯：登录、邮箱、隐私、账户、App、主屏幕、内测。引号用“”。',
'- 【待确认】To confirm：仍需 Viv 确认的内容。【占位】Placeholder：尚未提供的链接或图片。',
'- 页面切换语言：右上角 EN／繁／简，选择会被记住；也可在网址后加 ?lang=zh-Hans。']
HANS_NOTES=['## 【待确认】To confirm（与英文版相同的 4 项，加上步骤顺序）','',
'1. 【待确认】三个步骤的顺序（先登录，再试第一天）是否与用户在 App 里看到的一致。（仅在本文件标注，页面上没有标签。）',
'2. 【待确认】“NAYA 不会保留你检查时拍的照片”需与更新后的隐私声明一致。（u112）',
'3. 【待确认】常见问题：发邮件删除账户和数据、“从这次内测中学习改进”、内测后花园一直属于你。（u128、u130；Google Analytics 一句已确认。）',
'4. 【待确认】“十分钟以内”填完问卷。（u098）','',
'## 请 Viv 看看的用词 Wording to check','',
'- 重要：App 的简体中文目前用的是港台用词，例如“私隐”、“电邮”、“登入”、“应用程式”、“帐户”、“网络连线”。本页按内地和新加坡读者习惯改用“隐私”、“邮箱/邮件”、“登录”、“App”、“账户”。建议 App 也一起改，否则用户会在页面和 App 看到两种说法。如想与 App 完全一致，可以改回。',
'- “内测”对应 beta（“开始内测”、“受邀内测”）。内地读者很熟悉；新加坡读者也能看懂，也可考虑“抢先体验”。',
'- “检查”沿用 App 对 check-in（拍舌头照片）的叫法。在内地容易联想到医院体检，建议考虑改为“打卡”或“每日观察”，需与 App 一起改。',
'- 免责声明用 App 原句“养生建议，并非医疗建议”，与 Viv 指定的“养生建议，并非医疗意见”意思相同。',
'- iPhone 和 Android 的菜单名称（“共享”、“添加到主屏幕”、“作为网页 App 打开”、“编辑操作”、“安装应用”、“安装并创建快捷方式”）按简体中文界面翻译，并在括号里附上英文。建议在简体中文手机上核对一次。',
'- 已确认：内地用户用微信群，新加坡和香港用户用 WhatsApp 群。简体版把微信放在前面，英文版和繁体版把 WhatsApp 放在前面。“不要在群里分享个人健康信息”这句同时适用于两个群。',
'- “中医师”作一般称呼。','',
'## 尚未提供的内容 Still missing','',
'- WhatsApp 群链接、微信群二维码、微信号、问卷链接、候补名单链接、更新后的隐私声明（需提及 Google Analytics）、8 张安装截图（最好有简体中文界面版本）。']
build('zh-Hant-HK','copy-zh-hant.md','NAYA 試用登陸頁：繁體中文文案（給 Viv 審閱）',HANT_INTRO,HANT_NOTES)
build('zh-Hans','copy-zh-hans.md','NAYA 内测落地页：简体中文文案（供 Viv 审阅）',HANS_INTRO,HANS_NOTES,SECTIONS_HANS)
print('ok')
