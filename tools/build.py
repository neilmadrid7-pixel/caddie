import json,os
from PIL import Image,ImageDraw
os.makedirs("dist",exist_ok=True)
course=open("/home/user/osm/santander_course.json").read()
s=open("src/index.html").read().replace("/*COURSE*/null",course).replace("/*IMGS*/null",open("/home/user/img/imgs.json").read()).replace("/*DEM*/null",open("/home/user/osm/dem.json").read()).replace("/*PINSHEETS*/{}",open("/home/user/osm/pinsheets.json").read() if __import__("os").path.exists("/home/user/osm/pinsheets.json") else "{}").replace("/*GREENS*/null",open("/home/user/osm/greens.json").read() if __import__("os").path.exists("/home/user/osm/greens.json") else "null")
open("dist/index.html","w").write(s)
for n in (192,512):
    im=Image.new("RGB",(n,n),"#0f1712");d=ImageDraw.Draw(im);u=n/16
    d.ellipse([u*2,u*2,u*14,u*14],fill="#2f5a35")
    d.ellipse([u*4.5,u*5.5,u*11.5,u*12.5],outline="#f4d35e",width=max(2,int(u*0.6)))
    d.line([u*8,u*4,u*8,u*10],fill="#ffffff",width=max(2,int(u*0.5)))
    d.polygon([(u*8,u*4),(u*11,u*5),(u*8,u*6)],fill="#e63946")
    d.ellipse([u*7.4,u*9.4,u*8.6,u*10.6],fill="#ffffff")
    im.save(f"dist/icon-{n}.png")
json.dump({"name":"Caddie","short_name":"Caddie","start_url":"./","scope":"./","display":"standalone","orientation":"portrait","background_color":"#0f1712","theme_color":"#0f1712",
 "icons":[{"src":"icon-192.png","sizes":"192x192","type":"image/png","purpose":"any maskable"},{"src":"icon-512.png","sizes":"512x512","type":"image/png","purpose":"any maskable"}]},open("dist/manifest.json","w"))
open("dist/sw.js","w").write("""const V='caddie-v2';const FILES=['./','index.html','manifest.json','icon-192.png','icon-512.png',...Array.from({length:18},(_,i)=>'img/h'+(i+1)+'.jpg')];
self.addEventListener('install',e=>{e.waitUntil(caches.open(V).then(c=>c.addAll(FILES)));self.skipWaiting()});
self.addEventListener('activate',e=>{e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x!==V).map(x=>caches.delete(x)))));self.clients.claim()});
self.addEventListener('fetch',e=>{if(e.request.method!=='GET')return;e.respondWith(fetch(e.request).then(r=>{const c=r.clone();caches.open(V).then(x=>x.put(e.request,c));return r}).catch(()=>caches.match(e.request,{ignoreSearch:true})))});
""")
print("ok",len(s))
