/* ============================================================
   ExamPrep — логика тренажёра карточек (общая для всех предметов)
   Ожидает глобальный объект window.EXAM_DATA = {
     theory:     [{id,q,a,cat}],
     practical:  [{id,q,a,cat}],   // может быть пустым
     categories: [{id,label}]      // до 8 тем (цвета назначаются автоматически)
   }
   ============================================================ */
(function(){
  var EXAM=window.EXAM_DATA||{};
  var THEORY=EXAM.theory||[], PRACTICAL=EXAM.practical||[], CATS=EXAM.categories||[];
  var hasPractical=PRACTICAL.length>0;

  var catLabel={}, catClass={};
  CATS.forEach(function(c,i){catLabel[c.id]=c.label; catClass[c.id]='tag-c'+((i%8)+1);});

  var $=function(id){return document.getElementById(id);};

  /* ---------- Заполняем фильтр тем ---------- */
  var filterSel=$('category-filter');
  if(filterSel){
    CATS.forEach(function(c){
      var o=document.createElement('option');o.value=c.id;o.textContent=c.label;filterSel.appendChild(o);
    });
  }

  /* ---------- Рендер карточек ---------- */
  function makeCard(item,isPractical){
    var cls=catClass[item.cat]||'tag-c1', label=catLabel[item.cat]||item.cat;
    var typeLabel=isPractical?'Задание':'Вопрос';
    var c=document.createElement('div');
    c.className='card'+(isPractical?' practical':'');
    c.tabIndex=0;c.setAttribute('role','button');
    c.innerHTML='<div class="card-inner"><div class="card-flipper">'
      +'<div class="card-face front"><div class="card-meta"><span class="card-num">'+typeLabel+' '+item.id+'</span><span class="card-tag '+cls+'">'+label+'</span></div>'
      +'<div class="card-question"></div>'
      +'<div class="card-hint">💡 Нажмите для ответа</div></div>'
      +'<div class="card-face card-back"><div class="card-answer-label">Ответ</div><div class="card-answer">'+item.a+'</div></div>'
      +'</div></div>';
    c.querySelector('.card-question').textContent=item.q;
    var flip=function(){c.classList.toggle('flipped');};
    c.addEventListener('click',flip);
    c.addEventListener('keydown',function(e){if(e.key==='Enter'||e.key===' '){e.preventDefault();flip();}});
    return c;
  }
  function renderGrid(data,gridId,isPractical){
    var grid=$(gridId);if(!grid)return;
    grid.innerHTML='';
    data.forEach(function(item){grid.appendChild(makeCard(item,isPractical));});
  }

  /* ---------- Фильтрация / поиск ---------- */
  function filterCards(){
    var q=($('search-input')&&$('search-input').value||'').toLowerCase();
    var cat=filterSel?filterSel.value:'';
    var match=function(c){return(!q||c.q.toLowerCase().indexOf(q)>-1||c.a.toLowerCase().indexOf(q)>-1)&&(!cat||c.cat===cat);};
    var tF=THEORY.filter(match), pF=PRACTICAL.filter(match);
    renderGrid(tF,'theory-grid',false);
    if(hasPractical)renderGrid(pF,'practical-grid',true);
    if($('theory-count-badge'))$('theory-count-badge').textContent=tF.length+' вопр.';
    if($('practical-count-badge'))$('practical-count-badge').textContent=pF.length+' заданий';
    if($('count-badge'))$('count-badge').textContent=(tF.length+pF.length)+' карточек';
    if($('theory-header'))$('theory-header').style.display=tF.length?'flex':'none';
    if($('practical-header'))$('practical-header').style.display=(hasPractical&&pF.length)?'flex':'none';
    if($('empty-state'))$('empty-state').style.display=(!tF.length&&!pF.length)?'flex':'none';
  }

  /* ---------- Режимы (вкладки) ---------- */
  var currentMode='browse';
  function setMode(m){
    currentMode=m;
    if($('browse-section'))$('browse-section').style.display=m==='browse'?'block':'none';
    if($('quiz-section'))$('quiz-section').style.display=m==='quiz'?'block':'none';
    if($('practical-section'))$('practical-section').style.display=m==='practical'?'block':'none';
    ['browse','quiz','practical'].forEach(function(x){var t=$('tab-'+x);if(t)t.classList.toggle('active',x===m);});
    if(m==='quiz')initQuiz();
    if(m==='practical')renderGrid(PRACTICAL,'practical-grid-2',true);
  }

  /* ---------- Тест ---------- */
  var quizDeck=[],quizIndex=0,quizKnew=0,quizUnknown=0,quizFlipped=false,unknownCards=[];
  function initQuiz(deck){
    quizDeck=deck?deck.slice():[].concat(THEORY);
    quizIndex=0;quizKnew=0;quizUnknown=0;unknownCards=[];quizFlipped=false;
    if($('quiz-game'))$('quiz-game').style.display='flex';
    if($('quiz-score-section'))$('quiz-score-section').style.display='none';
    updateQuizCard();
  }
  function updateQuizCard(){
    if(quizIndex>=quizDeck.length){showScore();return;}
    var card=quizDeck[quizIndex];quizFlipped=false;
    $('quiz-question').textContent=card.q;
    $('quiz-answer').innerHTML=card.a;
    if($('quiz-type-label'))$('quiz-type-label').textContent=catLabel[card.cat]?('Тема: '+catLabel[card.cat]):'Вопрос';
    var pct=quizIndex/quizDeck.length*100;
    $('quiz-progress-bar').style.width=pct+'%';
    $('quiz-progress-label').textContent='Вопрос '+(quizIndex+1)+' из '+quizDeck.length;
    $('quiz-score-label').textContent='✓ '+quizKnew+' · ✗ '+quizUnknown;
    $('quiz-controls-before').style.display='flex';
    $('quiz-controls-after').style.display='none';
    $('quiz-card').classList.remove('flipped');
  }
  function flipQuizCard(){
    if(!quizFlipped){
      quizFlipped=true;
      $('quiz-card').classList.add('flipped');
      $('quiz-controls-before').style.display='none';
      $('quiz-controls-after').style.display='flex';
    }
  }
  function markCard(knew){
    if(knew){quizKnew++;}else{quizUnknown++;unknownCards.push(quizDeck[quizIndex]);}
    quizIndex++;updateQuizCard();
  }
  function nextCard(){if(quizIndex<quizDeck.length-1){quizIndex++;updateQuizCard();}}
  function prevCard(){if(quizIndex>0){quizIndex--;updateQuizCard();}}
  function shuffleQuiz(){
    quizDeck=[].concat(THEORY).sort(function(){return Math.random()-0.5;});
    quizIndex=0;quizKnew=0;quizUnknown=0;updateQuizCard();showToast('🔀 Карточки перемешаны');
  }
  function showScore(){
    $('quiz-game').style.display='none';
    $('quiz-score-section').style.display='flex';
    var pct=quizDeck.length?Math.round(quizKnew/quizDeck.length*100):0;
    $('score-knew').textContent=quizKnew;
    $('score-unknown').textContent=quizUnknown;
    $('score-pct').textContent=pct+'%';
    var emoji,title,sub;
    if(pct>=90){emoji='🏆';title='Отлично!';sub='Вы готовы к экзамену!';}
    else if(pct>=70){emoji='🎯';title='Хорошо!';sub='Ещё немного — и будет отлично.';}
    else if(pct>=50){emoji='📚';title='Неплохо!';sub='Повторите незнакомые вопросы.';}
    else{emoji='💪';title='Продолжайте!';sub='Повторите материал и попробуйте снова.';}
    $('score-emoji').textContent=emoji;$('score-title').textContent=title;$('score-sub').textContent=sub;
  }
  function restartQuiz(){initQuiz();}
  function quizOnlyUnknown(){
    if(!unknownCards.length){showToast('🎉 Нет незнакомых карточек');restartQuiz();return;}
    initQuiz(unknownCards);showToast('🎯 '+unknownCards.length+' незнакомых карточек');
  }

  var toastTimer;
  function showToast(msg){
    var t=$('toast');if(!t)return;
    t.textContent=msg;t.classList.add('show');
    clearTimeout(toastTimer);toastTimer=setTimeout(function(){t.classList.remove('show');},2000);
  }

  /* ---------- Привязка событий ---------- */
  function wire(){
    var actions={
      'mode-browse':function(){setMode('browse');},
      'mode-quiz':function(){setMode('quiz');},
      'mode-practical':function(){setMode('practical');},
      'flip':flipQuizCard,
      'know':function(){markCard(true);},
      'dont-know':function(){markCard(false);},
      'next':nextCard,'prev':prevCard,'shuffle':shuffleQuiz,
      'restart':restartQuiz,'only-unknown':quizOnlyUnknown
    };
    document.querySelectorAll('[data-action]').forEach(function(el){
      var fn=actions[el.getAttribute('data-action')];
      if(fn)el.addEventListener('click',fn);
    });
    var qc=$('quiz-card');if(qc)qc.addEventListener('click',flipQuizCard);
    if($('search-input'))$('search-input').addEventListener('input',filterCards);
    if(filterSel)filterSel.addEventListener('change',filterCards);
    filterCards();
  }
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',wire);
  else wire();
})();
