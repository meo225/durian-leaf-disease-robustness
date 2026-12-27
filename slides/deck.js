const SEC=["I. Đặt bài toán","II. Dữ liệu","III. Phương pháp","IV. Kết quả","V. Thảo luận","VI. Kết luận"];
const $=s=>document.querySelector(s), slides=[...document.querySelectorAll('.slide')];
const KIND={moi:'Mới',sua:'Sửa',giu:'Giữ'};
let cur=0,lastSec='';
slides.forEach((s,i)=>{
  const sec=s.dataset.sec;
  if(sec!==undefined&&sec!=='') s.insertAdjacentHTML('afterbegin',`<div class="nav">${SEC.map((t,k)=>`<span class="${k==sec?'on':''}">${t}</span>`).join('')}</div>`);
  s.insertAdjacentHTML('beforeend',`<div class="num">${i+1}</div>`);
  const d=s.querySelector('.diff'),k=d.dataset.kind,g=s.dataset.group||SEC[sec]||'';
  if(g!==lastSec){$('#toc').insertAdjacentHTML('beforeend',`<h4>${g}</h4>`);lastSec=g}
  $('#toc').insertAdjacentHTML('beforeend',`<a href="#${i+1}"><b>${i+1}</b><span>${s.dataset.title}</span><em class="tag ${k}">${KIND[k]}</em></a>`);
});
const links=[...document.querySelectorAll('#toc a')];
function fit(){const r=$('#stage').getBoundingClientRect(),k=Math.min(r.width/1920,r.height/1080)*(document.body.classList.contains('full')?1:.97);
  slides.forEach(s=>{s.style.transform=`scale(${k})`;s.style.left=(r.width-1920*k)/2+'px';s.style.top=(r.height-1080*k)/2+'px'})}
function show(i){
  cur=Math.max(0,Math.min(slides.length-1,i));const s=slides[cur],d=s.querySelector('.diff');
  slides.forEach((x,k)=>x.classList.toggle('on',k===cur));links.forEach((x,k)=>x.classList.toggle('on',k===cur));
  links[cur].scrollIntoView({block:'nearest'});
  $('#pos').textContent=`${cur+1} / ${slides.length}`;$('#notes').innerHTML=s.querySelector('.notes').innerHTML;
  const old=(d.dataset.old||'').split(',').filter(Boolean);
  $('#cmp').innerHTML=`<h3><em class="tag ${d.dataset.kind}">${KIND[d.dataset.kind]}</em> So với slide giữa kỳ</h3>`+
    (old.length?old.map(p=>`<img src="assets/giua-ky/${p.padStart(2,'0')}.png" alt="Slide giữa kỳ trang ${p}"><small>Giữa kỳ, trang ${p}</small>`).join(''):'<small>Không có slide tương ứng ở bản giữa kỳ.</small>')+d.innerHTML;
  if(location.hash!=='#'+(cur+1)) history.replaceState(null,'','#'+(cur+1));
}
const toggle=(c,b)=>{const off=document.body.classList.toggle(c);localStorage[c]=off?1:'';b.setAttribute('aria-pressed',!off);fit()};
for(const [c,b] of [['nocmp','#bC'],['nonotes','#bN']]){if(localStorage[c])document.body.classList.add(c);$(b).setAttribute('aria-pressed',!localStorage[c]);$(b).onclick=()=>toggle(c,$(b))}
const full=()=>document.fullscreenElement?document.exitFullscreen():document.documentElement.requestFullscreen();
document.addEventListener('fullscreenchange',()=>{document.body.classList.toggle('full',!!document.fullscreenElement);fit()});
$('#prev').onclick=()=>show(cur-1);$('#next').onclick=()=>show(cur+1);$('#bF').onclick=full;
addEventListener('keydown',e=>{if(e.ctrlKey||e.metaKey||e.altKey)return;const k=e.key;
  if(['ArrowRight','PageDown',' '].includes(k)){if(k===' '&&e.target.tagName==='BUTTON')return;e.preventDefault();show(cur+1)}
  else if(['ArrowLeft','PageUp'].includes(k)){e.preventDefault();show(cur-1)}
  else if(k==='Home')show(0);else if(k==='End')show(slides.length-1);
  else if(k==='c')$('#bC').click();else if(k==='n')$('#bN').click();else if(k==='f')full()});
addEventListener('hashchange',()=>show((parseInt(location.hash.slice(1))||1)-1));
new ResizeObserver(fit).observe($('#stage'));
fit();show((parseInt(location.hash.slice(1))||1)-1);
let ver;if(location.protocol.startsWith('http')&&!location.search.includes('check'))setInterval(async()=>{try{const v=await(await fetch('/__version')).text();if(ver&&v!==ver)location.reload();ver=v}catch{}},1500);
// ?check: liệt kê phần tử tràn khung, ảnh hỏng, để kiểm tra tự động
if(location.search.includes('check'))addEventListener('load',async()=>{await document.fonts.ready;const out=[];
  slides.forEach((s,i)=>{slides.forEach(x=>x.classList.remove('on'));s.classList.add('on');s.style.transform='none';s.style.left=s.style.top='0px';
    const b=s.querySelector('.body');if(!b)return;const B=b.getBoundingClientRect();let mb=0,mr=0;
    b.querySelectorAll('*').forEach(e=>{const r=e.getBoundingClientRect();mb=Math.max(mb,r.bottom);mr=Math.max(mr,r.right);if(e.scrollWidth>e.clientWidth+2&&e.clientWidth)out.push(`${i+1}: tràn ngang ${e.tagName}.${e.className}`)});
    out.push(`${i+1}: đáy ${Math.round(mb-B.bottom)} phải ${Math.round(mr-B.right)}`);});
  document.querySelectorAll('.slide img').forEach(m=>{if(!m.naturalWidth)out.push('ảnh hỏng '+m.src)});
  document.title='CHECK';document.body.innerHTML='<pre id="check">'+out.join('\n')+'</pre>'});
