/* I'ECO site runtime: renders a page template with state and re-renders on setState.
   Template syntax: {{ path }} holes, <sc-for list as>, <sc-if value>, onclick/onchange="{{ handler }}". */
(function () {
  'use strict';
  var HOLE = /\{\{\s*([^}]+?)\s*\}\}/g;
  var WHOLE = /^\s*\{\{\s*([^}]+?)\s*\}\}\s*$/;
  var EVENTS = { onclick: 'click', onchange: 'input', oninput: 'input', onsubmit: 'submit', onkeydown: 'keydown' };
  var RENAME = { classname: 'class', htmlfor: 'for', defaultvalue: 'value', defaultchecked: 'checked' };

  function lookup(path, scopes) {
    if (path === 'true') return true;
    if (path === 'false') return false;
    if (path === 'null') return null;
    if (/^-?\d+(\.\d+)?$/.test(path)) return Number(path);
    var parts = path.split('.'), value;
    for (var i = scopes.length - 1; i >= 0; i--) {
      if (scopes[i] != null && parts[0] in scopes[i]) { value = scopes[i][parts[0]]; break; }
    }
    for (var j = 1; j < parts.length && value != null; j++) value = value[parts[j]];
    return value;
  }
  function fill(text, scopes) {
    return text.replace(HOLE, function (_, p) { var v = lookup(p, scopes); return v == null ? '' : String(v); });
  }
  function listen(el, type) {
    el._on = el._on || {};
    if (el._on[type]) return;
    el._on[type] = true;
    el.addEventListener(type, function (e) { var h = el._dc && el._dc[type]; if (h) h(e); });
  }
  function build(node, scopes, out) {
    if (node.nodeType === 3) { out.appendChild(document.createTextNode(fill(node.data, scopes))); return; }
    if (node.nodeType !== 1) return;
    var tag = node.nodeName.toLowerCase(), i, kids = node.childNodes;
    if (tag === 'sc-for') {
      var m = WHOLE.exec(node.getAttribute('list') || ''), list = m ? lookup(m[1], scopes) : [];
      var name = node.getAttribute('as') || 'item';
      (list || []).forEach(function (item, index) {
        var scope = { $index: index }; scope[name] = item;
        for (var k = 0; k < kids.length; k++) build(kids[k], scopes.concat(scope), out);
      });
      return;
    }
    if (tag === 'sc-if') {
      var c = WHOLE.exec(node.getAttribute('value') || '');
      if (c && lookup(c[1], scopes)) for (i = 0; i < kids.length; i++) build(kids[i], scopes, out);
      return;
    }
    var el = document.createElementNS(node.namespaceURI, node.nodeName.toLowerCase() === node.localName ? node.localName : node.nodeName);
    for (i = 0; i < node.attributes.length; i++) {
      var a = node.attributes[i], n = a.name.toLowerCase(), whole = WHOLE.exec(a.value);
      if (n.indexOf('hint-') === 0) continue;
      if (EVENTS[n]) {
        var fn = whole ? lookup(whole[1], scopes) : null;
        if (typeof fn === 'function') { el._dc = el._dc || {}; el._dc[EVENTS[n]] = fn; listen(el, EVENTS[n]); }
        continue;
      }
      var target = RENAME[n] || a.name;
      if (whole) {
        var v = lookup(whole[1], scopes);
        if (v === false || v == null) continue;
        el.setAttribute(target, v === true ? '' : String(v));
        if (n === 'value') el._val = String(v);
      } else el.setAttribute(target, fill(a.value, scopes));
    }
    for (i = 0; i < kids.length; i++) build(kids[i], scopes, el);
    out.appendChild(el);
  }
  function morph(a, b) {
    if (a.nodeType !== b.nodeType || a.nodeName !== b.nodeName) { a.parentNode.replaceChild(b, a); return; }
    if (a.nodeType === 3) { if (a.data !== b.data) a.data = b.data; return; }
    var i, at;
    for (i = a.attributes.length - 1; i >= 0; i--) { at = a.attributes[i]; if (!b.hasAttribute(at.name)) a.removeAttribute(at.name); }
    for (i = 0; i < b.attributes.length; i++) { at = b.attributes[i]; if (a.getAttribute(at.name) !== at.value) a.setAttribute(at.name, at.value); }
    a._dc = b._dc;
    if (b._dc) for (var t in b._dc) listen(a, t);
    if (b._val !== undefined && a.value !== b._val) a.value = b._val;
    morphChildren(a, b);
  }
  function morphChildren(a, b) {
    var ac = Array.prototype.slice.call(a.childNodes), bc = Array.prototype.slice.call(b.childNodes), i;
    for (i = 0; i < bc.length; i++) { if (i < ac.length) morph(ac[i], bc[i]); else a.appendChild(bc[i]); }
    for (i = bc.length; i < ac.length; i++) a.removeChild(ac[i]);
  }

  var instance = null, root = null, tpl = null, mounted = false;
  function render() {
    var frag = document.createElement('div'), vals = instance.renderVals(), kids = tpl.content.childNodes;
    for (var i = 0; i < kids.length; i++) build(kids[i], [vals], frag);
    if (!mounted) { root.innerHTML = ''; while (frag.firstChild) root.appendChild(frag.firstChild); mounted = true; }
    else morphChildren(root, frag);
  }
  function DCLogic(props) { this.props = props || {}; this.state = {}; }
  DCLogic.prototype.setState = function (update) {
    var next = typeof update === 'function' ? update(this.state) : update;
    this.state = Object.assign({}, this.state, next);
    render();
  };
  DCLogic.prototype.forceUpdate = function () { render(); };
  window.DCLogic = DCLogic;
  window.DC = {
    mount: function (Component) {
      root = document.getElementById('app'); tpl = document.getElementById('page-template');
      instance = new Component({});
      render();
      if (instance.componentDidMount) instance.componentDidMount();
      document.documentElement.setAttribute('data-ready', '1');
    }
  };
})();
