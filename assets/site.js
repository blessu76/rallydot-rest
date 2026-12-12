(function(){
  document.addEventListener('change',function(e){
    var s=e.target.closest&&e.target.closest('.ipe-lang select');
    if(!s||!s.value)return;
    var o=s.options[s.selectedIndex],i=s.value.indexOf('#'),tail=i<0?'':s.value.slice(i),base=i<0?s.value:s.value.slice(0,i),query=location.search.slice(1);
    try{localStorage.setItem('ipe_lang',o.lang)}catch(x){}
    if(query)base+=(base.indexOf('?')<0?'?':'&')+query;
    location.href=base+(location.hash||tail);
  });
  var b=document.querySelector('.theme');if(!b)return;
  var root=document.documentElement;
  function dark(){return root.getAttribute('data-theme')!=='light'}
  function label(){b.setAttribute('aria-label',dark()?b.dataset.light:b.dataset.dark)}
  b.addEventListener('click',function(){var n=dark()?'light':'dark';root.setAttribute('data-theme',n);try{localStorage.setItem('site-theme',n)}catch(e){}label()});
  label();
})();
