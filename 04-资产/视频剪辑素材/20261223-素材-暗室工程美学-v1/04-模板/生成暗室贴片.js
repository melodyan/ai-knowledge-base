#!/usr/bin/env node
/**
 * 暗室工程美学（Obsidian Tech Editorial）— 独立贴片与四比例封面命令行生成器
 * 零第三方 npm 依赖，调用本机 Chrome/Edge 无头渲染 32 位 RGBA 透明 PNG / 高清封面。
 *
 * 用法示例：
 *   node 生成暗室贴片.js hud     out.png "RULE 01 / 03" "写代码前先找成品" 75 1
 *   node 生成暗室贴片.js card    out.png "KEY INSIGHT" "核心跑通就立刻先干活" amber "80 / 100"
 *   node 生成暗室贴片.js pipe    out.png 5 "采集" "转写" "改写" "自动剪辑"
 *   node 生成暗室贴片.js censor  out.png "哔—— 不可维护代码警报"
 *   node 生成暗室贴片.js slate   out.png "01" "写代码前，先找成品" "先调研成熟开源工具再动手" search
 *   node 生成暗室贴片.js compare out.png "自研工具" "1 位|仅单博主" "3~5 种|少量样式" "开源系统" "2,000+|内置素材库" "全流程|更全更流畅" "纯纯的 · 降维打击"
 *   node 生成暗室贴片.js summary out.png "三条核心建议" "先找成品|先调研再写" "接受80分|核心跑通先干活" "只修卡点|拒绝脑补需求" "把时间，还给主线任务。"
 *   node 生成暗室贴片.js cover   out_dir portrait.jpg "主标第一行" "主标第二行" "副标标签" "$ cmd --run" "底部钩子短句" "03 RULES"
 */

const cp = require('child_process');
const fs = require('fs');
const os = require('os');
const path = require('path');

function findBrowser() {
  const cands = [
    process.env.CHROME_PATH,
    'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
    'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/usr/bin/google-chrome',
    '/usr/bin/chromium'
  ].filter(Boolean);
  for (const p of cands) { if (fs.existsSync(p)) return p; }
  throw new Error('未找到 Chrome 或 Edge，请通过环境变量 CHROME_PATH 指定浏览器可执行文件路径。');
}

const ACCENTS = { amber: '#FFB830', coral: '#FF5C5C', emerald: '#34D399' };
const BASE_CSS = `
* { box-sizing:border-box; margin:0; padding:0; }
html, body { background:transparent !important; overflow:hidden; font-family:'Noto Sans SC','Microsoft YaHei',sans-serif; -webkit-font-smoothing:antialiased; }
.mono { font-family:'Consolas','Noto Sans SC','Microsoft YaHei',sans-serif; }
.serif { font-family:'Noto Serif SC','SimSun',serif; }
.glass { background:rgba(11,15,23,0.90); border:1.5px solid rgba(255,255,255,0.16); box-shadow:0 22px 54px rgba(0,0,0,0.62), inset 0 1px 0 rgba(255,255,255,0.14); }
`;
const wrap = (w, h, body, css = '') => `<!doctype html><html><head><meta charset="utf-8"><style>${BASE_CSS}${css}</style></head><body style="width:${w}px;height:${h}px;position:relative;">${body}</body></html>`;

function renderOne(browser, width, height, html, outPath) {
  const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), 'obsidian-tpl-'));
  const htmlFile = path.join(tmpDir, 'page.html');
  const profDir = path.join(tmpDir, 'prof');
  fs.writeFileSync(htmlFile, html, 'utf8');
  fs.mkdirSync(path.dirname(path.resolve(outPath)), { recursive: true });
  const res = cp.spawnSync(browser, [
    '--headless=new', '--disable-gpu', '--no-sandbox', '--hide-scrollbars',
    '--default-background-color=00000000',
    `--window-size=${width},${height}`, '--force-device-scale-factor=1',
    `--user-data-dir=${profDir}`, `--screenshot=${path.resolve(outPath)}`,
    'file:///' + htmlFile.replace(/\\/g, '/')
  ], { encoding: 'utf8', timeout: 30000 });
  fs.rmSync(tmpDir, { recursive: true, force: true });
  if (res.status !== 0) throw new Error(res.stderr || 'Chrome render failed');
}

