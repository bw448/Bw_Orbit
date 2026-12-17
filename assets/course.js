/* Orbit course module renderer — data from window.COURSE */
(function () {
  'use strict';
  var C = window.COURSE;
  if (!C) return;
  function esc(s) {
    return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }
  function fmt(s) {
    var str = String(s == null ? '' : s);
    if (!window.OrbitMath || str.indexOf('$') < 0) return esc(str);
    return (window.OrbitMath.formatMathOnly || window.OrbitMath.format)(str);
  }
  var exam = document.getElementById('examGrid');
  if (exam) {
    exam.innerHTML = (C.exam || []).map(function (x) {
      return '<div class="exam-item"><div class="k">' + esc(x[0]) + '</div><div class="v">' + fmt(x[1]) + '</div></div>';
    }).join('');
  }
  var sections = document.getElementById('courseSections');
  if (sections) {
    sections.innerHTML = (C.sections || []).map(function (s, i) {
      return '<details class="course-note"' + (i === 0 ? ' open' : '') + '>' +
        '<summary><span class="n">' + String(i + 1).padStart(2, '0') + '</span>' +
        '<span class="t">' + esc(s.title) + '<span class="e">' + esc(s.en || '') + '</span></span>' +
        (s.marked ? '<span class="badge">勾画</span>' : '<span class="badge" style="opacity:.45">章节</span>') +
        '</summary><div class="course-note-body">' +
        (s.points || []).map(function (p) { return '<p>' + fmt(p) + '</p>'; }).join('') + '</div></details>';
    }).join('');
  }
  var plan = document.getElementById('coursePlan');
  if (plan) {
    plan.innerHTML = (C.plan || []).map(function (p) {
      return '<div class="plan-step"><b>' + esc(p[0]) + '</b><h3>' + esc(p[1]) + '</h3><p>' + fmt(p[2]) + '</p></div>';
    }).join('');
  }
  var res = document.getElementById('courseResources');
  if (res) {
    res.innerHTML = (C.resources || []).map(function (r) {
      var isPdf = /\.pdf$/i.test(r[2] || '');
      return '<a class="resource-card" href="' + esc(r[2]) + '" target="_blank" rel="noopener"' + (isPdf ? ' download' : '') + '>' +
        '<span class="tag">' + esc(r[3]) + '</span><b>' + esc(r[0]) + '</b><small>' + esc(r[1]) + '</small>' +
        '<span class="go">' + (isPdf ? '打开 / 下载' : '打开资料') + ' <span>↗</span></span></a>';
    }).join('');
  }
  var links = document.getElementById('courseLinks');
  if (links) {
    links.innerHTML = (C.links || []).map(function (l) {
      return '<a href="' + esc(l[1]) + '">' + esc(l[0]) + ' ↗</a>';
    }).join('');
  }

  var bank = window.COURSE_BANK;
  var quizMount = document.getElementById('courseQuiz');
  if (quizMount && bank && bank.items && window.OrbitQuiz) {
    var total = document.getElementById('courseBankTotal');
    if (total) total.textContent = bank.items.length;
    var courseQuizMounted = false;
    function mountCourseQuiz() {
      if (courseQuizMounted) return;
      var sec = document.getElementById('practice');
      if (sec && sec.hidden) return;
      courseQuizMounted = true;
      window.OrbitQuiz.mount(quizMount, {
        id: 'course-' + (C._slug || 'bank'),
        items: bank.items,
        perPage: 8
      });
    }
    window.addEventListener('orbit:tabchange', mountCourseQuiz);
    setTimeout(mountCourseQuiz, 0);
  }
})();


/* course subnav: close "more" after choosing a link / clicking outside */
(function () {
  var more = document.querySelectorAll('.course-subnav .submore');
  more.forEach(function (d) {
    d.addEventListener('click', function (e) {
      if (e.target.closest('a')) d.removeAttribute('open');
    });
  });
  document.addEventListener('click', function (e) {
    if (e.target.closest('.submore')) return;
    more.forEach(function (d) { d.removeAttribute('open'); });
  });
})();
