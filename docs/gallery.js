'use strict';

const $ = selector => document.querySelector(selector);
const stages = ['R8', 'B48', 'B52'];
const query = new URLSearchParams(location.search);
let lang = Number(query.get('lang') === 'en');
let selected = ships.find(ship => ship.id === query.get('ship')) || ships[0];
let stage = stages.includes(query.get('stage')) ? stages.indexOf(query.get('stage')) : 2;
let view = ['compare', 'detail', '3d'].includes(query.get('view')) ? query.get('view') : 'single';
let group = '';
let split = 50;
const t = (zh, en) => lang ? en : zh;
const designOf = ship => ships.find(s => s.id === ship.design);
const title = ship => designOf(ship).name[lang] + (ship.id === ship.design ? '' : t('型',' class'));
const fleet = () => ships.filter(ship => !group || ship.role[0] === group);
const src = (ship, i) => `ships/${stages[i]}/${ship.id}.webp`;
const expand = '<svg viewBox="0 0 24 24"><path d="M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6"/></svg>';
const intro = [...document.querySelectorAll('[data-en]')];
intro.forEach(node => node.dataset.zh = node.textContent);

function label(node, text) {
  node.setAttribute('aria-label', text);
  node.title = text;
}

function localize() {
  document.documentElement.lang = t('zh-CN', 'en');
  intro.forEach(node => node.textContent = node.dataset[t('zh', 'en')]);
  $('#zh').setAttribute('aria-pressed', !lang);
  $('#en').setAttribute('aria-pressed', Boolean(lang));
  $('#repo').href = 'https://github.com/freefoxcm/trisolaris-departure' + t('', '/blob/main/README.en.md');
  label($('#filter'), t('按舰种筛选', 'Filter by type'));
  label($('#mobile'), t('选择舰艇', 'Choose a ship'));
  label($('#prev'), t('上一艘 (←)', 'Previous ship (←)'));
  label($('#next'), t('下一艘 (→)', 'Next ship (→)'));
  label($('#close'), t('关闭 (Esc)', 'Close (Esc)'));
  const types = new Map(ships.map(s => [s.role[0], s.role[lang]]));
  $('#filter').replaceChildren(new Option(t('全部舰种', 'All types'), ''));
  types.forEach((name, key) => $('#filter').add(new Option(name, key)));
  $('#filter').value = group;
  buildIndex();
}

function buildIndex() {
  const items = fleet();
  $('#count').textContent = `${String(items.length).padStart(2,'0')} / 27`;
  $('#prev').disabled = $('#next').disabled = items.length === 1;
  $('#index').innerHTML = items.map(s => `
    <button data-id="${s.id}">
      <small>${s.id}</small><img loading="lazy" src="${src(s,2)}" alt="">
      <span>${title(s)}<em>${s.role[lang]}</em></span>
    </button>`).join('');
  $('#mobile').replaceChildren(...items.map(s => new Option(s.id + ' · ' + title(s), s.id)));
  if (!items.includes(selected)) selected = items[0];
  showShip();
}

function showShip() {
  const s = selected;
  $('#mobile').value = s.id;
  const list = $('#index');
  list.querySelector('[aria-current]')?.removeAttribute('aria-current');
  const active = list.querySelector(`[data-id="${s.id}"]`);
  active.setAttribute('aria-current', 'true');
  const y = active.offsetTop - list.scrollTop;
  if (y < 0 || y + active.offsetHeight > list.clientHeight)
    list.scrollTop = active.offsetTop - (list.clientHeight - active.offsetHeight) / 2;
  $('#number').textContent = s.id;
  $('h1').textContent = title(s);
  $('#role').textContent = s.role[lang] + (s.id === s.design ? '  /  ' + s.name[1-lang] :
    t(' · 与 ' + s.design + ' 号同型', ' · Sister of ' + s.design));
  document.title = s.id + ' · ' + title(s) + t(' | 三体舰队 · 启航', ' | Trisolaran Fleet');
  render();
}

function choose(id) {
  selected = ships.find(s => s.id === id);
  split = 50;
  showShip();
}

function move(delta) {
  const items = fleet();
  choose(items[(items.indexOf(selected) + delta + items.length) % items.length].id);
}

function photo(i) {
  const description = selected.id + ' · ' + title(selected) + ' / ' + stages[i];
  return `<button class="photo" data-zoom="${i}" aria-label="${t('放大', 'Enlarge')} ${description}">
    <img src="${src(selected,i)}" alt="${description}">
    <span class="tag">${stages[i]}</span><span class="expand">${expand}</span></button>`;
}

function detail() {
  const s = selected;
  return `<div class="wipe" style="--split:${split}%">
    ${['a','b'].map((side,i) => `<img src="ships/detail/${s.id}-${side}.jpg" alt="${s.detail[lang]} · ${s.pair[i]}">`).join('')}
    <span class="tag">${s.pair[0]}</span><span class="tag right">${s.pair[1]}</span>
    <div class="divider"><b>‹ ›</b></div>
    <input type="range" min="0" max="100" value="${split}" aria-label="${t('拖动对比细节', 'Slide to compare details')}">
  </div>`;
}

