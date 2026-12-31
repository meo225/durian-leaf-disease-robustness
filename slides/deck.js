const SEC=["I. Đặt bài toán","II. Phương pháp","III. Dữ liệu","IV. Thực nghiệm","V. Kết luận","VI. Tài liệu tham khảo"];
const $=s=>document.querySelector(s), slides=[...document.querySelectorAll('.slide')], body=document.body;
const CHECK=location.search.includes('check');
// ?presenter: cửa sổ diễn giả bật ra từ cửa sổ chính (phím P). Cửa sổ chính vẫn là màn hình slide để chiếu hoặc chia sẻ.
const PRES=new URLSearchParams(location.search).has('presenter');
if(PRES)body.classList.add('presenter');
let cur=0,lastSec='';
slides.forEach((s,i)=>{
  const sec=s.dataset.sec;
  if(sec!==undefined&&sec!=='') s.insertAdjacentHTML('afterbegin',`<div class="nav">${SEC.map((t,k)=>`<span class="${k==sec?'on':''}">${t}</span>`).join('')}</div>`);
  s.insertAdjacentHTML('beforeend',`<div class="num">${i+1}</div>`);
  const g=s.dataset.group||SEC[sec]||'';
  if(g!==lastSec){$('#toc').insertAdjacentHTML('beforeend',`<h4>${g}</h4>`);lastSec=g}
  $('#toc').insertAdjacentHTML('beforeend',`<a href="#${i+1}"><b>${i+1}</b><span>${s.dataset.title}</span></a>`);
});
const links=[...document.querySelectorAll('#toc a')];
function fit(){const r=$('#stage').getBoundingClientRect(),k=Math.min(r.width/1920,r.height/1080)*(body.classList.contains('full')||body.classList.contains('casting')?1:.97);
  slides.forEach(s=>{s.style.transform=`scale(${k})`;s.style.left=(r.width-1920*k)/2+'px';s.style.top=(r.height-1080*k)/2+'px'});renderNext()}

// ---------- Đồng bộ giữa cửa sổ chính và cửa sổ diễn giả ----------
// Gửi qua BroadcastChannel và postMessage cùng lúc: khi mở bằng file:// một trong hai cách có thể không chạy.
const chan='BroadcastChannel' in window?new BroadcastChannel('cs406-deck'):null;
let pop=null;                                   // cửa sổ diễn giả, ở cửa sổ chính
let linked=PRES||!!sessionStorage.linked;       // chỉ đồng bộ khi đã mở chế độ diễn giả, để hai tab thường không kéo nhau
function send(m){if(!linked)return;m.deck='cs406';try{chan&&chan.postMessage(m)}catch{}
  for(const w of [pop,window.opener])try{w&&!w.closed&&w.postMessage(m,'*')}catch{}}
function recv(m){if(!m||m.deck!=='cs406')return;
  if(m.hello&&!PRES){linked=true;sessionStorage.linked=1;cast(true);send({i:cur,here:1});return}  // cửa sổ diễn giả vừa mở hoặc vừa tải lại
  if(!linked)return;
  if(PRES&&m.ping){send({hello:1});return}      // cửa sổ chính vừa tải lại: báo là cửa sổ diễn giả vẫn mở
  if(typeof m.i==='number'&&m.i!==cur)show(m.i,true);
  if(PRES&&m.here)mainState(true);if(PRES&&m.bye)mainState(false);
  if(!PRES&&m.bye)cast(false)}                  // cửa sổ diễn giả đã đóng
if(chan)chan.onmessage=e=>recv(e.data);
addEventListener('message',e=>recv(e.data));

