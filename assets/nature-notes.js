/* Orbit · 自然地理手写稿文字版：目录与阅读辅助 */
(function () {
  'use strict';
  var doc = document.querySelector('.nn-doc');
  var toc = document.getElementById('nnToc');
  if (!doc || !toc) return;

  var parts = [].slice.call(doc.querySelectorAll('h1'));
  toc.textContent = '';
  parts.forEach(function (h, i) {
    if (!h.id) h.id = 'nn-part-' + i;
    var a = document.createElement('a');
    a.setAttribute('href', '#' + h.id);
    a.textContent = h.textContent.trim();
    toc.appendChild(a);
  });

  // 让打印时不留下目录空块
  if (!parts.length) {
    var wrap = toc.closest('.nn-toc');
    if (wrap) wrap.hidden = true;
  }

  // 渲染正文中的 $...$ 数学公式
  var fmtFn = window.OrbitMath && (window.OrbitMath.formatMathOnly || window.OrbitMath.format);
  if (typeof fmtFn === 'function') {
    var walker = document.createTreeWalker(doc, NodeFilter.SHOW_TEXT, null);
    var targets = [];
    var node;
    while ((node = walker.nextNode())) {
      if (node.nodeValue && node.nodeValue.indexOf('$') >= 0) {
        var par = node.parentElement || node.parentNode;
        if (par && !(par.closest && par.closest('code,pre,script,style'))) targets.push(node);
      }
    }
    targets.forEach(function (tn) {
      var html = fmtFn(tn.nodeValue);
      if (html.indexOf('m-eq') >= 0) {
        var span = document.createElement('span');
        span.innerHTML = html;
        var frag = document.createDocumentFragment();
        while (span.firstChild) frag.appendChild(span.firstChild);
        if (tn.parentNode) tn.parentNode.replaceChild(frag, tn);
      }
    });
  }
})();
