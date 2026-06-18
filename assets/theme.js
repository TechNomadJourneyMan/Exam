/* Общая логика: переключение темы + запоминание выбора */
(function(){
  var root=document.documentElement;
  var KEY='examprep-theme';
  var saved=null;
  try{saved=localStorage.getItem(KEY);}catch(e){}
  var initial=saved||(matchMedia('(prefers-color-scheme:dark)').matches?'dark':'light');
  root.setAttribute('data-theme',initial);

  var sun='<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="5"/><path d="M12 1v2M12 21v2M4.22 4.22l1.42 1.42M18.36 18.36l1.42 1.42M1 12h2M21 12h2M4.22 19.78l1.42-1.42M18.36 5.64l1.42-1.42"/></svg>';
  var moon='<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/></svg>';

  function paint(btn,mode){btn.innerHTML=mode==='dark'?sun:moon;}

  document.addEventListener('DOMContentLoaded',function(){
    var btn=document.querySelector('[data-theme-toggle]');
    if(!btn)return;
    paint(btn,root.getAttribute('data-theme'));
    btn.addEventListener('click',function(){
      var next=root.getAttribute('data-theme')==='dark'?'light':'dark';
      root.setAttribute('data-theme',next);
      try{localStorage.setItem(KEY,next);}catch(e){}
      paint(btn,next);
    });
  });
})();
