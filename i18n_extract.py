# Finds translation units in src/body.html (topmost elements with their own text) and translatable attributes.
from bs4 import BeautifulSoup, NavigableString, Comment
import json
ATTRS=['aria-label','data-ph','data-soon','alt','title']
def load():
    html=open('/workspace/naya-landing/src/body.html',encoding='utf-8').read()
    return BeautifulSoup(html,'html.parser')
def has_text(el):
    return any(isinstance(c,NavigableString) and not isinstance(c,Comment) and c.strip() for c in el.children)
def units(soup):
    out=[];attrs=[]
    def walk(el,inside):
        for c in el.children:
            if getattr(c,'name',None) is None: continue
            if c.has_attr('data-i18n-skip'): continue
            if c.name in ('script','style','svg'): continue
            u = (not inside) and has_text(c)
            if u: out.append(c)
            if not inside:
                if any(c.has_attr(a) and c[a].strip() for a in ATTRS): attrs.append(c)
            walk(c, inside or u)
    walk(soup,False)
    return out,attrs
if __name__=='__main__':
    soup=load(); us,ats=units(soup)
    for i,u in enumerate(us): print(f'u{i:03d}',u.name,'|',u.decode_contents().strip().replace('\n',' ')[:300])
    for i,a in enumerate(ats): print(f'a{i:03d}',a.name,{k:a[k] for k in ATTRS if a.has_attr(k)})
