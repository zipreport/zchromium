// Takes the place of paged.js in a template that prints with zchromium.
// Chromium makes the pages, so this only keeps the script API: Paged.registerHandlers, Paged.Handler, Paged.Previewer
// and window.PagedConfig, with the hooks that run before and after the pages. See FEATURES.md.
// Under the name paged.js it does not start by itself, like the file of that name.
(() => {
  'use strict';

  const warned = new Set();
  const warn = text => {
    if (!warned.has(text)) {
      warned.add(text);
      console.warn('paged.js stand-in: ' + text);
    }
  };

  // Resolves when all that was started is done.
  let ready;
  const wait = promise => {
    ready = Promise.all([ready, promise]);
    return promise;
  };

  const emitter = {
    on(name, listener) {
      ((this.listeners ??= {})[name] ??= []).push(listener);
      return this;
    },
    off(name, listener) {
      const list = this.listeners?.[name];
      if (list?.includes(listener)) list.splice(list.indexOf(listener), 1);
      return this;
    },
    once(name, listener) {
      const first = (...args) => {
        this.off(name, first);
        listener.apply(this, args);
      };
      return this.on(name, first);
    },
    emit(name, ...args) {
      for (const listener of [...(this.listeners?.[name] ?? [])]) listener.apply(this, args);
    },
  };

  class Hook {
    constructor(context, unused) {
      this.context = context;
      this.unused = unused;
      this.hooks = [];
    }
    register(...tasks) {
      if (this.unused) warn(`the hook ${this.unused} is never called: Chromium makes the pages`);
      this.hooks.push(...tasks.flat());
    }
    trigger(...args) {
      return Promise.all(this.hooks.map(task => task.apply(this.context, args)));
    }
    triggerSync(...args) {
      return this.hooks.map(task => task.apply(this.context, args));
    }
    list() {
      return this.hooks;
    }
    clear() {
      this.hooks = [];
    }
  }

  const makeHooks = (context, used, unused) => Object.fromEntries([
    ...used.map(name => [name, new Hook(context)]),
    ...unused.map(name => [name, new Hook(context, name)]),
  ]);

  // The pages exist only while the browser prints.
  const noPages = () => new Proxy([], {
    get(target, name, receiver) {
      if (name === 'length') warn('the number of pages is not known before printing. Use counter(pages) or the event pagelayout');
      return Reflect.get(target, name, receiver);
    },
  });

  // What paged.js sets for each document. In a layer, so that every rule of the document wins.
  // With `overflow-x: clip`, something too wide does not make the text of all pages smaller.
  const defaults = `@layer pagedjs-defaults {
  @page { size: letter; margin: 1in; }
  @media print {
    html { print-color-adjust: exact; overflow-x: clip; }
    body { margin: 0; padding: 0; width: auto !important; height: auto !important; }
  }
}`;

  // In paged.js the margin boxes are inside the body, and inherit from it. Its background covers the sheet.
  const inherited = ['color', 'font-family', 'font-size', 'font-style', 'font-weight', 'font-stretch', 'letter-spacing',
    'line-height', 'text-transform', 'word-spacing'];
  const inheritFromBody = style => {
    const body = getComputedStyle(document.body);
    const root = getComputedStyle(document.documentElement);
    let text = inherited.map(name => `${name}: ${body.getPropertyValue(name)};`).join(' ');
    if (root.backgroundImage === 'none' && root.backgroundColor === 'rgba(0, 0, 0, 0)') {
      text += ` background-color: ${body.backgroundColor};`;
    }
    style.textContent = `${defaults}\n@layer pagedjs-defaults { @page { ${text} } }`;
  };

  // Whether no @page rule for some of the pages changes their area.
  const pagesAreEqual = () => {
    const changes = rule => (rule instanceof CSSPageRule
      ? rule.selectorText && [...rule.style].some(name => /^(size|bleed|margin|padding|border.*width|width|height)/.test(name))
      : [...(rule.styleSheet?.cssRules ?? rule.cssRules ?? [])].some(changes));
    try {
      return ![...document.styleSheets].some(sheet => [...sheet.cssRules].some(changes));
    } catch {
      return false;  // The style sheet of another site cannot be read.
    }
  };

  // An absolute box without a positioned ancestor is placed in the area of its own page by paged.js, and in the area of
  // the first page by CSS. When the pages differ, `right: 0` is then at the wrong place. So such a box gets an ancestor
  // to be placed in. This leaves out boxes with a `top` or `bottom`, which would move.
  const NONE = 0, FLOWS = 1, PLACED = 2;
  const adaptBoxes = () => {
    const vertical = style => (style.top === 'auto' && style.bottom === 'auto' ? FLOWS : PLACED);
    const contains = style => style.position !== 'static' || ['transform', 'filter', 'perspective', 'translate', 'rotate',
      'scale'].some(name => style[name] !== 'none') || /paint|layout|strict|content/.test(style.contain);
    const anchors = [];
    // The boxes in the element that no ancestor up to it holds.
    const visit = (element, isBody) => {
      let found = NONE;
      for (const pseudo of ['::before', '::after']) {
        const style = getComputedStyle(element, pseudo);
        if (style.content !== 'none' && style.content !== 'normal' && style.position === 'absolute') {
          found = Math.max(found, vertical(style));
        }
      }
      const candidates = [];
      for (const child of element.children) {
        const style = getComputedStyle(child);
        const inside = visit(child, false);
        if (style.position === 'absolute') {
          found = Math.max(found, vertical(style));
        } else if (!contains(style)) {
          found = Math.max(found, inside);
          if (inside === FLOWS && !/^(inline|contents|none)$/.test(style.display)) candidates.push(child);
        }
      }
      if (isBody || found === PLACED) anchors.push(...candidates);
      return found;
    };
    const isAbsolute = (element, pseudo) => getComputedStyle(element, pseudo).position === 'absolute';
    if (!contains(getComputedStyle(document.body)) && [document.body, ...document.body.querySelectorAll('*')].some(
      element => isAbsolute(element) || isAbsolute(element, '::before') || isAbsolute(element, '::after'))) {
      // Without boxes, getComputedStyle gives `auto` and not the place on the screen.
      const {display} = document.body.style;
      const priority = document.body.style.getPropertyPriority('display');
      document.body.style.setProperty('display', 'none', 'important');
      visit(document.body, true);
      document.body.style.setProperty('display', display, priority);
      if (!document.body.getAttribute('style')) document.body.removeAttribute('style');
    }
    // The height of the page is what a percentage is of, for what is directly in the body. `vh` is of the first page.
    for (const element of pagesAreEqual() ? document.body.children : []) {
      const style = element.computedStyleMap();
      for (const name of ['height', 'min-height', 'max-height']) {
        const value = String(style.get(name));
        if (value.includes('%') && !/absolute|fixed/.test(style.get('position'))) {
          element.style.setProperty(name, value.replaceAll('%', 'vh'));
        }
      }
    }
    anchors.forEach(element => { element.style.position = 'relative'; });
  };

  const loaded = element => new Promise(resolve => {
    element.addEventListener('load', resolve, {once: true});
    element.addEventListener('error', resolve, {once: true});
  });

  class Polisher {
    constructor() {
      this.hooks = makeHooks(this, [], ['onUrl', 'onAtPage', 'onAtMedia', 'onRule', 'onDeclaration', 'onSelector',
        'onPseudoSelector', 'onContent', 'onImport', 'beforeTreeParse', 'beforeTreeWalk', 'afterTreeWalk']);
    }
    setup() {
      this.base = document.querySelector('style[data-pagedjs-inserted-styles]');
      if (this.base) return;
      const style = document.createElement('style');
      style.dataset.pagedjsInsertedStyles = 'true';
      style.textContent = defaults;
      document.head.prepend(style);
      this.base = style;
    }
    // Each is an address, or an object with the text of a style sheet for each address.
    async add(...sheets) {
      await Promise.all(sheets.map(sheet => {
        if (typeof sheet === 'object') {
          Object.values(sheet).forEach(text => this.insert(text));
          return;
        }
        const link = document.createElement('link');
        link.rel = 'stylesheet';
        link.href = sheet;
        const done = loaded(link);
        document.head.append(link);
        return done;
      }));
    }
    insert(text) {
      const style = document.createElement('style');
      style.textContent = text;
      document.head.append(style);
      return style;
    }
  }

  class Chunker {
    constructor(content, renderTo, settings) {
      this.settings = settings || {};
      this.hooks = makeHooks(this, ['beforeParsed', 'filter', 'afterParsed', 'afterRendered'],
        ['beforePageLayout', 'onPageLayout', 'layout', 'renderNode', 'layoutNode', 'onOverflow', 'afterOverflowRemoved',
          'onBreakToken', 'beforeRenderResult', 'afterPageLayout', 'finalizePage']);
      this.pages = noPages();
    }
    get total() {
      return this.pages.length;
    }
    async flow(content, renderTo, prepare) {
      const {beforeParsed, filter, afterParsed, afterRendered} = this.hooks;
      const wholeBody = !content;
      const kept = document.querySelector("body > template[data-ref='pagedjs-content']");
      if (wholeBody) {
        content = kept ? kept.content : document.createDocumentFragment();
        // The hooks get the content outside the document, as in paged.js. The nodes stay the same, so a canvas keeps
        // its drawing and an element its listeners.
        if (!kept && [beforeParsed, filter, afterParsed].some(hook => hook.hooks.length)) {
          content.append(...document.body.childNodes);
        }
      }
      try {
        await beforeParsed.trigger(content, this);
        if (typeof content === 'string') content = document.createRange().createContextualFragment(content);
        filter.triggerSync(content);
        this.source = content;
        this.emit('rendering', content);
        await afterParsed.trigger(content, this);
      } finally {
        if (content?.childNodes) {
          const target = renderTo?.isConnected ? renderTo : document.body;
          target.append(...(wholeBody ? content : content.cloneNode(true)).childNodes);
        }
      }
      await this.loadFonts();
      prepare?.();
      this.rendered = true;
      await afterRendered.trigger(this.pages, this);
      this.emit('rendered', this.pages);
      return this;
    }
    // Waits for all that the pages need.
    async loadFonts() {
      // A style sheet that failed looks like one that still loads, so wait for the document and not for each of them.
      if (document.readyState !== 'complete') await new Promise(resolve => addEventListener('load', resolve, {once: true}));
      const images = [...document.images];
      images.forEach(image => { image.loading = 'eager'; });
      await Promise.all(images.filter(image => !image.complete).map(loaded));
      await Promise.all([...document.fonts].map(font => font.load().catch(() => {
        console.warn('Failed to preload font-family:', font.family);
      })));
      await document.fonts.ready;
    }
  }

  class Handler {
    constructor(chunker, polisher, caller) {
      this.chunker = chunker;
      this.polisher = polisher;
      this.caller = caller;
      const hooks = {...chunker?.hooks, ...polisher?.hooks, ...caller?.hooks};
      for (const name in hooks) {
        if (name in this) hooks[name].register(this[name].bind(this));
      }
    }
  }

  const registeredHandlers = [];
  const registerHandlers = (...handlers) => { registeredHandlers.push(...handlers); };
  const initializeHandlers = (chunker, polisher, caller) =>
    registeredHandlers.map(Registered => new Registered(chunker, polisher, caller));

  class Previewer {
    constructor(settings) {
      this.settings = settings || {};
      this.polisher = new Polisher();
      this.chunker = new Chunker(undefined, undefined, this.settings);
      this.hooks = makeHooks(this, ['beforePreview', 'afterPreview'], []);
      this.chunker.on('rendering', () => this.emit('rendering', this.chunker));
    }
    registerHandlers(...handlers) {
      registerHandlers(...handlers);
    }
    initializeHandlers() {
      return initializeHandlers(this.chunker, this.polisher, this);
    }
    preview(content, stylesheets, renderTo) {
      return wait(this.show(content, stylesheets, renderTo));
    }
    async show(content, stylesheets, renderTo) {
      const start = performance.now();
      await this.hooks.beforePreview.trigger(content, renderTo);
      this.polisher.setup();
      this.handlers = this.initializeHandlers();
      await this.polisher.add(...(stylesheets || []));
      const flow = await this.chunker.flow(content, renderTo, () => {
        inheritFromBody(this.polisher.base);
        adaptBoxes();
      });
      flow.performance = performance.now() - start;
      this.emit('rendered', flow);
      await this.hooks.afterPreview.trigger(flow.pages);
      return flow;
    }
  }

  for (const type of [Handler, Previewer, Chunker]) Object.assign(type.prototype, emitter);

  window.Paged = Object.freeze({
    Chunker, Handler, Polisher, Previewer, initializeHandlers, registerHandlers, registeredHandlers,
    // Not in paged.js: for the program that prints.
    get ready() {
      return ready;
    },
  });

  if (!CSS.supports('float', 'footnote')) warn('this browser is not zchromium. Footnotes, running headers and more will be missing');
  if (/\/paged(\.min)?\.js$/.test(document.currentScript?.src.split(/[?#]/)[0])) return;

  const config = window.PagedConfig || {};
  const previewer = new Previewer(config.settings);
  const start = async () => {
    await config.before?.();
    const done = config.auto === false ? undefined : await previewer.preview(config.content, config.stylesheets, config.renderTo);
    await config.after?.(done);
  };
  if (document.readyState === 'loading') {
    document.addEventListener('readystatechange', () => wait(start()), {once: true});
  } else {
    wait(start());
  }
})();