function show(i,remote){
  cur=Math.max(0,Math.min(slides.length-1,i));const s=slides[cur];
  slides.forEach((x,k)=>x.classList.toggle('on',k===cur));links.forEach((x,k)=>x.classList.toggle('on',k===cur));
  if(!PRES)links[cur].scrollIntoView({block:'nearest'});
  $('#pos').textContent=`${cur+1} / ${slides.length}`;
  const who=s.dataset.who;
  $('#notes').dataset.who=who||'';
  $('#notes').innerHTML=`<div class="nh"><span>${cur+1}. ${s.dataset.title}</span>${who?`<b>${who}</b>`:''}</div>`+s.querySelector('.notes').innerHTML;
  $('#notes').scrollTop=0;
  renderNext();
  if(location.hash!=='#'+(cur+1)) history.replaceState(null,'','#'+(cur+1));
  if(!remote)send({i:cur});
}
const toggle=(c,b)=>{const off=body.classList.toggle(c);localStorage[c]=off?1:'';b.setAttribute('aria-pressed',!off);fit()};
for(const [c,b] of [['nonotes','#bN']]){if(localStorage[c])body.classList.add(c);$(b).setAttribute('aria-pressed',!localStorage[c]);$(b).onclick=()=>toggle(c,$(b))}
const full=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();
document.addEventListener('fullscreenchange',()=>{body.classList.toggle('full',!!document.fullscreenElement);fit()});
$('#prev').onclick=()=>show(cur-1);$('#next').onclick=()=>show(cur+1);$('#bF').onclick=full;
// Bấm vào một phần tư bên trái của khung thì lùi, một phần tư bên phải thì tiến. Bấm link hoặc kéo chuột bôi đen chữ thì không chuyển.
const side=e=>{if(e.target.closest('a'))return 0;const r=$('#stage').getBoundingClientRect(),x=(e.clientX-r.left)/r.width;return x<.25?-1:x>.75?1:0};
const hint=d=>{$('#stage').classList.toggle('lui',d<0&&cur>0);$('#stage').classList.toggle('tien',d>0&&cur<slides.length-1)};
$('#stage').addEventListener('mousemove',e=>hint(side(e)));$('#stage').addEventListener('mouseleave',()=>hint(0));
let downX=0;$('#stage').addEventListener('mousedown',e=>{downX=e.clientX;if(e.detail>1&&side(e))e.preventDefault()});  // bấm nhanh liên tiếp thì không bôi đen chữ
$('#stage').addEventListener('click',e=>{const d=side(e);if(!d||Math.abs(e.clientX-downX)>5)return;show(cur+d);hint(d)});
addEventListener('keydown',e=>{if(e.ctrlKey||e.metaKey||e.altKey)return;const k=e.key;
  if(['ArrowRight','PageDown',' '].includes(k)){if(k===' '&&e.target.tagName==='BUTTON')return;e.preventDefault();show(cur+1)}
  else if(['ArrowLeft','PageUp'].includes(k)){e.preventDefault();show(cur-1)}
  else if(k==='Home')show(0);else if(k==='End')show(slides.length-1);
  else if(k==='n'&&!PRES)$('#bN').click();else if(k==='f')full();
  else if(k==='p'&&!CHECK)PRES?window.close():openPresenter();
  else if(k==='Escape'&&body.classList.contains('casting'))cast(false)});  // Esc: hiện lại mục lục, ghi chú, thanh nút
addEventListener('hashchange',()=>show((parseInt(location.hash.slice(1))||1)-1));
new ResizeObserver(fit).observe($('#stage'));
const setW=w=>{w=w<40?0:Math.min(520,Math.max(52,w));body.style.setProperty('--tocw',w+'px');body.classList.toggle('toc-hide',!w);body.classList.toggle('toc-narrow',w>0&&w<150);try{localStorage.tocW=w}catch{}fit()};
{let w=270;try{if(localStorage.tocW!==undefined)w=+localStorage.tocW}catch{}setW(w);
 const g=$('#grip');g.addEventListener('pointerdown',e=>{e.preventDefault();g.setPointerCapture(e.pointerId);g.classList.add('on');body.style.cursor='col-resize'});
 g.addEventListener('pointermove',e=>{if(g.classList.contains('on'))setW(e.clientX)});
 g.addEventListener('pointerup',()=>{g.classList.remove('on');body.style.cursor=''});
 g.addEventListener('dblclick',()=>setW(270))}