function render() {
  const s = selected;
  const names = [t('编队初稿','Formation'), t('结构深化','Refinement'), t('最终定稿','Final model')];
  const [early, mid] = designs[s.design];
  const notes = [early, s.cargo || mid, s.note];
  const viewer = $('#stage');
  orbit.leave();
  const model = view === '3d';
  viewer.className = model ? 'model' : view;
  const closeup = view === 'detail';
  const compare = view === 'compare';
  const sisters = s.id === '24' || s.id === '25';
  for (const button of $('#modes').children)
    button.setAttribute('aria-pressed', button.dataset.view === view);
  if (model) {
    stage = 2;
    orbit.show(viewer, s);
  } else if (compare) {
    viewer.innerHTML = stages.map((v,i) => `<article>${photo(i)}
      <h3>${names[i]}</h3><p>${notes[i][lang]}</p></article>`).join('');
  } else if (closeup) {
    viewer.innerHTML = detail() + `<button class="expand" data-zoom="detail" aria-label="${t('放大细节','Enlarge detail')}">${expand}</button>`;
  } else {
    viewer.innerHTML = photo(stage);
  }
  const heading = model ? t('B52 · 三维舰体','B52 · 3D model') : closeup ? s.detail[lang] : compare ? t('全舰对照','Three revisions') :
    stage === 2 ? s.detail[lang] : names[stage];
  const note = model ? t('左键拖动旋转，滚轮缩放，右键拖动平移。触屏用单指旋转，双指缩放或平移。',
    'Drag to orbit, scroll to zoom and right-drag to pan. On touchscreens, drag with one finger or pinch and pan with two.') : closeup ? s.note[lang] : compare ?
    t('各版独立取景，画面比例不代表实际舰长。点击舰图可放大查看。','Each render is framed separately. Image size does not indicate hull length. Select any image to enlarge it.') : notes[stage][lang];
  const hint = sisters ? t('同型舰对比','Sister ships') : t('版本对比','Revisions');
  $('#caption').innerHTML = `<div><h2>${heading}</h2><small>${closeup ? hint + t(' · 拖动分界线',' · Drag to compare') : s.id + ' · ' + title(s)}</small></div><p>${note}</p>`;
  $('#timeline').innerHTML = stages.map((v,i) => `<button data-stage="${i}" aria-pressed="${view === 'single' && stage === i}">
    <img src="${src(s,i)}" alt=""><span><b>${v}</b><em>${names[i]}</em></span></button>`).join('');
  const url = new URL(location.href);
  url.search = new URLSearchParams({lang:t('zh','en'), ship:s.id, stage:stages[stage], view});
  // Some browsers restrict history changes for local files.
  try { history.replaceState(null, '', url); } catch {}
}

function changeStage(i) {
  stage = i;
  view = 'single';
  render();
  $('#timeline').children[i].focus({preventScroll:true});
}

const dialog = $('dialog');
$('#stage').onclick = event => {
  const button = event.target.closest('[data-zoom]');
  if (!button) return;
  const i = button.dataset.zoom;
  $('#full').innerHTML = i === 'detail' ? detail() :
    `<img src="${src(selected,i)}" alt="${title(selected)} ${stages[i]}">`;
  label(dialog, title(selected) + ' · ' + (i === 'detail' ? selected.detail[lang] : stages[i]));
  dialog.showModal();
};
document.addEventListener('input', event => {
  if (!event.target.matches('.wipe input')) return;
  split = event.target.value;
  for (const el of document.querySelectorAll('.wipe')) {
    el.style.setProperty('--split', split + '%');
    el.querySelector('input').value = split;
  }
});
dialog.onclick = event => {
  if (!event.target.closest('.wipe')) dialog.close();
};
dialog.onclose = () => $('#full').replaceChildren();
$('#index').onclick = event => {
  const button = event.target.closest('button');
  if (button) choose(button.dataset.id);
};
$('#mobile').onchange = event => choose(event.target.value);
$('#filter').onchange = event => { group = event.target.value; buildIndex(); };
$('#prev').onclick = () => move(-1);
$('#next').onclick = () => move(1);
$('#zh').onclick = () => { lang = 0; localize(); };
$('#en').onclick = () => { lang = 1; localize(); };
$('#modes').onclick = event => {
  const button = event.target.closest('button');
  if (button) { view = button.dataset.view; render(); }
};
$('#timeline').onclick = event => {
  const button = event.target.closest('button');
  if (button) changeStage(Number(button.dataset.stage));
};
document.addEventListener('keydown', event => {
  if (dialog.open || event.target.matches('select,input') || event.altKey || event.ctrlKey || event.metaKey) return;
  if (event.key === 'ArrowLeft') move(-1);
  if (event.key === 'ArrowRight') move(1);
  if (/^[123]$/.test(event.key)) changeStage(Number(event.key)-1);
});
localize();