const ICONS = {
  search: `<svg width="116" height="116" viewBox="0 0 116 116" fill="none"><circle cx="52" cy="52" r="32" stroke="#34D399" stroke-width="7"/><path d="M76 76L98 98" stroke="#FFB830" stroke-width="9" stroke-linecap="round"/><path d="M40 52L48 60L65 43" stroke="#F8FAFC" stroke-width="6" stroke-linecap="round" stroke-linejoin="round"/></svg>`,
  gauge: `<svg width="150" height="116" viewBox="0 0 150 116" fill="none"><path d="M22 92 A54 54 0 1 1 128 92" stroke="rgba(255,255,255,0.16)" stroke-width="11" stroke-linecap="round"/><path d="M22 92 A54 54 0 1 1 124 58" stroke="#34D399" stroke-width="11" stroke-linecap="round"/><text x="75" y="88" text-anchor="middle" fill="#FFB830" font-family="Consolas" font-size="42" font-weight="900">80%</text></svg>`,
  target: `<svg width="116" height="116" viewBox="0 0 116 116" fill="none"><circle cx="58" cy="58" r="42" stroke="rgba(255,255,255,0.22)" stroke-width="5"/><circle cx="58" cy="58" r="24" stroke="#FF5C5C" stroke-width="6"/><circle cx="58" cy="58" r="9" fill="#FFB830"/><path d="M58 8V22M58 94V108M8 58H22M94 58H108" stroke="#F8FAFC" stroke-width="5" stroke-linecap="round"/></svg>`
};