// ---------- Chế độ diễn giả (giống Presenter view của Canva) ----------
// Cửa sổ chính ở lại làm màn hình slide. Cửa sổ diễn giả bật ra, hiện slide bên trái, lời thuyết trình bên phải, slide tiếp theo và đồng hồ.
// Có màn hình phụ: cửa sổ chính toàn màn hình trên màn hình phụ (máy chiếu), cửa sổ diễn giả nằm ở màn hình đang dùng.
// Họp trực tuyến: chia sẻ cửa sổ chính (hoặc tab của nó) trên Meet, Zoom, Teams; cửa sổ diễn giả chỉ mình thấy.
async function openPresenter(){
  if(pop&&!pop.closed){pop.focus();return}
  const url=location.href.split(/[?#]/)[0]+'?presenter#'+(cur+1);
  let feat=`popup,width=${Math.min(1440,screen.availWidth)},height=${Math.min(880,screen.availHeight)}`;
  try{if(screen.isExtended&&'getScreenDetails' in window){   // Chrome, Edge hỏi quyền quản lý cửa sổ ở lần đầu
    const d=await getScreenDetails(),here=d.currentScreen,other=d.screens.find(s=>s!==here);
    if(other){if(!document.fullscreenElement)await document.documentElement.requestFullscreen({screen:other});
      feat=`popup,left=${here.availLeft},top=${here.availTop},width=${here.availWidth},height=${here.availHeight}`}}}catch{}
  pop=window.open(url,'cs406-presenter',feat);
  if(!pop){alert('Trình duyệt đã chặn cửa sổ bật lên. Hãy cho phép cửa sổ bật lên cho trang này rồi nhấn P lần nữa.');return}
  linked=true;sessionStorage.linked=1;cast(true);pop.focus()}
// Khi cửa sổ diễn giả đang mở, cửa sổ chính chỉ hiện slide: ẩn mục lục, ô ghi chú và thanh nút
function cast(on){if(PRES||body.classList.contains('casting')===on)return;body.classList.toggle('casting',on);
  $('#bP').setAttribute('aria-pressed',on);$('#bP').textContent=on?'Đang mở chế độ diễn giả':'Chế độ diễn giả';fit()}
function popState(){if(pop&&pop.closed){pop=null;cast(false)}}
$('#bP').onclick=openPresenter;
if(!PRES){setInterval(popState,1000);addEventListener('beforeunload',()=>send({bye:1}))}

function renderNext(){
  if(!PRES)return;const box=$('#pthumb'),n=slides[cur+1];
  $('#pnextT').textContent=n?`${cur+2}. ${n.dataset.title}`:'Đây là slide cuối';
  box.replaceChildren();if(!n||!box.clientHeight)return;
  const k=box.clientHeight/1080,c=n.cloneNode(true);
  c.querySelectorAll('[id]').forEach(e=>e.removeAttribute('id'));
  c.classList.add('on');c.style.transform=`scale(${k})`;c.style.left=c.style.top='0px';
  box.style.width=1920*k+'px';box.append(c)}
function mainState(on){$('#pmain').textContent=on?'● Đã nối với cửa sổ slide':'Chưa nối với cửa sổ slide';$('#pmain').classList.toggle('on',on)}
// Đồng hồ bấm giờ: giữ qua lần tải lại trang (serve.py tự tải lại khi sửa file)
let T={acc:0,since:null};try{T=JSON.parse(sessionStorage.timer)||T}catch{}
const saveT=()=>sessionStorage.timer=JSON.stringify(T);
const tNow=()=>T.acc+(T.since?Date.now()-T.since:0);
function tick(){const s=Math.floor(tNow()/1000),p=n=>String(n).padStart(2,'0');
  $('#ptime').textContent=(s>=3600?Math.floor(s/3600)+':':'')+p(Math.floor(s/60)%60)+':'+p(s%60);
  $('#ptime').classList.toggle('paused',!T.since);$('#pPause').textContent=T.since?'Tạm dừng':'Tiếp tục';
  $('#pclock').textContent=new Date().toLocaleTimeString('vi-VN',{hour:'2-digit',minute:'2-digit'})}
if(PRES){
  if(T.since===null&&!T.acc){T.since=Date.now();saveT()}
  $('#pPause').onclick=()=>{if(T.since){T.acc=tNow();T.since=null}else T.since=Date.now();saveT();tick()};
  $('#pReset').onclick=()=>{T={acc:0,since:T.since?Date.now():null};saveT();tick()};
  $('#pExit').onclick=()=>window.close();
  setInterval(tick,500);tick();mainState(false);
  document.title='Diễn giả - '+document.title;
  // Cỡ chữ lời thuyết trình
  const setFs=v=>{v=Math.min(40,Math.max(14,v));body.style.setProperty('--nfs',v+'px');try{localStorage.nfs=v}catch{}};
  setFs(+localStorage.nfs||22);
  $('#pSm').onclick=()=>setFs((+localStorage.nfs||22)-2);$('#pLg').onclick=()=>setFs((+localStorage.nfs||22)+2);
  // Kéo thanh giữa để chia lại slide và ghi chú
  const g=$('#pgrip'),setP=w=>{if(w)body.style.setProperty('--pw',Math.min(innerWidth-320,Math.max(360,w))+'px');else body.style.removeProperty('--pw');try{localStorage.pw=w||''}catch{}fit()};
  if(+localStorage.pw)body.style.setProperty('--pw',+localStorage.pw+'px');
  g.addEventListener('pointerdown',e=>{e.preventDefault();g.setPointerCapture(e.pointerId);g.classList.add('on');body.style.cursor='col-resize'});
  g.addEventListener('pointermove',e=>{if(g.classList.contains('on'))setP(e.clientX)});
  g.addEventListener('pointerup',()=>{g.classList.remove('on');body.style.cursor=''});
  g.addEventListener('dblclick',()=>setP(0))}

fit();show((parseInt(location.hash.slice(1))||1)-1,PRES);
if(PRES){send({hello:1});addEventListener('beforeunload',()=>send({bye:1}))}
else if(linked&&!CHECK)send({ping:1});
let ver;if(location.protocol.startsWith('http')&&!CHECK)setInterval(async()=>{try{const v=await(await fetch('/__version')).text();if(ver&&v!==ver)location.reload();ver=v}catch{}},1500);
// ?check: liệt kê phần tử tràn khung, ảnh hỏng, để kiểm tra tự động
if(CHECK)addEventListener('load',async()=>{await document.fonts.ready;const out=[];
  slides.forEach((s,i)=>{slides.forEach(x=>x.classList.remove('on'));s.classList.add('on');s.style.transform='none';s.style.left=s.style.top='0px';
    const b=s.querySelector('.body');if(!b)return;const B=b.getBoundingClientRect();let mb=0,mr=0;
    b.querySelectorAll('*').forEach(e=>{const r=e.getBoundingClientRect();mb=Math.max(mb,r.bottom);mr=Math.max(mr,r.right);if(e.scrollWidth>e.clientWidth+2&&e.clientWidth)out.push(`${i+1}: tràn ngang ${e.tagName}.${e.className}`)});
    out.push(`${i+1}: đáy ${Math.round(mb-B.bottom)} phải ${Math.round(mr-B.right)}`);
    b.querySelectorAll('*').forEach(e=>{if(![...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim()))return;const sv=e.closest('svg');let px=parseFloat(getComputedStyle(e).fontSize);if(sv&&sv.viewBox.baseVal.width)px*=sv.getBoundingClientRect().width/sv.viewBox.baseVal.width;if(px<26)out.push(`${i+1}: chữ nhỏ ${px.toFixed(0)}px "${e.textContent.trim().slice(0,40)}"`)});});
  document.querySelectorAll('.slide img').forEach(m=>{if(!m.naturalWidth)out.push('ảnh hỏng '+m.src)});
  document.title='CHECK';document.body.innerHTML='<pre id="check">'+out.join('\n')+'</pre>'});
