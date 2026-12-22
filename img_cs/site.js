document.addEventListener('DOMContentLoaded', () => {
  const main = document.querySelector('.main');
  if (!main) return;

  const isChinese = document.documentElement.lang === 'zh-CN';
  const nav = main.querySelector('.title');
  nav?.classList.add('topbar');
  nav?.insertAdjacentHTML('afterbegin', `<span class="brand-name"><b>CHENGWEI</b><em>LIU</em></span>`);

  const homeNav = main.querySelector('.site-nav');
  if (homeNav) {
    const subtitles = [...main.querySelectorAll('.subtitle')];
    const language = homeNav.querySelector('.language');
    subtitles.forEach((heading, index) => {
      heading.id = 'section-' + (index + 1);
      const link = document.createElement('a');
      link.href = '#' + heading.id;
      link.textContent = heading.textContent.trim();
      link.className = 'section-link';
      homeNav.insertBefore(link, language);
    });
    const newsHeading = subtitles.find(el => /News|最新动态/.test(el.textContent));
    if (newsHeading) {
      const timeline = document.createElement('div');
      timeline.className = 'news-timeline';
      let node = newsHeading.nextElementSibling;
      const newsItems = [];
      while (node && node.tagName !== 'HR') {
        const next = node.nextElementSibling;
        if (node.tagName === 'P' && node.textContent.trim()) {
          node.querySelector('img[src*="new.gif"]')?.remove();
          node.classList.add('news-item');
          const html = node.innerHTML.replace(/^\s*&nbsp;\s*/i, '').trim();
          const asciiColon = html.indexOf(':');
          const fullWidthColon = html.indexOf('：');
          const splitAt = [asciiColon, fullWidthColon].filter(index => index > -1).sort((a, b) => a - b)[0] ?? -1;
          if (splitAt > -1) node.innerHTML = `<time>${html.slice(0, splitAt)}</time><span>${html.slice(splitAt + 1).trim()}</span>`;
          timeline.appendChild(node);
          newsItems.push(node);
        } else node.remove();
        node = next;
      }
      newsHeading.insertAdjacentElement('afterend', timeline);
      if (newsItems.length > 8) {
        newsItems.slice(8).forEach(el => el.hidden = true);
        const toggle = document.createElement('button');
        toggle.className = 'news-toggle';
        toggle.type = 'button';
        toggle.textContent = isChinese ? `查看更早的 ${newsItems.length - 8} 条动态` : `View ${newsItems.length - 8} earlier updates`;
        toggle.addEventListener('click', () => {
          const expanding = newsItems[8].hidden;
          newsItems.slice(8).forEach(el => el.hidden = !expanding);
          toggle.textContent = expanding ? (isChinese ? '收起早期动态' : 'Collapse earlier updates') : (isChinese ? `查看更早的 ${newsItems.length - 8} 条动态` : `View ${newsItems.length - 8} earlier updates`);
        });
        timeline.insertAdjacentElement('afterend', toggle);
      }
    }

    const serviceHeading = subtitles.find(el => /Academic Services|学术服务/.test(el.textContent));
    if (serviceHeading) {
      const grid = document.createElement('div');
      grid.className = 'service-grid';
      let node = serviceHeading.nextElementSibling;
      while (node && node.tagName !== 'HR') {
        const next = node.nextElementSibling;
        if (node.tagName === 'P' && node.textContent.trim() && !node.classList.contains('compact-list')) {
          const card = document.createElement('article');
          card.className = 'service-card';
          node.classList.add('service-label');
          const afterPair = next?.classList.contains('compact-list') ? next.nextElementSibling : next;
          card.appendChild(node);
          if (next?.classList.contains('compact-list')) card.appendChild(next);
          grid.appendChild(card);
          node = afterPair;
          continue;
        }
        if (!node.textContent.trim()) node.remove();
        node = next;
      }
      serviceHeading.insertAdjacentElement('afterend', grid);
    }

    const teachingHeading = subtitles.find(el => /Teaching|教学/.test(el.textContent));
    teachingHeading?.nextElementSibling?.classList.add('teaching-card');
  } else {
    document.body.classList.add('publications-page');
    const missingPublicationLinks = new Map([
      ['ATLAS: Agentic Taxonomy of Large-Scale Software Ecosystems', 'https://arxiv.org/pdf/2606.21597'],
      ['CCMG: Enhancing Conventional Commit Message Generation with Hierarchical Context', 'https://ieeexplore.ieee.org/document/11516318/'],
      ['Break to Adapt: Knowledge-Based Updates of Breaking Dependencies in JavaScript', 'https://nesa.zju.edu.cn/download/auto_20260423_yifan-2026fse.pdf'],
      ['One Trigger, Multiple Victims: Clean-Label Neighborhood Backdoor Attacks', 'https://doi.org/10.1109/TIFS.2026.3678359'],
      ['Causality-aware Safety Testing for Autonomous Driving Systems', 'https://arxiv.org/pdf/2506.08688'],
      ['Scratching the Iceberg: Unveiling the Outdated Third-Party Native Libraries', 'https://sen-chen.github.io/pdf/C60-SANER2026-Scratching%20the%20Iceberg%20Unveiling%20the%20Outdated%20Third-Party%20Native%20Libraries%20in%20Android%20Apps.pdf'],
      ['FedMut: Generalized Federated Learning via Stochastic Mutation', 'https://ojs.aaai.org/index.php/AAAI/article/download/29146/30169']
    ]);
    const publicationEntries = [...main.querySelectorAll('p')];
    publicationEntries.forEach((entry, index) => {
      if (!entry.textContent.trim()) return;
      entry.classList.add('publication-card');
      entry.style.setProperty('--order', index);
      const mediaLink = entry.querySelector('a.media[href=""]');
      if (mediaLink) {
        const match = [...missingPublicationLinks].find(([title]) => entry.textContent.includes(title));
        if (match) mediaLink.href = match[1];
      }
    });

    fetch('./img_cs/paper_insights.json?v=20260712c', { cache: 'no-store' })
      .then(response => response.ok ? response.json() : Promise.reject(new Error('insights unavailable')))
      .then(insights => {
        publicationEntries.forEach(entry => {
          if (!entry.classList.contains('publication-card')) return;
          const quoted = [...entry.textContent.matchAll(/"([^"]+)"/g)].map(match => match[1]);
          const title = quoted.sort((a, b) => b.length - a.length)[0]?.replace(/,$/, '');
          const insight = title ? insights[title] : null;
          if (!insight) return;

          const toggle = document.createElement('button');
          toggle.type = 'button';
          toggle.className = 'insight-toggle';
          toggle.setAttribute('aria-expanded', 'false');
          toggle.textContent = 'Paper insight';

          const panel = document.createElement('aside');
          panel.className = `paper-insight ${insight.status === 'available' ? 'is-available' : 'is-unavailable'}`;
          panel.setAttribute('aria-label', `Summary of ${title}`);

          const copy = document.createElement('div');
          copy.className = 'paper-insight-copy';
          const label = document.createElement('span');
          label.className = 'insight-label';
          label.textContent = insight.status === 'available' ? 'Based on the paper full text' : 'Full text unavailable';
          const summary = document.createElement('p');
          summary.textContent = insight.status === 'available' ? insight.summary : 'Paper full text is currently unavailable, so no speculative summary is provided.';
          copy.append(label, summary);
          panel.appendChild(copy);

          if (insight.figure) {
            const figure = document.createElement('figure');
            const image = document.createElement('img');
            image.src = `./img_cs/paper_figures/${insight.figure}?v=20260712c`;
            image.alt = insight.caption || `Representative figure from ${title}`;
            image.loading = 'lazy';
            const caption = document.createElement('figcaption');
            caption.textContent = `${insight.caption || 'Representative figure'} · p. ${insight.page}`;
            figure.append(image, caption);
            panel.appendChild(figure);
          }

          toggle.addEventListener('click', event => {
            event.stopPropagation();
            const expanded = entry.classList.toggle('insight-expanded');
            toggle.setAttribute('aria-expanded', String(expanded));
          });
          entry.append(toggle, panel);
        });
      })
      .catch(() => {});
  }

  [...main.querySelectorAll(':scope > p')].filter(p => !p.textContent.trim()).forEach(p => p.remove());
});
