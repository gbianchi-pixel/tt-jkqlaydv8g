  function parPortada(){const el=document.getElementById('pt-par');if(!el)return;
    /* teste (2026-12-11): três fotos da portada alternando — Reichlen c. 1951, Uhle 1899, Bianchi 2025 */
    const P=[['reichlen_6620','c. 1951',{pt:'Henry Reichlen: mulheres lavando roupa no canal ao lado do caminho calçado',es:'Henry Reichlen: mujeres lavando ropa en el canal junto al camino empedrado',en:'Henry Reichlen: women washing clothes in the canal beside the paved road'}],
      ['uhle_687','1899',{pt:'Max Uhle: o vale, a encosta em terraços e as ruínas',es:'Max Uhle: el valle, la ladera en terrazas y las ruinas',en:'Max Uhle: the valley, the terraced slope and the ruins'}],
      ['campo2025_211','2025',{pt:'Guilherme Bianchi: o vale e o povoado, para o norte',es:'Guilherme Bianchi: el valle y el pueblo, hacia el norte',en:'Guilherme Bianchi: the valley and the village, looking north'}]];
    const fs=P.map(p=>[(FIGS||[]).find(x=>x.id===p[0]),p]).filter(x=>x[0]);
    if(!fs.length){el.innerHTML='';return}
    el.innerHTML='<figure class="pt-fig pt-show">'+fs.map(([f,p],k)=>{const s=figSrc(f);return '<div class="pt-sl'+(k?'':' on')+'"><button type="button" data-pt-fig="'+esc(f.id)+'" aria-label="'+esc(f.titulo)+'">'+TT.th(f,s)+'<img src="'+esc(s)+'" alt="'+esc(f.titulo)+'" onerror="this.remove()"></button><figcaption><b>'+p[1]+'</b> '+esc(L3(p[2]))+'<span class="pt-cred">'+esc(f.citacao||'')+(f.licenca?' '+esc(f.licenca)+'.':'')+(f.link?' <a href="'+esc(f.link)+'" target="_blank" rel="noopener">'+esc(L3({pt:'Ver na origem',es:'Ver en el origen',en:'View at source'}))+' ↗</a>':'')+'</span></figcaption></div>'}).join('')+'</figure>';
    clearInterval(window.__ptT);const sl=el.querySelectorAll('.pt-sl');let k=0,pausa=false;
    el.onmouseenter=()=>pausa=true;el.onmouseleave=()=>pausa=false;
    if(sl.length>1&&!matchMedia('(prefers-reduced-motion: reduce)').matches)window.__ptT=setInterval(()=>{const v=document.getElementById('v-portada');if(pausa||(v&&v.hidden))return;sl[k].classList.remove('on');k=(k+1)%sl.length;sl[k].classList.add('on')},6000)}
