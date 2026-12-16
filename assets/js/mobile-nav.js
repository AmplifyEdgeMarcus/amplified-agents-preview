/* Compact mobile menu: accordion groups (one open at a time) + Call / Book a demo row */
(function(){
 var n=document.getElementById('nav');if(!n)return;
 var m=n.querySelector('ul.menu'),btn=n.querySelector('.menu-btn');if(!m||!btn)return;
 var hdr=n.closest('header'),mq=window.matchMedia('(max-width:900px)');
 function dds(){return m.querySelectorAll(':scope > li.dd')}
 function collapse(except){dds().forEach(function(d){if(d!==except){d.classList.remove('open');var b=d.querySelector(':scope > .dd-btn');if(b)b.setAttribute('aria-expanded','false')}})}
 function closeMenu(){n.classList.remove('open');btn.setAttribute('aria-expanded','false');collapse();if(hdr)hdr.classList.remove('mnav-open')}
 /* Contact moves into the Call / Book row on phones */
 m.querySelectorAll(':scope > li:not(.dd)').forEach(function(li){var a=li.querySelector(':scope > a');if(a&&/#contact$/.test(a.getAttribute('href')||''))li.classList.add('mnav-hide')});
 /* Client Login link joins the mobile menu */
 var lg=n.querySelector('.hdr-login');
 if(lg){var lli=document.createElement('li');lli.className='mnav-login';var la=lg.cloneNode(true);la.className='';lli.appendChild(la);m.appendChild(lli)}
 var ph=n.querySelector('.hdr-phone'),bk=n.querySelector('.hdr-cta');
 if(ph||bk){var li=document.createElement('li');li.className='mnav-cta';
  if(ph){var c=document.createElement('a');c.className='mnav-call';c.href=ph.getAttribute('href');var num=ph.textContent.trim();if(num)c.setAttribute('aria-label','Call '+num);var ic=ph.querySelector('svg');if(ic)c.appendChild(ic.cloneNode(true));c.appendChild(document.createTextNode('Call'));li.appendChild(c)}
  if(bk){var k=bk.cloneNode(true);k.className='mnav-book';li.appendChild(k)}
  li.querySelectorAll('a').forEach(function(a){a.addEventListener('click',closeMenu)});
  m.appendChild(li)}
 /* menu always opens with every group closed */
 btn.addEventListener('click',function(){collapse();if(hdr)hdr.classList.toggle('mnav-open',n.classList.contains('open'))});
 m.querySelectorAll('a').forEach(function(a){a.addEventListener('click',function(){if(hdr)hdr.classList.remove('mnav-open')})});
 /* only one group open at a time (runs before each group's own toggle) */
 m.addEventListener('click',function(e){if(!mq.matches)return;var b=e.target.closest('.dd-btn');if(!b||!m.contains(b))return;collapse(b.closest('li.dd'))},true);
 /* keep a tap from moving focus, so the open group's focusout can't shift the layout mid-tap */
 m.addEventListener('mousedown',function(e){if(mq.matches&&e.target.closest('.dd-btn'))e.preventDefault()});
 /* on phones, groups close only by tapping (desktop keeps close-on-blur) */
 m.addEventListener('focusout',function(e){if(mq.matches&&n.classList.contains('open'))e.stopPropagation()},true);
 document.addEventListener('keydown',function(e){if(e.key==='Escape'&&mq.matches&&n.classList.contains('open')){closeMenu();btn.focus()}});
 mq.addEventListener&&mq.addEventListener('change',function(e){if(!e.matches){collapse();if(hdr)hdr.classList.remove('mnav-open')}});
})();
