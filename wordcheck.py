import re,json,sys
ZH_BANNED=['治疗','治療','治愈','治癒','诊断','診斷','疗效','療效','药效','藥效','疗愈','療癒','医治','醫治','根治','治病','处方','處方','症状','症狀','疾病','病症','诊','診','疗程','療程','药方','藥方','改善病']
EN_BANNED=r'\b(treat\w*|heal|heals|healed|healing|healer\w*|cure|cures|cured|curing|curative|diagnos\w*|remed\w*|therap\w*|prescri\w*|symptom\w*|disease\w*|illness\w*)\b'
def strip_html(s): return re.sub(r'<[^>]+>','',s)
def zh_punct_issues(t):
    # ASCII punctuation touching a CJK character
    cj='[\u3400-\u9fff]'
    return re.findall(cj+r'[,.?!:;()]|[,.?!:;()]'+cj, t)
ok=True
for f in ['naya-beta.html','copy-en.md','copy-zh-hant.md','copy-zh-hans.md']:
    try: s=open(f,encoding='utf-8').read()
    except FileNotFoundError: print(f,'missing'); ok=False; continue
    if f.endswith('.html'): s=re.sub(r'data:[^")\s]+','',s)
    r={'em dash':s.count('\u2014'),'en dash':s.count('\u2013'),
       'en banned':re.findall(EN_BANNED,s,flags=re.I),'zh banned':[w for w in ZH_BANNED if w in s]}
    if f.endswith('.html'):
        r['utf8 meta']='<meta charset="utf-8">' in s
        r['outbound']=sorted(set(re.findall(r'(?:src|href)=\\?"(https?://[^"\\]+)',s)))
        D=json.loads(re.search(r'<script type="application/json" id="i18n">(.*?)</script>',s,re.S).group(1).replace('<\\/','</'))
        for L in ('zh-Hant-HK','zh-Hans'):
            txt=' '.join(strip_html(v) if isinstance(v,str) else ' '.join(v.values()) for v in D[L].values())
            r[L+' ascii punct next to CJK']=zh_punct_issues(txt)
            r[L+' Google Analytics in Latin']=txt.count('Google Analytics')
        txt_hant=' '.join(strip_html(v) for v in D['zh-Hant-HK'].values() if isinstance(v,str))
        txt_hans=' '.join(strip_html(v) for v in D['zh-Hans'].values() if isinstance(v,str))
        r['hans uses 「」']=txt_hans.count('「'); r['hant uses “”']=txt_hant.count('“')
    else:
        zh_only='\n'.join((ln.rstrip(' |').split(' | ')[-1] if ln.startswith('| ') else ln) for ln in s.splitlines())
        r['ascii punct next to CJK (Chinese column and prose)']=zh_punct_issues(zh_only) if 'zh' in f else None
    bad=r['em dash'] or r['en dash'] or r['en banned'] or r['zh banned'] or any(r.get(k) for k in r if 'ascii punct' in k)
    ok=ok and not bad
    print(f,r)
print('PASS' if ok else 'CHECK')