function buildCoverHtml(w, h, imgB64, l1, l2, kicker, cmd, sub, badge) {
  const isWide = w > h;
  const s = Math.min(w, h) / 1080;
  if (isWide) {
    // Landscape 16:9 (1920x1080) or 4:3 (1600x1200): Portrait cleanly framed on right, high-impact editorial typography on left!
    return `<!doctype html><html><head><meta charset="utf-8"><style>${BASE_CSS}
      body{background:#090D14 !important;width:${w}px;height:${h}px;overflow:hidden;}
      .bg{position:absolute;inset:0;background-image:url('${imgB64}');background-size:cover;background-position:center 25%;filter:blur(44px) brightness(0.28);transform:scale(1.15);}
      .port-box{position:absolute;right:0;top:0;bottom:0;width:54%;overflow:hidden;-webkit-mask-image:linear-gradient(90deg,transparent 0%,black 26%,black 100%);}
      .port{width:100%;height:100%;object-fit:cover;object-position:center 22%;filter:contrast(1.06) saturate(1.05);}
      .glow{position:absolute;inset:0;background:radial-gradient(circle at 22% 76%,rgba(255,184,48,0.20),transparent 48%),radial-gradient(circle at 46% 24%,rgba(52,211,153,0.12),transparent 40%);}
      .grid{position:absolute;left:0;top:0;bottom:0;width:58%;background-image:radial-gradient(rgba(255,255,255,0.08) 1.5px,transparent 1.5px);background-size:28px 28px;}
      .frame{position:absolute;inset:24px;border:1.5px solid rgba(255,255,255,0.14);border-radius:22px;}
      .left{position:absolute;left:${Math.round(76*s)}px;top:${Math.round(76*s)}px;bottom:${Math.round(76*s)}px;width:54%;display:flex;flex-direction:column;justify-content:space-between;}
      .pill{display:inline-flex;align-items:center;gap:12px;padding:12px 22px;border-radius:14px;background:rgba(11,15,23,0.88);border:1.5px solid rgba(255,255,255,0.2);color:#F1F5F9;font-size:${Math.round(28*s)}px;font-weight:700;width:fit-content;}
      .dot{width:12px;height:12px;border-radius:50%;background:#FF5C5C;box-shadow:0 0 12px #FF5C5C;}
      .kicker{display:inline-block;padding:10px 22px;background:rgba(255,184,48,0.18);border-left:6px solid #FFB830;border-radius:0 10px 10px 0;color:#FDE68A;font-size:${Math.round(32*s)}px;font-weight:800;width:fit-content;margin-bottom:20px;}
      .h1{font-size:${Math.round(112*s)}px;font-weight:900;color:#F8FAFC;line-height:1.08;}
      .h2{font-size:${Math.round(118*s)}px;font-weight:900;background:linear-gradient(180deg,#FFE48F,#FFB830 60%,#F59E0B);-webkit-background-clip:text;-webkit-text-fill-color:transparent;line-height:1.08;margin-top:6px;}
      .strip{display:flex;align-items:center;justify-content:space-between;padding:18px 24px;border-radius:16px;background:rgba(15,23,36,0.92);border:1.5px solid rgba(255,255,255,0.16);font-size:${Math.round(32*s)}px;font-weight:700;color:#F1F5F9;}
      .bdg{padding:7px 14px;border-radius:10px;background:rgba(52,211,153,0.15);border:1px solid rgba(52,211,153,0.45);color:#34D399;font-size:${Math.round(24*s)}px;}
    </style></head><body>
      <div class="bg"></div><div class="grid"></div><div class="port-box"><img class="port" src="${imgB64}"/></div><div class="glow"></div><div class="frame"></div>
      <div class="left">
        <div class="pill mono"><span class="dot"></span>${cmd}</div>
        <div><div class="kicker">${kicker}</div><div class="h1">${l1}</div><div class="h2">${l2}</div></div>
        <div class="strip"><span><span style="color:#34D399;margin-right:10px;">▸</span>${sub}</span><span class="bdg mono">${badge}</span></div>
      </div>
    </body></html>`;
  }
  // Vertical 9:16 or 3:4
  const is3x4 = (w / h) > 0.65;
  const sc = w / 1080;
  const imgW = is3x4 ? Math.round(w * 0.84) : Math.round(w * 1.02);
  const imgLeft = Math.round((w - imgW) / 2);
  const imgTop = is3x4 ? Math.round(-205 * sc) : Math.round(-135 * sc);
  const topY = is3x4 ? Math.round(52 * sc) : Math.round(130 * sc);
  const botPad = is3x4 ? Math.round(58 * sc) : Math.round(215 * sc);
  return `<!doctype html><html><head><meta charset="utf-8"><style>${BASE_CSS}
    body{background:#090D14 !important;width:${w}px;height:${h}px;overflow:hidden;}
    .bg{position:absolute;inset:0;background-image:url('${imgB64}');background-size:cover;background-position:center 20%;filter:blur(42px) brightness(0.42);transform:scale(1.15);}
    .pw{position:absolute;inset:0;overflow:hidden;-webkit-mask-image:${is3x4 ? 'linear-gradient(90deg,transparent 0%,black 22%,black 78%,transparent 100%)' : 'linear-gradient(90deg,transparent 0%,black 4%,black 96%,transparent 100%)'};}
    .p{position:absolute;width:${imgW}px;height:auto;left:${imgLeft}px;top:${imgTop}px;filter:contrast(1.06) saturate(1.05);}
    .scrim{position:absolute;inset:0;background:linear-gradient(180deg,rgba(9,13,20,0.62) 0%,rgba(9,13,20,0) 20%,rgba(9,13,20,0) 53%,rgba(9,13,20,0.95) 70%,#090D14 82%);}
    .glow{position:absolute;inset:0;background:radial-gradient(circle at 18% 82%,rgba(255,184,48,0.19),transparent 46%),radial-gradient(circle at 86% 76%,rgba(52,211,153,0.12),transparent 40%);}
    .grid{position:absolute;left:0;right:0;bottom:0;height:38%;background-image:radial-gradient(rgba(255,255,255,0.095) 1.5px,transparent 1.5px);background-size:28px 28px;-webkit-mask-image:linear-gradient(180deg,transparent 0%,rgba(0,0,0,0.85) 55%);}
    .frame{position:absolute;inset:24px;border:1.5px solid rgba(255,255,255,0.13);border-radius:22px;}
    .top{position:absolute;top:${topY}px;left:${Math.round(70*sc)}px;right:${Math.round(70*sc)}px;display:flex;justify-content:space-between;align-items:center;}
    .pill{display:inline-flex;align-items:center;gap:12px;padding:11px 22px;border-radius:14px;background:rgba(11,15,23,0.86);border:1.5px solid rgba(255,255,255,0.2);color:#F1F5F9;font-size:${Math.round(28*sc)}px;font-weight:700;}
    .dot{width:12px;height:12px;border-radius:50%;background:#FF5C5C;box-shadow:0 0 12px #FF5C5C;}
    .hero{position:absolute;left:${Math.round(70*sc)}px;right:${Math.round(70*sc)}px;bottom:${botPad}px;display:flex;flex-direction:column;gap:16px;}
    .kicker{display:inline-block;padding:9px 20px;background:rgba(255,184,48,0.18);border-left:6px solid #FFB830;border-radius:0 10px 10px 0;color:#FDE68A;font-size:${Math.round(31*sc)}px;font-weight:800;width:fit-content;}
    .h1{font-size:${Math.round(114*sc)}px;font-weight:900;color:#F8FAFC;line-height:1.06;}
    .h2{font-size:${Math.round(120*sc)}px;font-weight:900;background:linear-gradient(180deg,#FFE48F,#FFB830 58%,#F59E0B);-webkit-background-clip:text;-webkit-text-fill-color:transparent;line-height:1.06;}
    .strip{display:flex;align-items:center;justify-content:space-between;padding:18px 24px;border-radius:16px;background:rgba(15,23,36,0.92);border:1.5px solid rgba(255,255,255,0.16);font-size:${Math.round(34*sc)}px;font-weight:700;color:#F1F5F9;}
    .bdg{padding:7px 14px;border-radius:10px;background:rgba(52,211,153,0.15);border:1px solid rgba(52,211,153,0.45);color:#34D399;font-size:${Math.round(25*sc)}px;}
  </style></head><body>
    <div class="bg"></div><div class="pw"><img class="p" src="${imgB64}"/></div><div class="scrim"></div><div class="glow"></div><div class="grid"></div><div class="frame"></div>
    <div class="top"><div class="pill mono"><span class="dot"></span>${cmd}</div></div>
    <div class="hero">
      <div class="kicker">${kicker}</div>
      <div><div class="h1">${l1}</div><div class="h2">${l2}</div></div>
      <div class="strip"><span><span style="color:#34D399;margin-right:10px;">▸</span>${sub}</span><span class="bdg mono">${badge}</span></div>
    </div>
  </body></html>`;
}

