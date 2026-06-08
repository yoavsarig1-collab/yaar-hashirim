// Persistent audio bar — "בוא שיר עברי" (מילים ולחן: קובי לוריא)
// To swap to a local mp3: replace YT_ID with '' and set MP3 to the file path.
// Hidden on desktop (≥769px) — play button in story section handles web.
(function () {
  if (window.innerWidth >= 769) return;
  var YT_ID = 'K85WNrgqWPQ';
  var MP3   = 'media/boh-shir-ivri.mp3';

  var BAR_HTML = [
    '<div id="ab-bar" dir="rtl" style="',
      'position:fixed;bottom:0;left:0;right:0;z-index:999;',
      'background:#1e4d2b;color:#fff;',
      'display:flex;align-items:center;gap:14px;',
      'padding:0 24px;height:52px;',
      'font-family:Heebo,sans-serif;font-size:.82rem;',
      'box-shadow:0 -2px 16px rgba(0,0,0,.22);',
    '">',
      '<button id="ab-btn" aria-label="נגן / עצור" style="',
        'background:none;border:none;cursor:pointer;padding:0;',
        'width:36px;height:36px;flex-shrink:0;',
        'display:flex;align-items:center;justify-content:center;',
      '">',
        '<svg id="ab-icon-play" width="28" height="28" viewBox="0 0 28 28" fill="none">',
          '<circle cx="14" cy="14" r="13" stroke="rgba(255,255,255,.35)" stroke-width="1.5"/>',
          '<path d="M11 9.5l9 4.5-9 4.5V9.5z" fill="#a0d3a6"/>',
        '</svg>',
        '<svg id="ab-icon-pause" width="28" height="28" viewBox="0 0 28 28" fill="none" style="display:none">',
          '<circle cx="14" cy="14" r="13" stroke="rgba(255,255,255,.35)" stroke-width="1.5"/>',
          '<rect x="9" y="9" width="3.5" height="10" rx="1" fill="#a0d3a6"/>',
          '<rect x="15.5" y="9" width="3.5" height="10" rx="1" fill="#a0d3a6"/>',
        '</svg>',
      '</button>',
      '<div style="flex:1;overflow:hidden;">',
        '<div style="font-weight:700;color:#a0d3a6;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">',
          'בוא שיר עברי',
        '</div>',
        '<div style="color:rgba(255,255,255,.5);font-size:.72rem;">מילים ולחן: קובי לוריא</div>',
      '</div>',
      '<a href="https://www.youtube.com/watch?v=' + YT_ID + '" target="_blank" rel="noopener" ',
        'style="color:rgba(255,255,255,.4);font-size:.72rem;flex-shrink:0;text-decoration:none;" ',
        'title="פתח ביוטיוב">',
        '<svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">',
          '<path d="M22.5 7a2.7 2.7 0 0 0-1.9-1.9C18.9 4.6 12 4.6 12 4.6s-6.9 0-8.6.5A2.7 2.7 0 0 0 1.5 7 28 28 0 0 0 1 12a28 28 0 0 0 .5 5 2.7 2.7 0 0 0 1.9 1.9c1.7.5 8.6.5 8.6.5s6.9 0 8.6-.5A2.7 2.7 0 0 0 22.5 17 28 28 0 0 0 23 12a28 28 0 0 0-.5-5z"/>',
          '<path d="M9.75 15.5l5.75-3.5-5.75-3.5z" fill="currentColor"/>',
        '</svg>',
      '</a>',
      '<button id="ab-close" aria-label="סגור נגן" style="',
        'background:none;border:none;cursor:pointer;color:rgba(255,255,255,.35);',
        'font-size:1.1rem;padding:4px 6px;line-height:1;flex-shrink:0;',
      '">✕</button>',
      // hidden audio/iframe elements
      MP3
        ? '<audio id="ab-audio" src="' + MP3 + '" preload="none" style="display:none"></audio>'
        : '<iframe id="ab-yt" width="0" height="0" style="display:none" frameborder="0" allow="autoplay" '
          + 'src="https://www.youtube.com/embed/' + YT_ID + '?enablejsapi=1&autoplay=0"></iframe>',
    '</div>',
  ].join('');

  // Inject bar + padding on body
  document.body.insertAdjacentHTML('beforeend', BAR_HTML);
  document.body.style.paddingBottom = '52px';

  var bar    = document.getElementById('ab-bar');
  var btn    = document.getElementById('ab-btn');
  var iconPl = document.getElementById('ab-icon-play');
  var iconPa = document.getElementById('ab-icon-pause');
  var close  = document.getElementById('ab-close');
  var playing = false;

  // Prefer native <audio> if mp3 is available
  if (MP3) {
    var aud = document.getElementById('ab-audio');
    btn.addEventListener('click', function () {
      if (playing) { aud.pause(); } else { aud.play(); }
    });
    aud.addEventListener('play',  function () { setPlaying(true); });
    aud.addEventListener('pause', function () { setPlaying(false); });
    aud.addEventListener('ended', function () { setPlaying(false); });
  } else {
    // YouTube iframe fallback — toggle autoplay param
    var yt = document.getElementById('ab-yt');
    btn.addEventListener('click', function () {
      if (playing) {
        yt.src = 'https://www.youtube.com/embed/' + YT_ID + '?enablejsapi=1&autoplay=0';
        setPlaying(false);
      } else {
        yt.src = 'https://www.youtube.com/embed/' + YT_ID + '?enablejsapi=1&autoplay=1';
        setPlaying(true);
      }
    });
  }

  function setPlaying(v) {
    playing = v;
    iconPl.style.display = v ? 'none' : '';
    iconPa.style.display = v ? ''     : 'none';
  }

  close.addEventListener('click', function () {
    if (MP3) { document.getElementById('ab-audio').pause(); }
    else {
      var yt2 = document.getElementById('ab-yt');
      yt2.src = '';
    }
    bar.style.display = 'none';
    document.body.style.paddingBottom = '';
  });
})();
