(function(){
  /* remember an explicit language pick from the switcher (kit ipe-lang uses localStorage ipe_lang) */
  document.addEventListener('change',function(e){
    var s=e.target.closest&&e.target.closest('.ipe-lang select');
    if(s&&s.value){try{localStorage.setItem('ipe_lang',s.value)}catch(x){}}
  });
  var b=document.querySelector('.theme');if(!b)return;
  var root=document.documentElement;
  function dark(){var t=root.getAttribute('data-theme');return t?t==='dark':window.matchMedia&&matchMedia('(prefers-color-scheme: dark)').matches}
  function label(){b.setAttribute('aria-label',dark()?b.dataset.light:b.dataset.dark)}
  b.addEventListener('click',function(){var n=dark()?'light':'dark';root.setAttribute('data-theme',n);try{localStorage.setItem('site-theme',n)}catch(e){}label()});
  label();
})();
