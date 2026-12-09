// Site behaviour: theme toggle, progress bar, scroll-spy TOC, search,
// download menu, GitHub dropdown, copy-for-LLM. Extracted verbatim from
// BaseLayout.astro 10 Dec 2026 during the layout split.
      (function () {
        var toggle = document.getElementById('themeToggle');
        if (toggle) toggle.addEventListener('click', function () {
          var next = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
          document.documentElement.dataset.theme = next;
          try { localStorage.setItem('theme', next); } catch (e) {}
        });
        var bar = document.getElementById('progress');
        var toTop = document.getElementById('toTop');
        function onScroll() {
          var h = document.documentElement;
          var max = h.scrollHeight - h.clientHeight;
          if (bar) bar.style.width = (max > 0 ? (h.scrollTop / max) * 100 : 0) + '%';
          if (toTop) toTop.classList.toggle('show', h.scrollTop > 600);
        }
        document.addEventListener('scroll', onScroll, { passive: true }); onScroll();
        if (toTop) toTop.addEventListener('click', function () { window.scrollTo({ top: 0, behavior: 'smooth' }); });
        var links = document.querySelectorAll('[data-toc]');
        if ('IntersectionObserver' in window && links.length) {
          var byId = {};
          links.forEach(function (a) { byId[a.getAttribute('data-toc')] = a; });
          var obs = new IntersectionObserver(function (entries) {
            entries.forEach(function (en) {
              if (en.isIntersecting) {
                links.forEach(function (a) { a.classList.remove('active'); });
                var a = byId[en.target.id]; if (a) a.classList.add('active');
              }
            });
          }, { rootMargin: '-90px 0px -70% 0px' });
          links.forEach(function (a) {
            var t = document.getElementById(a.getAttribute('data-toc'));
            if (t) obs.observe(t);
          });
        }
        // Search overlay (Ctrl/Cmd+K), index fetched lazily from /search-index.json
        var overlay = document.getElementById('searchOverlay');
        var input = document.getElementById('searchInput');
        var results = document.getElementById('searchResults');
        var BASE = (window.__SITE_BASE__ || '').replace(/\/$/, '');
        var indexData = null, selected = -1, currentItems = [];
        function renderResults(items) {
          currentItems = items; selected = items.length ? 0 : -1;
          if (!results) return;
          if (!items.length) { results.innerHTML = '<div class="r-empty">No results. Try “ML-KEM”, “deadline”, “Fireship” or “harvest”.</div>'; return; }
          results.innerHTML = items.map(function (it, i) {
            return '<a href="' + it.url + '" data-i="' + i + '" class="' + (i === selected ? 'sel' : '') + '">' +
              '<span class="r-page">' + it.page + '</span><div class="r-title">' + it.title + '</div><div class="r-ex">' + it.excerpt + '</div></a>';
          }).join('');
          results.querySelectorAll('a').forEach(function (a) {
            a.addEventListener('mouseenter', function () { select(Number(a.getAttribute('data-i'))); });
          });
        }
        function select(i) {
          selected = i; if (!results) return;
          results.querySelectorAll('a').forEach(function (a, j) { a.classList.toggle('sel', j === selected); });
        }
        function runSearch(q) {
          q = (q || '').trim().toLowerCase();
          if (!indexData) { if (results) results.innerHTML = '<div class="r-empty">Loading index...</div>'; return; }
          if (!q) { renderResults(indexData.slice(0, 8)); return; }
          var scored = indexData.map(function (it) {
            var hay = (it.title + ' ' + it.page + ' ' + it.excerpt).toLowerCase();
            var score = hay.indexOf(q) === -1 ? -1 : (it.title.toLowerCase().indexOf(q) !== -1 ? 2 : 1);
            if (score === 2 && it.title.toLowerCase().indexOf(q) === 0) score = 3;
            return { it: it, score: score };
          }).filter(function (x) { return x.score > 0; }).sort(function (a, b) { return b.score - a.score; }).slice(0, 12).map(function (x) { return x.it; });
          renderResults(scored);
        }
        function openSearch() {
          if (!overlay) return;
          overlay.hidden = false;
          document.body.style.overflow = 'hidden';
          if (!indexData) {
            fetch(BASE + '/search-index.json').then(function (r) { return r.json(); }).then(function (d) {
              indexData = d; runSearch(input ? input.value : '');
            }).catch(function () { if (results) results.innerHTML = '<div class="r-empty">Search index could not be loaded.</div>'; });
          } else { runSearch(input ? input.value : ''); }
          setTimeout(function () { if (input) { input.focus(); input.select(); } }, 30);
        }
        function closeSearch() {
          if (!overlay) return;
          overlay.hidden = true; document.body.style.overflow = '';
        }
        var openBtn = document.getElementById('searchOpen');
        if (openBtn) openBtn.addEventListener('click', openSearch);
        // Pressing "/" anywhere outside a text field opens search (docs convention)
        document.addEventListener('keydown', function (e) {
          if (e.key !== '/' || e.ctrlKey || e.metaKey || e.altKey) return;
          var t = e.target;
          if (t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.tagName === 'SELECT' || t.isContentEditable)) return;
          if (overlay && !overlay.hidden) return;
          e.preventDefault();
          openSearch();
        });
        if (input) input.addEventListener('input', function () { runSearch(input.value); });
        if (overlay) overlay.addEventListener('mousedown', function (e) { if (e.target === overlay) closeSearch(); });
        document.addEventListener('keydown', function (e) {
          if ((e.ctrlKey || e.metaKey) && (e.key === 'k' || e.key === 'K')) { e.preventDefault(); overlay && !overlay.hidden ? closeSearch() : openSearch(); }
          if (!overlay || overlay.hidden) return;
          if (e.key === 'Escape') closeSearch();
          if (e.key === 'ArrowDown') { e.preventDefault(); select(Math.min(selected + 1, currentItems.length - 1)); }
          if (e.key === 'ArrowUp') { e.preventDefault(); select(Math.max(selected - 1, 0)); }
          if (e.key === 'Enter' && selected >= 0 && currentItems[selected]) { location.href = currentItems[selected].url; }
        });
        // Download menu: PDF editions + this page as MD/HTML + Copy for LLM
        var dlBtn = document.getElementById('dlBtn');
        var dlMenu = document.getElementById('dlMenu');
        var toast = document.getElementById('toast');
        var toastTimer = null;
        function showToast(msg) {
          if (!toast) return;
          toast.textContent = msg; toast.hidden = false;
          clearTimeout(toastTimer);
          toastTimer = setTimeout(function () { toast.hidden = true; }, 2600);
        }
        function closeDl() { if (dlMenu) { dlMenu.hidden = true; if (dlBtn) dlBtn.setAttribute('aria-expanded', 'false'); } }
        if (dlBtn && dlMenu) {
          dlBtn.addEventListener('click', function (e) {
            e.stopPropagation();
            if (typeof closeGh === 'function') closeGh();
            var open = dlMenu.hidden;
            dlMenu.hidden = !open;
            dlBtn.setAttribute('aria-expanded', String(open));
          });
          document.addEventListener('click', function (e) {
            if (!dlMenu.hidden && !dlMenu.contains(e.target)) closeDl();
          });
          document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeDl(); });
        }
        var ghBtn = document.getElementById('ghBtn');
        var ghMenu = document.getElementById('ghMenu');
        function closeGh() { if (ghMenu) { ghMenu.hidden = true; if (ghBtn) ghBtn.setAttribute('aria-expanded', 'false'); } }
        if (ghBtn && ghMenu) {
          ghBtn.addEventListener('click', function (e) {
            e.stopPropagation();
            var open = ghMenu.hidden;
            closeDl();
            ghMenu.hidden = !open;
            ghBtn.setAttribute('aria-expanded', String(open));
          });
          document.addEventListener('click', function (e) {
            if (!ghMenu.hidden && !ghMenu.contains(e.target)) closeGh();
          });
          document.addEventListener('keydown', function (e) { if (e.key === 'Escape') closeGh(); });
        }
        function rawForPage() {
          var path = location.pathname;
          var gh = 'https://raw.githubusercontent.com/psadi/pqc-research/main/';
          if (path.indexOf('/guide/') !== -1) return { url: gh + 'src/pages/guide.mdx', name: 'pqc-industry-guide.md' };
          if (path.indexOf('/analysis/') !== -1) return { url: gh + 'post-quantum-cryptography-analysis.md', name: 'pqc-evidence-analysis.md' };
          if (path.indexOf('/references/') !== -1) return { url: gh + 'src/pages/references.mdx', name: 'pqc-references.md' };
          if (path.indexOf('/graph/') !== -1) return { url: BASE + '/graph.json', name: 'pqc-knowledge-graph.json' };
          return { url: gh + 'src/pages/index.mdx', name: 'pqc-index.md' };
        }
        function saveText(text, name, type) {
          var blob = new Blob([text], { type: type });
          var a = document.createElement('a');
          a.href = URL.createObjectURL(blob);
          a.download = name;
          document.body.appendChild(a); a.click(); a.remove();
          setTimeout(function () { URL.revokeObjectURL(a.href); }, 1500);
        }
        var dlMd = document.getElementById('dlMd');
        if (dlMd) dlMd.addEventListener('click', function () {
          var r = rawForPage();
          fetch(r.url).then(function (resp) { return resp.text(); }).then(function (text) {
            saveText(text, r.name, r.name.endsWith('.json') ? 'application/json' : 'text/markdown');
            showToast('✓ Downloaded ' + r.name); closeDl();
          }).catch(function () { showToast('Download failed - open the GitHub raw file instead'); });
        });
        var dlHtml = document.getElementById('dlHtml');
        if (dlHtml) dlHtml.addEventListener('click', function () {
          fetch(location.href).then(function (resp) { return resp.text(); }).then(function (text) {
            var slug = location.pathname.replace(/\//g, '-').replace(/^-+|-+$/g, '') || 'index';
            saveText(text, slug + '.html', 'text/html');
            showToast('✓ Downloaded this page as HTML'); closeDl();
          }).catch(function () { showToast('HTML download failed'); });
        });
        var copyBtn = document.getElementById('copyLlm');
        if (copyBtn) copyBtn.addEventListener('click', async function () {
          var r = rawForPage();
          var mainEl = document.querySelector('main');
          var pageText = mainEl && mainEl.innerText ? mainEl.innerText.trim() : '';
          var seen = {};
          var linkLines = [];
          document.querySelectorAll('main a[href]').forEach(function (a) {
            var href = new URL(a.getAttribute('href'), location.href).href;
            if (seen[href]) return;
            seen[href] = true;
            if (linkLines.length < 120) linkLines.push('- ' + (a.innerText.trim().replace(/\s+/g, ' ') || href) + ': ' + href);
          });
          var rawText = '', llmsText = '';
          try { rawText = await (await fetch(r.url)).text(); } catch (e) {}
          try { llmsText = await (await fetch(BASE + '/llms.txt')).text(); } catch (e) {}
          var bundle =
            '# ' + document.title + '\n' +
            'Source: ' + location.href + '\n' +
            'Site: PQC - Readiness, Where We Are (index: ' + BASE + '/llms.txt)\n\n' +
            '## Page content (rendered text)\n\n' + pageText + '\n\n' +
            (linkLines.length ? '## Links on this page\n\n' + linkLines.join('\n') + '\n\n' : '') +
            (rawText ? '## Raw source (' + r.name + ')\n\n' + rawText + '\n\n' : '') +
            (llmsText ? '## Site index (llms.txt)\n\n' + llmsText : '');
          function fallbackCopy() {
            var ta = document.createElement('textarea');
            ta.value = bundle; ta.style.position = 'fixed'; ta.style.opacity = '0';
            document.body.appendChild(ta); ta.select();
            // Intentional legacy fallback. execCommand is deprecated. It stays here for browsers without the Clipboard API.
            try { document.execCommand('copy'); showToast('✓ Copied for LLM (' + Math.round(bundle.length / 1024) + ' KB)'); } catch (e) { showToast('Copy failed - use Markdown download'); }
            ta.remove();
          }
          if (navigator.clipboard && navigator.clipboard.writeText) {
            navigator.clipboard.writeText(bundle).then(function () { showToast('✓ Copied for LLM (' + Math.round(bundle.length / 1024) + ' KB)'); }).catch(fallbackCopy);
          } else fallbackCopy();
          closeDl();
        });
        // Google Analytics: opt-in consent. No analytics script loads until accepted.
        var GA_CONSENT_KEY = 'pqc-ga-consent';
        var gaLoaded = false;
        function loadGA() {
          if (gaLoaded || !window.__GA_ID) return;
          gaLoaded = true;
          var gaScript = document.createElement('script');
          gaScript.async = true;
          gaScript.src = 'https://www.googletagmanager.com/gtag/js?id=' + window.__GA_ID;
          document.head.appendChild(gaScript);
          window.dataLayer = window.dataLayer || [];
          function gtag() { window.dataLayer.push(arguments); }
          window.gtag = gtag;
          gtag('js', new Date());
          gtag('config', window.__GA_ID);
        }
        function getGaConsent() {
          try { return localStorage.getItem(GA_CONSENT_KEY); } catch (e) { return null; }
        }
        function setGaConsent(value) {
          try { localStorage.setItem(GA_CONSENT_KEY, value); } catch (e) {}
        }
        var gaBanner = document.getElementById('gaConsent');
        var gaAccept = document.getElementById('gaAccept');
        var gaDecline = document.getElementById('gaDecline');
        if (window.__GA_ID && gaBanner) {
          var storedConsent = getGaConsent();
          if (storedConsent === 'accepted') {
            loadGA();
          } else if (!storedConsent) {
            gaBanner.hidden = false;
          }
        }
        if (gaAccept) gaAccept.addEventListener('click', function () {
          setGaConsent('accepted');
          if (gaBanner) gaBanner.hidden = true;
          loadGA();
        });
        if (gaDecline) gaDecline.addEventListener('click', function () {
          setGaConsent('declined');
          if (gaBanner) gaBanner.hidden = true;
        });
      })();
