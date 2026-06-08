(function () {
  var KEY = 'yh-lang';
  var body = document.body;
  var html = document.documentElement;

  function setLang(lang) {
    if (lang === 'en') {
      body.classList.add('lang-en');
      html.setAttribute('lang', 'en');
      html.setAttribute('dir', 'ltr');
    } else {
      body.classList.remove('lang-en');
      html.setAttribute('lang', 'he');
      html.setAttribute('dir', 'rtl');
    }
    localStorage.setItem(KEY, lang);
  }

  var saved = localStorage.getItem(KEY);
  if (saved === 'en') setLang('en');

  // Handle both nav patterns: .lang-pill (new) and .lp (old)
  var btn = document.querySelector('.lang-pill, .lp');
  if (btn) {
    btn.addEventListener('click', function () {
      setLang(body.classList.contains('lang-en') ? 'he' : 'en');
    });
  }
})();
