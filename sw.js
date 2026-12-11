/* 离线缓存：页面外壳、步道数据、Leaflet。实时等待和地图瓦片不缓存，始终走网络。 */
var CACHE='uo27-shell-2026-12-10c';
var SHELL=['./','index.html','manifest.webmanifest','favicon.svg','icon-192.png','apple-touch-icon.png','data/paths-ioa.json','data/paths-usf.json','data/paths-epic.json'];
var LEAFLET=['https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css','https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js'];
self.addEventListener('install',function(e){
  e.waitUntil(caches.open(CACHE).then(function(c){
    // 逐个放进缓存：某一个文件失败不影响其他文件
    return Promise.all(SHELL.map(function(u){return c.add(u).catch(function(){})}).concat(LEAFLET.map(function(u){
      return fetch(u,{mode:'cors'}).then(function(r){if(r.ok)return c.put(u,r)}).catch(function(){})})));
  }).then(function(){return self.skipWaiting()}));
});
self.addEventListener('activate',function(e){
  e.waitUntil(caches.keys().then(function(ks){return Promise.all(ks.filter(function(k){return k.indexOf('uo27-shell-')===0&&k!==CACHE}).map(function(k){return caches.delete(k)}))}).then(function(){return self.clients.claim()}));
});
function put(req,res){if(res&&res.ok){var cp=res.clone();caches.open(CACHE).then(function(c){c.put(req,cp)})}return res}
// 先走网络（3 秒内），拿不到再用缓存：有网时总是最新版本，没网时照样能开
function netFirst(req){
  var nav=req.mode==='navigate';
  return caches.match(req,{ignoreSearch:true}).then(function(old){
    return new Promise(function(done){
      var settled=false,t=setTimeout(function(){if(old&&!settled){settled=true;done(old.clone())}},3000);
      fetch(req).then(function(res){clearTimeout(t);put(req,res);
        if(!settled){settled=true;done(res)}
        // 已经先用缓存页面回应了：只有内容确实变了（ETag、修改时间或长度不同）才提示刷新
        else if(nav&&res.ok){var sig=function(r){return r?(r.headers.get('etag')||r.headers.get('last-modified')||r.headers.get('content-length')):null},a=sig(old),b=sig(res);if(a&&b&&a!==b)tell()}
      }).catch(function(){clearTimeout(t);if(settled)return;settled=true;
        if(old)done(old.clone());
        // 只有打开页面时才用 index.html 兜底；数据文件拿不到就如实失败，页面会用自己存的那份
        else if(nav)caches.match('index.html').then(function(x){done(x||Response.error())});
        else done(Response.error())});
    });
  });
}
function tell(){self.clients.matchAll({type:'window'}).then(function(cs){cs.forEach(function(c){c.postMessage({type:'fresh-page'})})})}
function cacheFirst(req){return caches.match(req).then(function(r){return r||fetch(req).then(function(res){return put(req,res)})})}
self.addEventListener('fetch',function(e){
  var req=e.request;if(req.method!=='GET')return;
  var u=new URL(req.url);
  if(u.origin===self.location.origin){
    if(req.mode==='navigate'||/\.(html|json|webmanifest)$/.test(u.pathname)||/\/$/.test(u.pathname)){e.respondWith(netFirst(req));return}
    e.respondWith(cacheFirst(req));return;
  }
  if(LEAFLET.indexOf(req.url)>=0){e.respondWith(cacheFirst(req));return}
  // 其他（实时数据接口、地图瓦片）不拦截
});
