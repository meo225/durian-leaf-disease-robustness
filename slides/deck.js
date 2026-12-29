const SEC=["I. Đặt bài toán","II. Phương pháp","III. Dữ liệu","IV. Thực nghiệm","V. Kết luận","VI. Tài liệu tham khảo"];
const $=s=>document.querySelector(s), slides=[...document.querySelectorAll('.slide')];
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
function fit(){const r=$('#stage').getBoundingClientRect(),k=Math.min(r.width/1920,r.height/1080)*(document.body.classList.contains('full')?1:.97);
  slides.forEach(s=>{s.style.transform=`scale(${k})`;s.style.left=(r.width-1920*k)/2+'px';s.style.top=(r.height-1080*k)/2+'px'})}
function show(i){
  cur=Math.max(0,Math.min(slides.length-1,i));const s=slides[cur];
  slides.forEach((x,k)=>x.classList.toggle('on',k===cur));links.forEach((x,k)=>x.classList.toggle('on',k===cur));
  links[cur].scrollIntoView({block:'nearest'});
  $('#pos').textContent=`${cur+1} / ${slides.length}`;$('#notes').innerHTML=s.querySelector('.notes').innerHTML;
  if(location.hash!=='#'+(cur+1)) history.replaceState(null,'','#'+(cur+1));
}
const toggle=(c,b)=>{const off=document.body.classList.toggle(c);localStorage[c]=off?1:'';b.setAttribute('aria-pressed',!off);fit()};
for(const [c,b] of [['nonotes','#bN']]){if(localStorage[c])document.body.classList.add(c);$(b).setAttribute('aria-pressed',!localStorage[c]);$(b).onclick=()=>toggle(c,$(b))}
const full=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();
document.addEventListener('fullscreenchange',()=>{document.body.classList.toggle('full',!!document.fullscreenElement);fit()});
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
  else if(k==='n')$('#bN').click();else if(k==='f')full()});
addEventListener('hashchange',()=>show((parseInt(location.hash.slice(1))||1)-1));
new ResizeObserver(fit).observe($('#stage'));
const setW=w=>{w=w<40?0:Math.min(520,Math.max(52,w));document.body.style.setProperty('--tocw',w+'px');document.body.classList.toggle('toc-hide',!w);document.body.classList.toggle('toc-narrow',w>0&&w<150);try{localStorage.tocW=w}catch{}fit()};
{let w=270;try{if(localStorage.tocW!==undefined)w=+localStorage.tocW}catch{}setW(w);
 const g=$('#grip');g.addEventListener('pointerdown',e=>{e.preventDefault();g.setPointerCapture(e.pointerId);g.classList.add('on');document.body.style.cursor='col-resize'});
 g.addEventListener('pointermove',e=>{if(g.classList.contains('on'))setW(e.clientX)});
 g.addEventListener('pointerup',()=>{g.classList.remove('on');document.body.style.cursor=''});
 g.addEventListener('dblclick',()=>setW(270))}
fit();show((parseInt(location.hash.slice(1))||1)-1);
let ver;if(location.protocol.startsWith('http')&&!location.search.includes('check'))setInterval(async()=>{try{const v=await(await fetch('/__version')).text();if(ver&&v!==ver)location.reload();ver=v}catch{}},1500);
// ?check: liệt kê phần tử tràn khung, ảnh hỏng, để kiểm tra tự động
if(location.search.includes('check'))addEventListener('load',async()=>{await document.fonts.ready;const out=[];
  slides.forEach((s,i)=>{slides.forEach(x=>x.classList.remove('on'));s.classList.add('on');s.style.transform='none';s.style.left=s.style.top='0px';
    const b=s.querySelector('.body');if(!b)return;const B=b.getBoundingClientRect();let mb=0,mr=0;
    b.querySelectorAll('*').forEach(e=>{const r=e.getBoundingClientRect();mb=Math.max(mb,r.bottom);mr=Math.max(mr,r.right);if(e.scrollWidth>e.clientWidth+2&&e.clientWidth)out.push(`${i+1}: tràn ngang ${e.tagName}.${e.className}`)});
    out.push(`${i+1}: đáy ${Math.round(mb-B.bottom)} phải ${Math.round(mr-B.right)}`);
    b.querySelectorAll('*').forEach(e=>{if(![...e.childNodes].some(n=>n.nodeType===3&&n.textContent.trim()))return;const sv=e.closest('svg');let px=parseFloat(getComputedStyle(e).fontSize);if(sv&&sv.viewBox.baseVal.width)px*=sv.getBoundingClientRect().width/sv.viewBox.baseVal.width;if(px<26)out.push(`${i+1}: chữ nhỏ ${px.toFixed(0)}px "${e.textContent.trim().slice(0,40)}"`)});});
  document.querySelectorAll('.slide img').forEach(m=>{if(!m.naturalWidth)out.push('ảnh hỏng '+m.src)});
  document.title='CHECK';document.body.innerHTML='<pre id="check">'+out.join('\n')+'</pre>'});
