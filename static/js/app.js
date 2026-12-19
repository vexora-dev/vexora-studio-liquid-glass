document.addEventListener('DOMContentLoaded',()=>{
  const toggle=document.querySelector('.menu-toggle');
  const nav=document.querySelector('.site-header nav');
  if(toggle&&nav){toggle.addEventListener('click',()=>{nav.classList.toggle('open');toggle.setAttribute('aria-expanded',nav.classList.contains('open')?'true':'false')});nav.querySelectorAll('a').forEach(a=>a.addEventListener('click',()=>nav.classList.remove('open')))}
  document.querySelectorAll('form').forEach(form=>form.addEventListener('submit',()=>{const btn=form.querySelector('button[type=submit],button:not([type])');if(btn&&form.checkValidity()){btn.dataset.old=btn.innerHTML;btn.innerHTML='Envoi…'}}));
  // Smooth anchor navigation with a small offset for the floating glass header.
  document.querySelectorAll('a[href^="#"]').forEach(link=>link.addEventListener('click',event=>{const target=document.querySelector(link.getAttribute('href'));if(target){event.preventDefault();target.scrollIntoView({behavior:window.matchMedia('(prefers-reduced-motion: reduce)').matches?'auto':'smooth',block:'start'})}}));
  // Progressive reveal: content remains visible when IntersectionObserver is unavailable.
  const reveal=document.querySelectorAll('.reveal-on-scroll,.metric-card,.panel,.service-card,.work-card,.catalog-card,.product-card');
  if('IntersectionObserver' in window){const observer=new IntersectionObserver(entries=>entries.forEach(entry=>{if(entry.isIntersecting){entry.target.classList.add('is-visible');observer.unobserve(entry.target)}}),{threshold:.09,rootMargin:'0px 0px -35px 0px'});reveal.forEach(el=>{el.classList.add('reveal');observer.observe(el)})}else{reveal.forEach(el=>el.classList.add('is-visible'))}
  // Restrained pointer parallax on the hero artwork (desktop only).
  const hero=document.querySelector('.hero-art');const art=hero&&hero.querySelector('.art-card');
  if(hero&&art&&window.matchMedia('(pointer:fine)').matches&&!window.matchMedia('(prefers-reduced-motion: reduce)').matches){hero.addEventListener('pointermove',e=>{const r=hero.getBoundingClientRect();const x=(e.clientX-r.left)/r.width-.5;const y=(e.clientY-r.top)/r.height-.5;art.style.transform=`rotateY(${-9+x*10}deg) rotateX(${4-y*8}deg) rotate(1deg)`});hero.addEventListener('pointerleave',()=>art.style.transform='rotateY(-9deg) rotateX(4deg) rotate(2deg)')}
  // Live line subtotals on quote and invoice detail screens.
  document.querySelectorAll('.invoice-detail-card form, .form-card form').forEach(form=>{const update=()=>{form.querySelectorAll('tbody tr').forEach(row=>{const qty=row.querySelector('input[name$="-quantity"]');const price=row.querySelector('input[name$="-unit_price"]');const output=row.querySelector('.line-total');if(!qty||!price||!output)return;const q=parseFloat(qty.value)||0;const p=parseFloat(price.value)||0;output.textContent=(q*p).toLocaleString('fr-FR',{minimumFractionDigits:2,maximumFractionDigits:2})+' DZD'})};form.addEventListener('input',update);update()});
});