function main() {
  const [,, mode, out, ...args] = process.argv;
  if (!mode || !out) {
    console.log('用法: node 生成暗室贴片.js <hud|card|pipe|censor|slate|compare|summary|cover> <输出路径> [参数...]');
    process.exit(0);
  }
  const browser = findBrowser();

  if (mode === 'hud') {
    const [code = '01 · CHAPTER', title = '章节标题', pct = '30', active = '0'] = args;
    const act = Number(active) || 0;
    const dots = [1, 2, 3].map(n => `<span class="rc ${act === n ? 'on' : (act > n ? 'dn' : 'off')}">0${n}</span>`).join('');
    const html = wrap(1080, 280,
      `<div class="tr"><div class="fl" style="width:${pct}%"></div></div><div class="row"><div class="p glass"><span class="d"></span><span class="c mono">${code}</span><span class="s">·</span><span class="t">${title}</span></div>${act > 0 ? `<div class="ri glass mono">${dots}</div>` : ''}</div>`,
      `.tr{position:absolute;left:60px;right:60px;top:112px;height:4px;background:rgba(255,255,255,0.18);border-radius:4px;overflow:hidden;}.fl{height:100%;background:linear-gradient(90deg,#FFB830,#FDE047);}.row{position:absolute;left:60px;right:60px;top:134px;display:flex;justify-content:space-between;align-items:center;}.p{display:inline-flex;align-items:center;gap:12px;padding:12px 22px;border-radius:14px;background:rgba(11,15,23,0.82);}.d{width:11px;height:11px;border-radius:50%;background:#FFB830;box-shadow:0 0 12px #FFB830;}.c{font-size:23px;font-weight:700;color:#FFB830;}.s{color:rgba(255,255,255,0.35);font-size:24px;}.t{font-size:25px;font-weight:700;color:#F5F7FA;}.ri{display:inline-flex;gap:8px;padding:9px 14px;border-radius:12px;background:rgba(11,15,23,0.82);}.rc{font-size:20px;font-weight:700;padding:4px 10px;border-radius:8px;}.on{background:#34D399;color:#062016;}.dn{background:rgba(52,211,153,0.22);color:#6EE7B7;}.off{color:rgba(255,255,255,0.36);}`
    );
    renderOne(browser, 1080, 280, html, out);
  } else if (mode === 'card') {
    const [kicker = 'KEY INSIGHT', text = '核心单行主句', colorKey = 'amber', badge = ''] = args;
    const ac = ACCENTS[colorKey] || colorKey;
    const html = wrap(960, 180,
      `<div class="w"><div class="c glass"><div class="b" style="background:${ac};box-shadow:0 0 16px ${ac};"></div><div class="tx"><div class="k mono" style="color:${ac};">${kicker}</div><div class="m">${text}</div></div>${badge ? `<div class="bg mono" style="color:${ac};border-color:${ac};">${badge}</div>` : ''}</div></div>`,
      `.w{width:960px;height:180px;display:flex;align-items:center;justify-content:center;padding:12px;}.c{display:inline-flex;align-items:center;gap:20px;padding:18px 28px 18px 22px;border-radius:20px;max-width:930px;}.b{width:7px;height:72px;border-radius:6px;flex-shrink:0;}.tx{display:flex;flex-direction:column;gap:5px;}.k{font-size:20px;font-weight:700;letter-spacing:0.09em;white-space:nowrap;}.m{font-size:40px;font-weight:900;color:#F5F7FA;white-space:nowrap;}.bg{padding:8px 15px;border-radius:10px;border:1.5px solid;font-size:21px;font-weight:700;white-space:nowrap;}`
    );
    renderOne(browser, 960, 180, html, out);
  } else if (mode === 'pipe') {
    const stage = Number(args[0] || 5);
    const steps = args.slice(1, 5);
    while (steps.length < 4) steps.push(`步骤${steps.length + 1}`);
    const done = stage >= 5;
    const items = steps.map((lbl, i) => `<div class="nd ${stage >= i + 1 ? 'on' : 'off'} ${stage === i + 1 ? 'cur' : ''} ${done ? 'dn' : ''}"><span class="nm mono">${done ? '✓' : '0' + (i + 1)}</span><span class="lb">${lbl}</span></div>${i < 3 ? `<div class="ar ${stage > i + 1 ? 'aon' : ''}">→</div>` : ''}`).join('');
    const html = wrap(980, 210,
      `<div class="w"><div class="bx glass"><div class="hd mono"><span>WORKFLOW PIPELINE</span><span style="color:${done ? '#34D399' : '#FFB830'}">${done ? '✓ 全部完成' : 'IN PROGRESS...'}</span></div><div class="rw">${items}</div></div></div>`,
      `.w{width:980px;height:210px;display:flex;align-items:center;justify-content:center;padding:12px;}.bx{width:930px;padding:16px 22px 18px;border-radius:20px;}.hd{display:flex;justify-content:space-between;font-size:19px;font-weight:700;color:rgba(255,255,255,0.52);margin-bottom:12px;}.rw{display:flex;align-items:center;gap:8px;}.nd{flex:1;display:flex;flex-direction:column;align-items:center;gap:4px;padding:12px 6px;border-radius:12px;border:1.5px solid rgba(255,255,255,0.1);}.off{opacity:0.28;}.on{border-color:rgba(255,184,48,0.6);background:rgba(255,184,48,0.12);}.cur{border-color:#FFB830;background:rgba(255,184,48,0.22);}.dn{border-color:rgba(52,211,153,0.75);background:rgba(52,211,153,0.15);}.nm{font-size:18px;font-weight:700;color:#FFB830;}.dn .nm{color:#34D399;}.lb{font-size:30px;font-weight:900;color:#F5F7FA;white-space:nowrap;}.ar{font-size:26px;font-weight:900;color:rgba(255,255,255,0.2);}.aon{color:#FFB830;}`
    );
    renderOne(browser, 980, 210, html, out);
  } else if (mode === 'censor') {
    const txt = args[0] || '哔—— 警示提示';
    const html = wrap(880, 160,
      `<div class="w"><div class="st"><span class="ic">⚠</span><span class="tx">${txt}</span></div></div>`,
      `.w{width:880px;height:160px;display:flex;align-items:center;justify-content:center;}.st{transform:rotate(-2.5deg);display:inline-flex;align-items:center;gap:16px;padding:16px 34px;border-radius:16px;background:rgba(28,10,14,0.94);border:3px solid #FF5C5C;box-shadow:0 16px 38px rgba(255,92,92,0.38);}.ic{font-size:38px;color:#FFB830;}.tx{font-size:38px;font-weight:900;color:#FF7B7B;white-space:nowrap;}`
    );
    renderOne(browser, 880, 160, html, out);
  } else if (mode === 'slate') {
    const [num = '01', title = '核心原则', sub = '一句可执行解释', iconKey = 'search'] = args;
    const color = iconKey === 'search' ? '#34D399' : (iconKey === 'target' ? '#FF5C5C' : '#FFB830');
    const html = wrap(1080, 1920,
      `<div class="bg"><div class="cd glass"><div class="wm mono" style="color:${color}">${num}</div><div class="tg mono" style="color:${color};border-color:${color}88">RULE ${num}</div><div>${ICONS[iconKey] || ICONS.search}</div><div class="tt">${title}</div><div class="sb">${sub}</div></div></div>`,
      `.bg{width:1080px;height:1920px;background:rgba(8,12,20,0.88);display:flex;align-items:center;justify-content:center;padding-bottom:140px;}.cd{position:relative;width:900px;padding:68px 54px;border-radius:32px;overflow:hidden;display:flex;flex-direction:column;align-items:center;text-align:center;gap:28px;background:rgba(12,17,27,0.95);}.wm{position:absolute;right:26px;top:-26px;font-size:260px;font-weight:900;opacity:0.08;}.tg{padding:10px 24px;border-radius:999px;border:1.5px solid;font-size:25px;font-weight:700;letter-spacing:0.12em;}.tt{font-size:72px;font-weight:900;color:#F8FAFC;}.sb{font-size:34px;color:rgba(241,245,249,0.76);}`
    );
    renderOne(browser, 1080, 1920, html, out);
  } else if (mode === 'compare') {
    const [lName, l1, l2, rName, r1, r2, stamp = ''] = args;
    const sp = (s) => (s || '|').split('|');
    const [la, lb] = sp(l1), [lc, ld] = sp(l2), [ra, rb] = sp(r1), [rc, rd] = sp(r2);
    const html = wrap(1080, 1920,
      `<div class="bg"><div class="gd"></div><div class="in"><div class="cols"><div class="cl c1"><div class="nm">${lName}</div><div class="bl"><div class="n1 mono">${la}</div><div class="d1">${lb}</div></div><div class="bl"><div class="n1 mono">${lc}</div><div class="d1">${ld}</div></div></div><div class="cl c2"><div class="nm2">${rName}</div><div class="bl"><div class="n2 mono">${ra}</div><div class="d2">${rb}</div></div><div class="bl"><div class="n2 mono">${rc}</div><div class="d2">${rd}</div></div></div></div>${stamp ? `<div class="sw"><div class="sp">${stamp}</div></div>` : ''}</div></div>`,
      `.bg{width:1080px;height:1920px;position:relative;background:radial-gradient(circle at 50% 44%,rgba(18,26,42,0.92),rgba(7,10,16,0.96));display:flex;align-items:center;justify-content:center;padding-bottom:150px;}.gd{position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,0.07) 1.5px,transparent 1.5px);background-size:32px 32px;}.in{position:relative;width:940px;display:flex;flex-direction:column;gap:34px;}.cols{display:flex;gap:26px;}.cl{flex:1;border-radius:26px;padding:38px 30px;display:flex;flex-direction:column;gap:28px;}.c1{background:rgba(15,20,30,0.86);border:1.5px solid rgba(255,255,255,0.12);}.c2{background:linear-gradient(160deg,rgba(22,34,54,0.96),rgba(11,18,28,0.96));border:2px solid #FFB830;box-shadow:0 24px 60px rgba(255,184,48,0.2);}.nm{font-size:38px;font-weight:900;color:rgba(255,255,255,0.68);}.nm2{font-size:38px;font-weight:900;color:#F5F7FA;}.bl{padding-top:18px;border-top:1px solid rgba(255,255,255,0.1);}.n1{font-size:64px;font-weight:900;color:rgba(255,255,255,0.48);}.d1{font-size:26px;color:rgba(255,255,255,0.45);margin-top:8px;}.n2{font-size:72px;font-weight:900;color:#FFB830;}.d2{font-size:27px;font-weight:700;color:#E2E8F0;margin-top:8px;}.sw{display:flex;justify-content:center;}.sp{transform:rotate(-2.5deg);padding:22px 54px;border-radius:18px;background:rgba(36,12,16,0.95);border:3.5px solid #FF5C5C;color:#FF6B6B;font-size:64px;font-weight:900;}`
    );
    renderOne(browser, 1080, 1920, html, out);
  } else if (mode === 'summary') {
    const [eyebrow, i1, i2, i3, motto = '把时间，还给核心主线。'] = args;
    const rows = [i1, i2, i3].filter(Boolean).map((it, idx) => {
      const [t, s = ''] = it.split('|');
      return `<div class="rw glass"><div class="num mono">0${idx + 1}</div><div><div class="t">${t}</div><div class="s">${s}</div></div></div>`;
    }).join('');
    const html = wrap(1080, 1920,
      `<div class="bg"><div class="gd"></div><div class="in"><div class="ey mono">${eyebrow}</div><div class="ls">${rows}</div><div class="mt serif">${motto}</div></div></div>`,
      `.bg{width:1080px;height:1920px;position:relative;background:radial-gradient(circle at 50% 35%,rgba(16,24,38,0.92),rgba(7,10,16,0.97));display:flex;align-items:center;justify-content:center;padding-bottom:120px;}.gd{position:absolute;inset:0;background-image:radial-gradient(rgba(255,255,255,0.07) 1.5px,transparent 1.5px);background-size:32px 32px;}.in{position:relative;width:920px;display:flex;flex-direction:column;gap:36px;}.ey{text-align:center;font-size:25px;font-weight:700;color:#FFB830;letter-spacing:0.12em;}.ls{display:flex;flex-direction:column;gap:22px;}.rw{display:flex;align-items:center;gap:28px;padding:30px 34px;border-radius:22px;border-left:6px solid #34D399;}.num{font-size:52px;font-weight:900;color:#34D399;}.t{font-size:44px;font-weight:900;color:#F8FAFC;}.s{font-size:27px;color:rgba(226,232,240,0.74);margin-top:6px;}.mt{text-align:center;font-size:54px;font-weight:700;color:#FFE082;margin-top:14px;}`
    );
    renderOne(browser, 1080, 1920, html, out);
  } else if (mode === 'cover') {
    const [photo, l1 = '主标第一行', l2 = '主标第二行', kicker = '深度复盘', cmd = '$ run --clean', sub = '底部核心卖点一句话', badge = '03 RULES'] = args;
    const ext = path.extname(photo).toLowerCase() === '.png' ? 'png' : 'jpeg';
    const b64 = `data:image/${ext};base64,` + fs.readFileSync(photo).toString('base64');
    const specs = [
      ['封面_9x16.png', 1080, 1920],
      ['封面_3x4.png',  1242, 1656],
      ['封面_16x9.png', 1920, 1080],
      ['封面_4x3.png',  1600, 1200]
    ];
    fs.mkdirSync(out, { recursive: true });
    for (const [name, w, h] of specs) {
      renderOne(browser, w, h, buildCoverHtml(w, h, b64, l1, l2, kicker, cmd, sub, badge), path.join(out, name));
      console.log(`Cover exported: ${path.join(out, name)} (${w}x${h})`);
    }
    return;
  } else {
    throw new Error('未知模式: ' + mode);
  }
  console.log('Exported:', out);
}

main();
