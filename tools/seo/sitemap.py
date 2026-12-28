import os,subprocess,datetime
import os.path as _p;W=os.environ.get("SLP_WEB",_p.abspath(_p.join(_p.dirname(__file__),"..","..")));B="https://www.strategicleverage.partners"
skip=("/lp/","/campana/","/recursos-gratuitos/d/")
changed=set(subprocess.run(["git","status","--porcelain"],cwd=W,capture_output=True,text=True).stdout.split())
today=datetime.date.today().isoformat()
rows=[]
for r,_,fs in os.walk(W):
    if ".git" in r: continue
    for f in fs:
        if f!="index.html": continue
        rel=os.path.relpath(os.path.join(r,f),W); u="/"+os.path.dirname(rel)+"/" if os.path.dirname(rel) else "/"
        if any(s in u for s in skip): continue
        if rel in changed or os.path.dirname(rel)+"/" in changed: lm=today
        else: lm=subprocess.run(["git","log","-1","--format=%cs","--",rel],cwd=W,capture_output=True,text=True).stdout.strip() or today
        d=u.count("/")-1
        pr="1.0" if u=="/" else ("0.5" if u in("/privacidad/","/terminos/","/seguridad/") else ("0.7" if u.startswith("/actualidad/") and u!="/actualidad/" else "0.9"))
        cf="weekly" if u in ("/","/actualidad/","/calendario-tributario-ecuador/") else "monthly"
        rows.append((u,lm,cf,pr))
rows.sort(key=lambda x:(-float(x[3]),x[0]))
x='<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+"".join(f'  <url><loc>{B}{u}</loc><lastmod>{lm}</lastmod><changefreq>{cf}</changefreq><priority>{pr}</priority></url>\n' for u,lm,cf,pr in rows)+'</urlset>\n'
open(W+"/sitemap.xml","w").write(x); print(len(rows),"urls")
