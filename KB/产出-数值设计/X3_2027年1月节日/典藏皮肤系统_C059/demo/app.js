(() => {
  'use strict';

  // ===== 典藏系列数据（3 期均为现役拥有真实「私密」品级立绘的英雄，款数 N 可配） =====
  const SERIES_DATA = [
    {
      id: 'elina_s1',
      season: '第 1 期 · 星穹主题',
      heroName: '艾琳娜',
      seriesName: '星穹晚宴',
      portrait: 'assets/x3ui/portrait_elina.png',
      hasSupremeCompare: true,
      supremeSkin: {
        name: '月神阿尔忒弥斯 · 艾琳娜 · 至尊',
        shortName: '月神阿尔忒弥斯',
        art: 'assets/x3ui/hero_elina_supreme.png',
        card: 'assets/x3ui/card_elina_supreme.png',
        frame: 'assets/x3ui/skin_card_frame_supreme.png',
        titleImg: 'assets/x3ui/title_supreme.png',
        badgeIcon: 'assets/x3ui/sup_icon_skin_elina.png',
        sub: '艾琳娜 ｜ 集齐 3 件套装解锁至尊形态'
      },
      legendSkin: {
        name: '月下猎手 · 艾琳娜',
        shortName: '月下猎手',
        art: 'assets/x3ui/hero_elina_legend.png',
        card: 'assets/x3ui/card_elina_legend.png',
        titleImg: 'assets/x3ui/title_legend.png',
        sub: '艾琳娜 ｜ 传说品级皮肤'
      },
      privateSkin: {
        name: '星穹密语',
        fullName: '星穹密语 · 艾琳娜',
        art: 'assets/x3ui/hero_elina_private.png',
        card: 'assets/x3ui/card_elina_private.png',
        titleImg: 'assets/x3ui/title_private.png',
        camera: '近景私密 · 独立动作与镜头',
        poses: ['轻拢长发', '回眸凝视'],
        desc: '集齐本系列全部 4 款典藏皮肤后免费解锁，含独立私密演出与全部串联互动。'
      },
      variants: [
        {
          id: 'v1', name: '绯红序曲', c1: '#cf3c5a', c2: '#f3c677', glow: 'rgba(218, 66, 98, 0.30)',
          camera: '正面全身 · 仪态定格', poses: ['提裙致意', '轻抚发冠'],
          poseCfg: [
            { head: -7, lArm: 'M165 152 Q122 204 134 276', rArm: 'M255 152 Q284 202 252 246', cape: -12, tilt: -2 },
            { head: 6, lArm: 'M165 152 Q132 112 162 82', rArm: 'M255 152 Q290 212 270 272', cape: 8, tilt: 2 }
          ]
        },
        {
          id: 'v2', name: '冰蓝圆舞', c1: '#3d8fd6', c2: '#cbe8ff', glow: 'rgba(72, 162, 240, 0.30)',
          camera: '侧面中景 · 邀舞步态', poses: ['伸手邀舞', '双臂舒展'],
          poseCfg: [
            { head: 9, lArm: 'M165 152 Q112 184 74 156', rArm: 'M255 152 Q294 218 262 260', cape: 16, tilt: 3 },
            { head: -5, lArm: 'M165 152 Q114 152 68 124', rArm: 'M255 152 Q304 156 346 126', cape: -14, tilt: -1 }
          ]
        },
        {
          id: 'v3', name: '翡翠夜曲', c1: '#239a76', c2: '#edd07c', glow: 'rgba(42, 178, 134, 0.28)',
          camera: '近景微仰 · 倚栏回眸', poses: ['倚栏回望', '指尖轻点'],
          poseCfg: [
            { head: 11, lArm: 'M165 152 Q128 206 94 204', rArm: 'M255 152 Q286 168 256 122', cape: 10, tilt: 4 },
            { head: -8, lArm: 'M165 152 Q126 160 104 128', rArm: 'M255 152 Q296 196 330 198', cape: -8, tilt: -3 }
          ]
        },
        {
          id: 'v4', name: '鎏金终章', c1: '#d89b32', c2: '#fff0ba', glow: 'rgba(235, 178, 66, 0.32)',
          camera: '运镜定格 · 旋舞谢幕', poses: ['旋舞谢幕', '举臂星礼'],
          poseCfg: [
            { head: -10, lArm: 'M165 152 Q122 104 134 58', rArm: 'M255 152 Q302 186 344 150', cape: -22, tilt: -4 },
            { head: 4, lArm: 'M165 152 Q142 96 184 54', rArm: 'M255 152 Q278 96 236 54', cape: 14, tilt: 0 }
          ]
        }
      ],
      ownedIds: [],
      equippedKey: null, // null | v1..v4 | private | legend
      privateClaimed: false
    },
    {
      id: 'celeste_s2',
      season: '第 2 期 · 极光主题',
      heroName: '星璃',
      seriesName: '极光礼赞',
      portrait: 'assets/x3ui/portrait_celeste.png',
      hasSupremeCompare: false,
      privateSkin: {
        name: '极光密语',
        fullName: '极光密语 · 星璃',
        art: 'assets/x3ui/hero_celeste_private.png',
        card: 'assets/x3ui/card_celeste_private.png',
        titleImg: 'assets/x3ui/title_private.png',
        camera: '近景私密 · 独立动作与镜头',
        poses: ['倚窗轻叹', '执杯回眸'],
        desc: '集齐本系列全部 4 款典藏皮肤后免费解锁独立私密皮肤。'
      },
      variants: [
        {
          id: 'c1', name: '霜雪华尔兹', c1: '#68a6e8', c2: '#f3f8ff', glow: 'rgba(116, 178, 245, 0.30)',
          camera: '正面全身 · 霜光定格', poses: ['提裙行礼', '轻拂披肩'],
          poseCfg: [
            { head: -6, lArm: 'M165 152 Q126 206 138 274', rArm: 'M255 152 Q284 202 252 246', cape: -10, tilt: -2 },
            { head: 7, lArm: 'M165 152 Q132 114 162 84', rArm: 'M255 152 Q290 212 270 272', cape: 10, tilt: 2 }
          ]
        },
        {
          id: 'c2', name: '星紫夜幕', c1: '#7e48d8', c2: '#e4b8ff', glow: 'rgba(148, 92, 236, 0.32)',
          camera: '侧面中景 · 凝望星穹', poses: ['伸手接星', '侧身回望'],
          poseCfg: [
            { head: 8, lArm: 'M165 152 Q112 184 74 156', rArm: 'M255 152 Q294 218 262 260', cape: 14, tilt: 3 },
            { head: -5, lArm: 'M165 152 Q114 152 68 124', rArm: 'M255 152 Q304 156 346 126', cape: -12, tilt: -1 }
          ]
        },
        {
          id: 'c3', name: '蔷薇晚礼', c1: '#c44272', c2: '#ffd4e2', glow: 'rgba(216, 86, 134, 0.30)',
          camera: '近景特写 · 玫瑰轻嗅', poses: ['托腮微笑', '抬眸致意'],
          poseCfg: [
            { head: 10, lArm: 'M165 152 Q128 206 94 204', rArm: 'M255 152 Q286 168 256 122', cape: 10, tilt: 4 },
            { head: -7, lArm: 'M165 152 Q126 160 104 128', rArm: 'M255 152 Q296 196 330 198', cape: -8, tilt: -2 }
          ]
        },
        {
          id: 'c4', name: '晨曦金冕', c1: '#d99e36', c2: '#fff2c2', glow: 'rgba(235, 182, 74, 0.32)',
          camera: '运镜定格 · 华彩落幕', poses: ['举臂定格', '旋裙谢幕'],
          poseCfg: [
            { head: -9, lArm: 'M165 152 Q122 104 134 58', rArm: 'M255 152 Q302 186 344 150', cape: -20, tilt: -3 },
            { head: 5, lArm: 'M165 152 Q142 96 184 54', rArm: 'M255 152 Q278 96 236 54', cape: 14, tilt: 0 }
          ]
        }
      ],
      ownedIds: ['c1'],
      equippedKey: 'c1',
      privateClaimed: false
    },
    {
      id: 'nightrose_s3',
      season: '第 3 期 · 鎏金主题',
      heroName: '夜玫瑰',
      seriesName: '鎏金夜曲',
      portrait: 'assets/x3ui/portrait_nightrose.png',
      hasSupremeCompare: false,
      privateSkin: {
        name: '鎏金密语',
        fullName: '鎏金密语 · 夜玫瑰',
        art: 'assets/x3ui/hero_nightrose_private.png',
        card: 'assets/x3ui/card_nightrose_private.png',
        titleImg: 'assets/x3ui/title_private.png',
        camera: '近景私密 · 独立动作与镜头',
        poses: ['执扇微掩', '浅笑低语'],
        desc: '集齐本系列全部 3 款典藏皮肤后免费解锁独立私密皮肤。'
      },
      variants: [
        {
          id: 'n1', name: '墨翠云锦', c1: '#1c7c66', c2: '#e8c474', glow: 'rgba(38, 152, 124, 0.30)',
          camera: '正面全身 · 执扇而立', poses: ['执扇侧立', '拂袖回眸'],
          poseCfg: [
            { head: -7, lArm: 'M165 152 Q122 204 134 276', rArm: 'M255 152 Q284 202 252 246', cape: -12, tilt: -2 },
            { head: 6, lArm: 'M165 152 Q132 112 162 82', rArm: 'M255 152 Q290 212 270 272', cape: 8, tilt: 2 }
          ]
        },
        {
          id: 'n2', name: '朱砂锦绣', c1: '#b82e38', c2: '#f4ce78', glow: 'rgba(198, 56, 68, 0.30)',
          camera: '侧面中景 · 步摇微曳', poses: ['凭栏小憩', '抬手挽袖'],
          poseCfg: [
            { head: 9, lArm: 'M165 152 Q112 184 74 156', rArm: 'M255 152 Q294 218 262 260', cape: 16, tilt: 3 },
            { head: -5, lArm: 'M165 152 Q114 152 68 124', rArm: 'M255 152 Q304 156 346 126', cape: -14, tilt: -1 }
          ]
        },
        {
          id: 'n3', name: '曜金流霞', c1: '#c68a28', c2: '#fff0be', glow: 'rgba(222, 162, 54, 0.32)',
          camera: '运镜定格 · 华服转身', poses: ['华服转身', '举杯相邀'],
          poseCfg: [
            { head: -10, lArm: 'M165 152 Q122 104 134 58', rArm: 'M255 152 Q302 186 344 150', cape: -22, tilt: -4 },
            { head: 4, lArm: 'M165 152 Q142 96 184 54', rArm: 'M255 152 Q278 96 236 54', cape: 14, tilt: 0 }
          ]
        }
      ],
      ownedIds: ['n1', 'n2', 'n3'],
      equippedKey: 'n1',
      privateClaimed: true
    }
  ];

  // ===== 全局运行态 =====
  const state = {
    seriesIdx: 0,
    selectedKey: 'v1', // variant id | 'private' | 'supreme_pair'
    supremeSubTab: 'supreme', // 'legend' | 'supreme'（单卡原生双胶囊态）
    closeup: false,
    altPose: 0,
    listMode: 'series', // 'series' | 'flat'
    synergyMode: 'club', // 'club' | 'action'
    stardust: 0,
    overviewOpen: false,
    clubOpen: false,
    clubPayload: null,
    modalType: null, // null | 'progress' | 'supreme' | 'select' | 'duplicate'
    modalPayload: null
  };

  let toastTimer = null;

  const $ = (id) => document.getElementById(id);

  function curSeries() {
    return SERIES_DATA[state.seriesIdx];
  }

  function isVariantKey(series, key) {
    return series.variants.some((v) => v.id === key);
  }

  function getVariant(series, key) {
    return series.variants.find((v) => v.id === key) || series.variants[0];
  }

  // 统一串联档位公式：倒数 3 档 (N-2 / N-1 / N)，4 款→2/3/4，3 款→1/2/3
  function getSynergyTiers(series) {
    const n = series.variants.length;
    const t1 = Math.max(1, n - 2);
    const t2 = Math.max(2, n - 1);
    const t3 = n;
    if (state.synergyMode === 'club') {
      return [
        { need: t1, key: 'drink', label: '共饮', full: '共饮互动', icon: 'assets/x3ui/interact_drink.png', desc: '已拥有全部款式通用' },
        { need: t2, key: 'whisper', label: '耳语', full: '耳语互动', icon: 'assets/x3ui/interact_whisper.png', desc: '已拥有全部款式通用' },
        { need: t3, key: 'intimate', label: '亲昵', full: '亲昵互动', icon: 'assets/x3ui/interact_intimate.png', desc: '含集齐私密皮肤解锁' }
      ];
    }
    return [
      { need: t1, key: 'act', label: '专属动作', full: '专属动作', icon: null, desc: '已拥有全部款式通用' },
      { need: t2, key: 'view', label: '近景视角', full: '第一人称近景', icon: null, desc: '已拥有全部款式通用' },
      { need: t3, key: 'intro', label: '入场演出', full: '专属入场演出', icon: null, desc: '含集齐私密皮肤解锁' }
    ];
  }

  function showToast(msg) {
    const el = $('gameToast');
    el.textContent = msg;
    el.classList.add('show');
    if (toastTimer) clearTimeout(toastTimer);
    toastTimer = setTimeout(() => el.classList.remove('show'), 2600);
  }

  // ===== 新系统「典藏」星曜雕花卡框（对标至尊 271x340 雕花框份量，不再套传说框 bg2） =====
  function renderCollectCardFrameSVG(uid) {
    return `
      <svg class="card-frame-overlay" viewBox="0 0 271 340" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
        <defs>
          <linearGradient id="cfGold_${uid}" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stop-color="#fff4cc"/>
            <stop offset="35%" stop-color="#e9b957"/>
            <stop offset="68%" stop-color="#b477e8"/>
            <stop offset="100%" stop-color="#f6d179"/>
          </linearGradient>
          <linearGradient id="cfGem_${uid}" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="#f3d8ff"/>
            <stop offset="55%" stop-color="#8b42d6"/>
            <stop offset="100%" stop-color="#351366"/>
          </linearGradient>
        </defs>
        <!-- 外双层鎏金星曜边框 -->
        <rect x="4" y="4" width="263" height="332" rx="12" stroke="url(#cfGold_${uid})" stroke-width="5.5"/>
        <rect x="11" y="11" width="249" height="318" rx="8" stroke="rgba(255,232,172,0.58)" stroke-width="1.6"/>
        <!-- 四角鎏金卷草 + 星曜紫晶 -->
        <g stroke="url(#cfGold_${uid})" stroke-width="3" fill="url(#cfGem_${uid})">
          <path d="M8 46 Q8 8 46 8 L36 22 Q22 22 22 36 Z"/>
          <path d="M263 46 Q263 8 225 8 L235 22 Q249 22 249 36 Z"/>
          <path d="M8 294 Q8 332 46 332 L36 318 Q22 318 22 304 Z"/>
          <path d="M263 294 Q263 332 225 332 L235 318 Q249 318 249 304 Z"/>
        </g>
        <!-- 顶部中央星芒冠饰 -->
        <path d="M135.5 2 L144 13 L156 15 L144 18 L135.5 28 L127 18 L115 15 L127 13 Z" fill="url(#cfGold_${uid})" stroke="#3b1668" stroke-width="1.2"/>
        <circle cx="135.5" cy="15" r="3.5" fill="#f3d8ff"/>
        <!-- 左右中点菱形铆钉 -->
        <path d="M5 170 L12 162 L19 170 L12 178 Z" fill="url(#cfGem_${uid})" stroke="#ffeab2" stroke-width="1.5"/>
        <path d="M266 170 L259 162 L252 170 L259 178 Z" fill="url(#cfGem_${uid})" stroke="#ffeab2" stroke-width="1.5"/>
      </svg>`;
  }

  // ===== 新系统「典藏」卡底品级铭牌 SVG（对标至尊 198x72 规格，星曜靛紫+鎏金双冠） =====
  function renderCollectTitleSVG(uid) {
    return `
      <svg viewBox="0 0 198 72" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
        <defs>
          <linearGradient id="ctBg_${uid}" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stop-color="#28124c"/>
            <stop offset="50%" stop-color="#5d28a3"/>
            <stop offset="100%" stop-color="#1e0d3a"/>
          </linearGradient>
          <linearGradient id="ctGold_${uid}" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="#fff6d4"/>
            <stop offset="50%" stop-color="#e8b652"/>
            <stop offset="100%" stop-color="#8b5514"/>
          </linearGradient>
        </defs>
        <path d="M22 36 L40 12 H158 L176 36 L158 60 H40 Z" fill="url(#ctBg_${uid})" stroke="url(#ctGold_${uid})" stroke-width="4"/>
        <path d="M33 36 L47 19 H151 L165 36 L151 53 H47 Z" fill="none" stroke="rgba(255,235,176,0.52)" stroke-width="1.4"/>
        <path d="M99 3 L107 13 L99 21 L91 13 Z" fill="url(#ctGold_${uid})"/>
        <path d="M99 51 L107 59 L99 69 L91 59 Z" fill="url(#ctGold_${uid})"/>
        <path d="M7 36 L22 24 L31 36 L22 48 Z" fill="url(#ctGold_${uid})"/>
        <path d="M191 36 L176 24 L167 36 L176 48 Z" fill="url(#ctGold_${uid})"/>
        <circle cx="22" cy="36" r="4.2" fill="#e1bdff"/>
        <circle cx="176" cy="36" r="4.2" fill="#e1bdff"/>
      </svg>`;
  }

  // ===== 同主题舞台礼服人偶 SVG（清晰演示同主题 4 款配色、双姿势与镜头差） =====
  function renderDollSVG(variant, altPose, compact) {
    const p = variant.poseCfg[altPose ? 1 : 0];
    const uid = `${variant.id}_${altPose ? 1 : 0}_${compact ? 'c' : 'f'}`;
    return `
      <svg class="${compact ? 'card-art' : 'doll-svg'}" viewBox="0 0 420 560" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="${variant.name} 舞台姿势示意">
        <defs>
          <radialGradient id="halo_${uid}" cx="50%" cy="38%" r="48%">
            <stop offset="0%" stop-color="${variant.c1}" stop-opacity="0.48"/>
            <stop offset="55%" stop-color="${variant.c2}" stop-opacity="0.16"/>
            <stop offset="100%" stop-color="#0b0d17" stop-opacity="0"/>
          </radialGradient>
          <linearGradient id="gown_${uid}" x1="0" y1="0" x2="1" y2="1">
            <stop offset="0%" stop-color="${variant.c2}"/>
            <stop offset="28%" stop-color="${variant.c1}"/>
            <stop offset="72%" stop-color="${variant.c1}"/>
            <stop offset="100%" stop-color="#191326"/>
          </linearGradient>
          <linearGradient id="cape_${uid}" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="${variant.c2}" stop-opacity="0.72"/>
            <stop offset="100%" stop-color="${variant.c1}" stop-opacity="0.14"/>
          </linearGradient>
          <linearGradient id="gold_${uid}" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="#fff4d0"/>
            <stop offset="50%" stop-color="#ebb95a"/>
            <stop offset="100%" stop-color="#9e6b1e"/>
          </linearGradient>
        </defs>

        <circle cx="210" cy="235" r="185" fill="url(#halo_${uid})"/>
        <g stroke="url(#gold_${uid})" fill="none" opacity="0.52">
          <path d="M62 500 V200 A148 148 0 0 1 358 200 V500" stroke-width="2.2"/>
          <path d="M74 500 V204 A136 136 0 0 1 346 204 V500" stroke-width="1" stroke-dasharray="5 5"/>
          <ellipse cx="210" cy="512" rx="160" ry="22" stroke-width="2"/>
          <ellipse cx="210" cy="512" rx="124" ry="13" stroke-width="1.2"/>
          <path d="M210 18 L216 36 L234 42 L216 48 L210 66 L204 48 L186 42 L204 36 Z" fill="url(#gold_${uid})" stroke="none"/>
        </g>

        <g transform="rotate(${p.tilt} 210 380)">
          <path d="M168 158 Q${108 + p.cape} 278 ${72 + p.cape} 436 Q152 460 210 434 Q268 460 ${348 + p.cape} 436 Q${312 + p.cape} 278 252 158 Z"
                fill="url(#cape_${uid})" stroke="${variant.c2}" stroke-opacity="0.5" stroke-width="1.2"/>
          <path d="M180 96 Q146 154 134 226 Q172 266 210 250 Q254 266 286 220 Q268 146 240 96 Z" fill="#2c243d"/>
          <g fill="none" stroke="#f5d9c6" stroke-width="14" stroke-linecap="round" stroke-linejoin="round">
            <path d="${p.lArm}"/>
            <path d="${p.rArm}"/>
          </g>
          <g fill="none" stroke="${variant.c2}" stroke-width="3.5" stroke-linecap="round" opacity="0.8">
            <path d="${p.lArm}" stroke-dasharray="1 24"/>
            <path d="${p.rArm}" stroke-dasharray="1 24"/>
          </g>
          <path d="M198 116 V142 L166 156 L176 196 H244 L254 156 L222 142 V116 Z" fill="#f7decb"/>
          <path d="M186 150 Q210 166 234 150" fill="none" stroke="url(#gold_${uid})" stroke-width="2.5"/>
          <path d="M210 160 L216 170 L210 180 L204 170 Z" fill="${variant.c2}" stroke="#fff6d4" stroke-width="1.2"/>
          <g transform="rotate(${p.head} 210 124)">
            <ellipse cx="210" cy="96" rx="26" ry="33" fill="#fae1ce"/>
            <path d="M182 110 Q168 58 208 52 Q254 48 240 112 L226 76 Q210 95 182 93 Z" fill="#3a2c4f"/>
            <path d="M193 93 Q199 90 205 93 M215 93 Q221 90 227 93" fill="none" stroke="#4d2c3d" stroke-width="1.5" stroke-linecap="round"/>
            <ellipse cx="199" cy="99" rx="4.2" ry="2.6" fill="#462b3d"/>
            <ellipse cx="221" cy="99" rx="4.2" ry="2.6" fill="#462b3d"/>
            <circle cx="200.5" cy="98" r="1.2" fill="#fff"/>
            <circle cx="222.5" cy="98" r="1.2" fill="#fff"/>
            <path d="M204 113 Q210 117 216 113" fill="none" stroke="#c05c6c" stroke-width="2.2" stroke-linecap="round"/>
            <path d="M186 68 L194 46 L204 60 L210 40 L216 60 L226 46 L234 68 Z" fill="url(#gold_${uid})"/>
            <circle cx="210" cy="54" r="4" fill="${variant.c2}"/>
            <circle cx="183" cy="107" r="3.5" fill="#ffe5a3"/>
            <circle cx="237" cy="107" r="3.5" fill="#ffe5a3"/>
          </g>
          <path d="M168 156 L210 176 L252 156 L234 242 Q272 308 310 406 L348 494 Q210 542 72 494 L110 406 Q148 308 186 242 Z"
                fill="url(#gown_${uid})" stroke="url(#gold_${uid})" stroke-width="2"/>
          <g fill="none" stroke="url(#gold_${uid})" stroke-width="1.8" opacity="0.82">
            <path d="M178 176 L232 242 H188 L242 176"/>
            <path d="M188 242 Q194 374 110 502"/>
            <path d="M232 242 Q226 374 310 502"/>
            <path d="M210 242 V516" opacity="0.55"/>
            <path d="M184 238 Q210 250 236 238" stroke-width="2.5"/>
          </g>
          <path d="M210 226 L221 242 L210 258 L199 242 Z" fill="${variant.c2}" stroke="url(#gold_${uid})" stroke-width="2"/>
        </g>
      </svg>`;
  }

  // ===== 主渲染入口 =====
  function render() {
    const series = curSeries();
    const total = series.variants.length;
    const ownedCount = series.ownedIds.length;
    const allOwned = ownedCount >= total;
    const key = state.selectedKey;
    const isSupremeView = key === 'supreme_pair' && series.hasSupremeCompare && state.supremeSubTab === 'supreme';
    const isLegendView = key === 'supreme_pair' && series.hasSupremeCompare && state.supremeSubTab === 'legend';

    // 顶栏保持原生「英雄信息」 + 星尘余额
    $('stardustCount').textContent = String(state.stardust);
    $('ovStardustCount').textContent = String(state.stardust);
    $('stageModeTag').textContent =
      `列表：${state.listMode === 'series' ? '系列卡' : '平铺'} ｜ 串联：${state.synergyMode === 'club' ? '三层互动' : '动作视角'}`;

    // 背景气氛光
    let glow = 'rgba(162, 114, 240, 0.28)';
    if (isVariantKey(series, key)) {
      glow = getVariant(series, key).glow;
    } else if (isSupremeView) {
      glow = 'rgba(182, 46, 72, 0.28)';
    } else if (key === 'private') {
      glow = 'rgba(196, 102, 232, 0.34)';
    } else if (isLegendView) {
      glow = 'rgba(58, 134, 198, 0.24)';
    }
    $('stageBg').style.setProperty('--stage-glow', glow);

    // 1. 顶部居中原生品级大字 + 暖金渐变大皮肤名 + 舞台主角
    const badgeEl = $('skinHeaderBadge');
    const figWrap = $('heroFigureWrap');
    figWrap.classList.toggle('closeup', state.closeup);

    if (isVariantKey(series, key)) {
      const v = getVariant(series, key);
      const skinDisplayName = `${series.seriesName} · ${v.name}`;
      const camLabel = state.closeup ? '近景特写' : v.camera;
      badgeEl.innerHTML = `
        <div class="native-tier-word tier-collect">典藏</div>
        <div class="native-skin-name" data-text="${skinDisplayName}">${skinDisplayName}</div>
        <div class="skin-sub-pill">${series.heroName} ｜ ${camLabel} · ${v.poses[state.altPose]}</div>
      `;
      figWrap.innerHTML = renderDollSVG(v, state.altPose, false);
      $('poseControls').style.display = 'flex';
      $('btnSwitchPose').style.display = 'inline-flex';
      $('stageCaption').textContent = `玩家视角 · 英雄信息（${series.heroName} 典藏示意）`;
    } else if (key === 'private') {
      const ps = series.privateSkin;
      const unlocked = series.privateClaimed;
      const equipped = series.equippedKey === 'private';
      const statusTag = equipped ? '穿戴中' : unlocked ? '已解锁' : allOwned ? '已集齐 · 待领取' : `集齐 ${total} 款解锁`;
      const camLabel = state.closeup ? '近景特写' : ps.camera;
      badgeEl.innerHTML = `
        <div class="native-tier-word tier-private">私密</div>
        <div class="native-skin-name" data-text="${ps.fullName}">${ps.fullName}</div>
        <div class="skin-sub-pill">${camLabel} ｜ ${statusTag}</div>
      `;
      figWrap.innerHTML = `<img class="hero-art-img" src="${ps.art}" alt="${ps.fullName}" style="${unlocked ? '' : 'filter: saturate(0.86) brightness(0.92) drop-shadow(0 12px 24px rgba(0,0,0,0.6))'}">`;
      $('poseControls').style.display = 'flex';
      $('btnSwitchPose').style.display = 'none';
      $('stageCaption').textContent = `玩家视角 · 英雄信息（${series.heroName} 私密皮肤）`;
    } else if (isSupremeView) {
      const sup = series.supremeSkin;
      badgeEl.innerHTML = `
        <div class="native-tier-word tier-supreme">至尊</div>
        <div class="native-skin-name supreme-grad" data-text="${sup.name}">${sup.name}</div>
        <div class="skin-sub-pill">${sup.sub}</div>
      `;
      figWrap.innerHTML = `<img class="hero-art-img" src="${sup.art}" alt="${sup.name}">`;
      $('poseControls').style.display = 'none';
      $('stageCaption').textContent = `玩家视角 · 现役至尊对照（原生单卡双胶囊）`;
    } else if (isLegendView) {
      const leg = series.legendSkin;
      badgeEl.innerHTML = `
        <div class="native-tier-word tier-legend">传说</div>
        <div class="native-skin-name" data-text="${leg.name}">${leg.name}</div>
        <div class="skin-sub-pill">${leg.sub}</div>
      `;
      figWrap.innerHTML = `<img class="hero-art-img" src="${leg.art}" alt="${leg.name}">`;
      $('poseControls').style.display = 'none';
      $('stageCaption').textContent = `玩家视角 · 现役传说对照（原生单卡双胶囊）`;
    }

    // 2. 镜头/姿势按钮高亮
    $('btnCamWide').classList.toggle('active', !state.closeup);
    $('btnCamClose').classList.toggle('active', state.closeup);
    $('btnSwitchPose').textContent = state.altPose === 0 ? '切换姿势 (1/2)' : '切换姿势 (2/2)';

    // 3. 左侧入口（典藏进度 n/N 或 原生 AdvanceTab 传说/至尊双胶囊 + 至尊套装徽章）
    const leftEntries = $('leftEntries');
    if (key === 'supreme_pair' && series.hasSupremeCompare) {
      leftEntries.innerHTML = `
        <div class="advance-tab-group" role="tablist" aria-label="传说与至尊形态切换">
          <button class="adv-tab-btn adv-left ${isLegendView ? 'active' : ''}" id="btnAdvLegend" type="button">传说</button>
          <button class="adv-tab-btn adv-right ${isSupremeView ? 'active' : ''}" id="btnAdvSupreme" type="button">
            至尊
            <img class="adv-lock-icon" src="assets/x3ui/chroma_lock.png" alt="未解锁">
          </button>
        </div>
        ${isSupremeView ? `
        <button class="entry-circle" id="btnOpenSupremeModal" type="button">
          <div class="entry-circle-icon native-badge">
            <img class="badge-ring" src="assets/x3ui/chroma_bead_frame.png" alt="">
            <img class="badge-portrait" src="${series.supremeSkin.badgeIcon}" alt="至尊套装">
            <span class="entry-progress-tag">0/3</span>
          </div>
          <span class="entry-circle-label">至尊套装</span>
        </button>` : ''}`;
      $('btnAdvLegend').onclick = () => {
        state.supremeSubTab = 'legend';
        render();
      };
      $('btnAdvSupreme').onclick = () => {
        state.supremeSubTab = 'supreme';
        render();
      };
      if ($('btnOpenSupremeModal')) {
        $('btnOpenSupremeModal').onclick = () => openModal('supreme');
      }
    } else if (isVariantKey(series, key) || key === 'private') {
      const showRedDot = allOwned && !series.privateClaimed;
      leftEntries.innerHTML = `
        <button class="entry-circle" id="btnOpenProgressModal" type="button">
          <div class="entry-circle-icon">
            <svg viewBox="0 0 48 48" width="30" height="30" aria-hidden="true">
              <defs>
                <linearGradient id="progGem" x1="0" y1="0" x2="1" y2="1">
                  <stop offset="0%" stop-color="#fff4cc"/>
                  <stop offset="50%" stop-color="#d296ff"/>
                  <stop offset="100%" stop-color="#7c3ec9"/>
                </linearGradient>
              </defs>
              <polygon points="24,4 38,16 32,42 16,42 10,16" fill="url(#progGem)" stroke="#ffeaad" stroke-width="2.2"/>
              <polygon points="24,11 32,19 24,35 16,19" fill="rgba(255,255,255,0.28)"/>
            </svg>
            <span class="entry-progress-tag">${ownedCount}/${total}</span>
            ${showRedDot ? '<span class="entry-dot" aria-label="可领取"></span>' : ''}
          </div>
          <span class="entry-circle-label">收集进度</span>
        </button>`;
      $('btnOpenProgressModal').onclick = () => openModal('progress');
    } else {
      leftEntries.innerHTML = '';
    }

    // 4. 右上角原生「互动」圆钮（严格对齐 T01 UIHeroInfo 位于配色条正上方）
    const interactSlot = $('rightInteractSlot');
    if (isVariantKey(series, key) || key === 'private') {
      const tiers = getSynergyTiers(series);
      const firstUnlockedTier = tiers.find((t) => ownedCount >= t.need);
      const interactLabel = state.synergyMode === 'club' ? '互动' : '演出';
      interactSlot.innerHTML = `
        <button class="right-interact-btn ${firstUnlockedTier ? '' : 'locked'}" id="btnOpenClubEntry" type="button" title="${firstUnlockedTier ? '进入互动预览' : `收集达到 ${tiers[0].need}/${total} 解锁互动`}">
          <img class="interact-icon" src="assets/x3ui/btn_club_interact.png" alt="${interactLabel}">
          ${firstUnlockedTier ? '' : '<img class="right-interact-lock" src="assets/x3ui/chroma_lock.png" alt="未解锁">'}
          <span class="right-interact-label">${interactLabel}</span>
        </button>`;
      $('btnOpenClubEntry').onclick = () => {
        if (firstUnlockedTier) {
          openClubScreen(firstUnlockedTier);
        } else {
          showToast(`收集达到 ${tiers[0].need}/${total} 款后解锁${tiers[0].full}（已拥有各款通用）`);
          openModal('progress');
        }
      };
    } else if (isSupremeView) {
      interactSlot.innerHTML = `
        <button class="right-interact-btn locked" id="btnSupremeInteract" type="button" title="解锁至尊形态后开启俱乐部互动">
          <img class="interact-icon" src="assets/x3ui/btn_club_interact.png" alt="互动">
          <img class="right-interact-lock" src="assets/x3ui/chroma_lock.png" alt="未解锁">
          <span class="right-interact-label">互动</span>
        </button>`;
      $('btnSupremeInteract').onclick = () => {
        showToast('集齐至尊套装解锁至尊形态后，开启俱乐部三层互动');
        openModal('supreme');
      };
    } else {
      interactSlot.innerHTML = '';
    }

    // 5. 右侧复刻 HeroSkinChromaRail 配色条（保留原生「配色」「已拥有 n/N」）
    const rail = $('chromaRail');
    if (isVariantKey(series, key) || key === 'private') {
      rail.style.display = 'flex';
      const beadsHtml = series.variants.map((v) => {
        const owned = series.ownedIds.includes(v.id);
        const sel = key === v.id;
        const eq = series.equippedKey === v.id;
        return `
          <button class="chroma-bead-btn ${sel ? 'selected' : ''} ${owned ? '' : 'locked'}" data-pick="${v.id}" type="button" title="${v.name}">
            <div class="bead-core" style="--c1:${v.c1};--c2:${v.c2}"></div>
            <img class="bead-frame" src="assets/x3ui/chroma_bead_frame.png" alt="">
            ${!owned ? '<img class="bead-lock" src="assets/x3ui/chroma_lock.png" alt="未拥有">' : ''}
            ${eq ? '<img class="bead-check" src="assets/x3ui/chroma_check.png" alt="穿戴中">' : ''}
            ${sel ? `<span class="bead-ribbon">${v.name}</span>` : ''}
          </button>`;
      }).join('');

      const priSel = key === 'private';
      const priUnlocked = series.privateClaimed;
      const priEq = series.equippedKey === 'private';
      rail.innerHTML = `
        <div class="chroma-rail-title">配色</div>
        <img class="chroma-divider" src="assets/x3ui/chroma_divider.png" alt="">
        <div class="chroma-beads">
          ${beadsHtml}
          <img class="chroma-divider" src="assets/x3ui/chroma_divider.png" alt="">
          <button class="chroma-bead-btn ${priSel ? 'selected' : ''} ${priUnlocked ? '' : 'locked'}" data-pick="private" type="button" title="集齐解锁：${series.privateSkin.name}" style="margin-top:4px;">
            <span class="bead-sub-tag">${priUnlocked ? '私密' : `${total}/${total}`}</span>
            <div class="bead-private-core">✦</div>
            <img class="bead-frame" src="assets/x3ui/chroma_bead_frame.png" alt="">
            ${!priUnlocked ? '<img class="bead-lock" src="assets/x3ui/chroma_lock.png" alt="未解锁">' : ''}
            ${priEq ? '<img class="bead-check" src="assets/x3ui/chroma_check.png" alt="穿戴中">' : ''}
            ${priSel ? `<span class="bead-ribbon">${series.privateSkin.name}</span>` : ''}
          </button>
        </div>
        <img class="chroma-divider" src="assets/x3ui/chroma_divider.png" alt="">
        <button class="chroma-footer-btn" id="btnRailProgress" type="button">已拥有 ${ownedCount}/${total}</button>
      `;

      rail.querySelectorAll('[data-pick]').forEach((btn) => {
        btn.onclick = () => {
          state.selectedKey = btn.dataset.pick;
          state.altPose = 0;
          render();
        };
      });
      $('btnRailProgress').onclick = () => openModal('progress');
    } else {
      rail.style.display = 'none';
    }

    // 6. 底部串联特权横条（复用原生 sup_row 九宫底板）
    const synBar = $('synergyBar');
    synBar.classList.toggle('mode-action', state.synergyMode === 'action' && (isVariantKey(series, key) || key === 'private'));
    if (isVariantKey(series, key) || key === 'private') {
      synBar.style.display = 'flex';
      const tiers = getSynergyTiers(series);
      const curName = key === 'private' ? series.privateSkin.name : getVariant(series, key).name;
      const isOwnedCur = key === 'private' ? series.privateClaimed : series.ownedIds.includes(key);
      const unlockedTierCount = tiers.filter((t) => ownedCount >= t.need).length;
      const firstRule = total === 3
        ? `本期 3 款结构：第 ${tiers[0].need} 款起，已有各款同步解锁`
        : `收集至第 ${tiers[0].need} 款起，已有各款同步解锁`;
      const metaSub = unlockedTierCount > 0
        ? (isOwnedCur ? `当前「${curName}」已生效 ${unlockedTierCount}/3 项` : `拥有后立即继承已解锁的 ${unlockedTierCount}/3 项`)
        : firstRule;

      const nodesHtml = tiers.map((t) => {
        const unlocked = ownedCount >= t.need;
        if (state.synergyMode === 'club') {
          return `
            <button class="synergy-node-btn ${unlocked ? 'unlocked' : 'locked'}" data-syn="${t.key}" type="button" title="${t.full}（${t.need}/${total} 解锁）">
              <div class="synergy-icon-wrap">
                <img class="ring-img" src="${t.icon}" alt="${t.label}">
                ${!unlocked ? '<img class="synergy-lock-mini" src="assets/x3ui/interact_lock.png" alt="锁定">' : ''}
              </div>
              <span class="synergy-node-label">${unlocked ? t.label : `${t.need}/${total} ${t.label}`}</span>
            </button>`;
        }
        return `
          <button class="synergy-node-btn ${unlocked ? 'unlocked' : 'locked'}" data-syn="${t.key}" type="button" title="${t.full}">
            <span class="synergy-b-pill">${unlocked ? '✓ ' : `${t.need}/${total} `}${t.label}</span>
          </button>`;
      }).join('');

      synBar.innerHTML = `
        <div class="synergy-bar-meta">
          <div class="synergy-bar-title">系列串联特权 · 全款通用</div>
          <div class="synergy-bar-sub">${metaSub}</div>
        </div>
        <div class="synergy-nodes">${nodesHtml}</div>
      `;

      synBar.querySelectorAll('[data-syn]').forEach((btn) => {
        btn.onclick = () => {
          const t = tiers.find((x) => x.key === btn.dataset.syn);
          if (!t) return;
          if (ownedCount < t.need) {
            showToast(`收集达到 ${t.need}/${total} 款后，${t.full}将对已拥有全部款式生效`);
            openModal('progress');
          } else {
            openClubScreen(t);
          }
        };
      });
    } else {
      synBar.style.display = 'none';
    }

    // 7. 底部皮肤列表卡轨（原生卡框 + 卡底原生品级铭牌图 + 单卡至尊合一）
    renderBottomCards(series);

    // 8. 卡片下方居中主按钮（严格对齐 B7 原生居中布局）
    const hintEl = $('actionHint');
    const mainBtn = $('btnMainAction');
    mainBtn.disabled = false;

    if (isVariantKey(series, key)) {
      const v = getVariant(series, key);
      const owned = series.ownedIds.includes(v.id);
      const eq = series.equippedKey === v.id;
      if (eq) {
        hintEl.innerHTML = `当前穿戴 <strong>${v.name}</strong> ｜ 收集进度 <strong>${ownedCount}/${total}</strong>`;
        mainBtn.className = 'x3-btn x3-btn-gray';
        mainBtn.textContent = '使用中';
        mainBtn.disabled = true;
        mainBtn.onclick = null;
      } else if (owned) {
        hintEl.innerHTML = `已拥有 <strong>${v.name}</strong> ｜ 穿戴后直接享有系列串联特权`;
        mainBtn.className = 'x3-btn x3-btn-green';
        mainBtn.textContent = '使用';
        mainBtn.onclick = () => {
          series.equippedKey = v.id;
          showToast(`已穿戴「${series.seriesName} · ${v.name}」`);
          render();
        };
      } else {
        hintEl.innerHTML = `尚未拥有 <strong>${v.name}</strong> ｜ 获得后系列收集进度 +1`;
        mainBtn.className = 'x3-btn x3-btn-orange';
        mainBtn.textContent = '获取';
        mainBtn.onclick = () => openModal('select', { preselect: v.id });
      }
    } else if (key === 'private') {
      const ps = series.privateSkin;
      if (series.privateClaimed) {
        if (series.equippedKey === 'private') {
          hintEl.innerHTML = `当前穿戴私密皮肤 <strong>${ps.name}</strong>`;
          mainBtn.className = 'x3-btn x3-btn-gray';
          mainBtn.textContent = '使用中';
          mainBtn.disabled = true;
          mainBtn.onclick = null;
        } else {
          hintEl.innerHTML = `已解锁私密皮肤 <strong>${ps.name}</strong>`;
          mainBtn.className = 'x3-btn x3-btn-green';
          mainBtn.textContent = '使用';
          mainBtn.onclick = () => {
            series.equippedKey = 'private';
            showToast(`已穿戴私密皮肤「${ps.name}」`);
            render();
          };
        }
      } else if (allOwned) {
        hintEl.innerHTML = `已集齐全部 <strong>${total}/${total}</strong> 典藏款，可立即领取私密皮肤`;
        mainBtn.className = 'x3-btn x3-btn-orange';
        mainBtn.textContent = '领取私密皮肤';
        mainBtn.onclick = () => claimPrivateSkin();
      } else {
        hintEl.innerHTML = `还差 <strong>${total - ownedCount}</strong> 款典藏皮肤即可免费解锁`;
        mainBtn.className = 'x3-btn x3-btn-blue';
        mainBtn.textContent = '查看进度';
        mainBtn.onclick = () => openModal('progress');
      }
    } else if (isSupremeView) {
      hintEl.innerHTML = `至尊套装进度 <strong>0/3</strong>`;
      mainBtn.className = 'x3-btn x3-btn-orange';
      mainBtn.textContent = '获取';
      mainBtn.onclick = () => openModal('supreme');
    } else if (isLegendView) {
      if (series.equippedKey === 'legend') {
        hintEl.innerHTML = `当前穿戴传说皮肤 <strong>${series.legendSkin.name}</strong>`;
        mainBtn.className = 'x3-btn x3-btn-gray';
        mainBtn.textContent = '使用中';
        mainBtn.disabled = true;
        mainBtn.onclick = null;
      } else {
        hintEl.innerHTML = `传说品级皮肤`;
        mainBtn.className = 'x3-btn x3-btn-green';
        mainBtn.textContent = '使用';
        mainBtn.onclick = () => {
          series.equippedKey = 'legend';
          showToast(`已穿戴「${series.legendSkin.name}」`);
          render();
        };
      }
    }

    // 9. 账号层总览页 & 俱乐部整页渲染
    renderOverview();
    renderClubScreen();
  }

  function renderBottomCards(series) {
    const rail = $('skinCardsRail');
    const total = series.variants.length;
    const ownedCount = series.ownedIds.length;
    const key = state.selectedKey;
    const cards = [];

    if (state.listMode === 'series') {
      const displayVar = isVariantKey(series, key)
        ? getVariant(series, key)
        : (series.variants.find((v) => series.ownedIds.includes(v.id)) || series.variants[0]);
      const isSelectedSeries = isVariantKey(series, key);
      const isEquippedSeries = isVariantKey(series, series.equippedKey);
      const dots = series.variants.map((v) => {
        const got = series.ownedIds.includes(v.id);
        return `<span class="card-mini-dot ${got ? '' : 'dim'}" style="background:linear-gradient(135deg,${v.c1} 50%,${v.c2} 50%)"></span>`;
      }).join('');

      cards.push(`
        <button class="skin-card ${isSelectedSeries ? 'selected' : ''} ${ownedCount === 0 ? 'locked-card' : ''}" data-card="${displayVar.id}" type="button" title="${series.seriesName}（典藏系列）">
          <div class="skin-card-inner">
            ${renderDollSVG(displayVar, 0, true)}
            ${renderCollectCardFrameSVG('s_' + series.id)}
            ${ownedCount === 0 ? '<img class="card-lock-tl" src="assets/x3ui/chroma_lock.png" alt="未拥有">' : ''}
            <span class="card-progress-badge">${ownedCount}/${total}</span>
            ${isEquippedSeries ? '<span class="card-equipped-pill">使用中</span>' : ''}
            <div class="card-mini-dots">${dots}</div>
            <div class="card-bottom-title wide">
              ${renderCollectTitleSVG('s_' + series.id)}
              <span>典藏</span>
            </div>
          </div>
        </button>`);
    } else {
      // 平铺模式对照
      series.variants.forEach((v) => {
        const got = series.ownedIds.includes(v.id);
        const sel = key === v.id;
        const eq = series.equippedKey === v.id;
        cards.push(`
          <button class="skin-card ${sel ? 'selected' : ''} ${got ? '' : 'locked-card'}" data-card="${v.id}" type="button" title="${v.name}">
            <div class="skin-card-inner">
              ${renderDollSVG(v, 0, true)}
              ${renderCollectCardFrameSVG('f_' + v.id)}
              ${!got ? '<img class="card-lock-tl" src="assets/x3ui/chroma_lock.png" alt="未拥有">' : ''}
              ${eq ? '<span class="card-equipped-pill">使用中</span>' : ''}
              <div class="card-bottom-title wide">
                ${renderCollectTitleSVG('f_' + v.id)}
                <span>典藏</span>
              </div>
            </div>
          </button>`);
      });
    }

    // 集齐私密皮卡（对齐现役 HeroSkin 配置：bg2 传说金框 + title_private 卡底铭牌）
    const ps = series.privateSkin;
    cards.push(`
      <button class="skin-card ${key === 'private' ? 'selected' : ''} ${series.privateClaimed ? '' : 'locked-card'}" data-card="private" type="button" title="${ps.name}（私密皮肤）">
        <div class="skin-card-inner">
          <img class="card-art" src="${ps.card}" alt="${ps.name}">
          <img class="card-frame-overlay" src="assets/x3ui/skin_card_bg_legend.png" alt="">
          ${!series.privateClaimed ? '<img class="card-lock-tl" src="assets/x3ui/chroma_lock.png" alt="未解锁">' : ''}
          <span class="card-progress-badge">${series.privateClaimed ? '已解锁' : `${ownedCount}/${total}`}</span>
          ${series.equippedKey === 'private' ? '<span class="card-equipped-pill">使用中</span>' : ''}
          <div class="card-bottom-title">
            <img src="${ps.titleImg}" alt="">
            <span>私密</span>
          </div>
        </div>
      </button>`);

    // 现役至尊/传说合一对照卡（严格复刻原生单卡结构：104703 IsHide=1，通过左上双胶囊切传说/至尊）
    if (series.hasSupremeCompare) {
      const showSup = state.supremeSubTab === 'supreme';
      const sup = series.supremeSkin;
      const leg = series.legendSkin;
      const sel = key === 'supreme_pair';
      const eqLeg = !showSup && series.equippedKey === 'legend';
      cards.push(`
        <button class="skin-card ${sel ? 'selected' : ''}" data-card="supreme_pair" type="button" title="${showSup ? sup.name : leg.name}">
          <div class="skin-card-inner">
            <img class="card-art" src="${showSup ? sup.card : leg.card}" alt="${showSup ? sup.shortName : leg.shortName}">
            <img class="card-frame-overlay" src="${showSup ? sup.frame : 'assets/x3ui/skin_card_bg_legend.png'}" alt="">
            ${showSup ? '<img class="card-lock-tl" src="assets/x3ui/chroma_lock.png" alt="未解锁"><span class="card-progress-badge">0/3</span>' : ''}
            ${eqLeg ? '<span class="card-equipped-pill">使用中</span>' : ''}
            <div class="card-bottom-title ${showSup ? 'wide' : ''}">
              <img src="${showSup ? sup.titleImg : leg.titleImg}" alt="">
              <span>${showSup ? '至尊' : '传说'}</span>
            </div>
          </div>
        </button>`);
    }

    rail.innerHTML = cards.join('');
    rail.querySelectorAll('[data-card]').forEach((btn) => {
      btn.onclick = () => {
        state.selectedKey = btn.dataset.card;
        state.altPose = 0;
        render();
      };
    });
  }

  // ===== 账号层典藏系列总览（全部复用原生 sup_row + sup_bar 进度条） =====
  function renderOverview() {
    const screen = $('overviewScreen');
    screen.classList.toggle('open', state.overviewOpen);
    if (!state.overviewOpen) return;

    const totalVariants = SERIES_DATA.reduce((s, x) => s + x.variants.length, 0);
    const totalOwned = SERIES_DATA.reduce((s, x) => s + x.ownedIds.length, 0);
    const totalPri = SERIES_DATA.filter((x) => x.privateClaimed).length;

    $('overviewStats').innerHTML = `
      <div class="ov-stat-box">
        <div class="ov-stat-val">${totalOwned} / ${totalVariants}</div>
        <div class="ov-stat-lbl">已收集典藏款</div>
      </div>
      <div class="ov-stat-box">
        <div class="ov-stat-val">${totalPri} / ${SERIES_DATA.length}</div>
        <div class="ov-stat-lbl">已解锁私密皮肤</div>
      </div>
      <div class="ov-stat-box">
        <div class="ov-stat-val">${state.stardust}</div>
        <div class="ov-stat-lbl">典藏星尘</div>
      </div>
    `;

    $('overviewList').innerHTML = SERIES_DATA.map((s, idx) => {
      const n = s.variants.length;
      const got = s.ownedIds.length;
      const pct = Math.round((got / n) * 100);
      const dots = s.variants.map((v) => {
        const has = s.ownedIds.includes(v.id);
        return `<span class="card-mini-dot ${has ? '' : 'dim'}" style="width:11px;height:11px;background:linear-gradient(135deg,${v.c1} 50%,${v.c2} 50%)"></span>`;
      }).join('');
      const priText = s.privateClaimed
        ? `私密皮肤「${s.privateSkin.name}」已解锁`
        : (got >= n ? `私密皮肤「${s.privateSkin.name}」可领取` : `集齐 ${n} 款解锁「${s.privateSkin.name}」`);
      return `
        <article class="series-card">
          <div class="series-card-top">
            <div class="series-avatar">
              <img class="av-frame" src="assets/x3ui/chroma_bead_frame.png" alt="">
              <img class="av-photo" src="${s.portrait}" alt="${s.heroName}">
            </div>
            <div class="series-info">
              <div class="series-season">${s.season}</div>
              <div class="series-name">${s.heroName} · ${s.seriesName}</div>
              <div class="series-sub">共 ${n} 款配色与姿势 ｜ 当前 ${got}/${n}</div>
            </div>
            <button class="x3-btn x3-btn-blue" data-enter-series="${idx}" type="button" style="min-width:68px;height:30px;font-size:11.5px;border-width:0 12px;">前往</button>
          </div>
          <div class="series-bar-wrap">
            <div style="display:flex;gap:4px;">${dots}</div>
            <div class="native-bar-track">
              ${pct > 0 ? `<div class="native-bar-fill" style="--pct:${pct}%"></div>` : ''}
            </div>
            <span style="font-size:11px;font-weight:700;color:#ffe49e;">${got}/${n}</span>
          </div>
          <div class="series-card-foot">
            <span class="series-private-pill ${s.privateClaimed ? 'done' : ''}">${priText}</span>
            <span style="font-size:11px;color:#cfc6b6;">${idx === state.seriesIdx ? '当前查看' : ''}</span>
          </div>
        </article>`;
    }).join('');

    $('overviewList').querySelectorAll('[data-enter-series]').forEach((btn) => {
      btn.onclick = () => {
        const idx = Number(btn.dataset.enterSeries);
        state.seriesIdx = idx;
        state.selectedKey = SERIES_DATA[idx].variants[0].id;
        state.closeup = false;
        state.altPose = 0;
        state.overviewOpen = false;
        render();
      };
    });
  }

  // ===== 视图 3：邂逅俱乐部 / 典藏演出整页预览（对齐原生 UIHeroClub 整页结构） =====
  function openClubScreen(tier) {
    $('gameToast').classList.remove('show');
    const series = curSeries();
    const key = state.selectedKey;
    const isPrivate = key === 'private';
    const variant = isPrivate ? null : getVariant(series, key);
    const owned = isPrivate ? series.privateClaimed : series.ownedIds.includes(variant.id);
    const equipped = series.equippedKey === (isPrivate ? 'private' : variant.id);
    const displayTitle = isPrivate ? series.privateSkin.fullName : `${series.seriesName} · ${variant.name}`;
    const wearStatusLabel = equipped ? '当前穿戴' : owned ? '已拥有预览' : '试穿预览（拥有后生效）';
    state.clubOpen = true;
    state.clubPayload = { tier, displayTitle, wearStatusLabel, isPrivate, variant };
    renderClubScreen();
  }

  function closeClubScreen() {
    state.clubOpen = false;
    state.clubPayload = null;
    $('clubScreen').classList.remove('open');
    $('clubScreen').innerHTML = '';
  }

  function renderClubScreen() {
    const screen = $('clubScreen');
    screen.classList.toggle('open', state.clubOpen);
    if (!state.clubOpen || !state.clubPayload) return;

    const series = curSeries();
    const total = series.variants.length;
    const ownedCount = series.ownedIds.length;
    const { tier, displayTitle, wearStatusLabel, isPrivate, variant } = state.clubPayload;
    const tiers = getSynergyTiers(series);
    const isClubMode = state.synergyMode === 'club';
    const modalHeading = `${isClubMode ? '邂逅俱乐部' : '典藏演出'} · ${tier.full}`;

    const figHtml = isPrivate
      ? `<img src="${series.privateSkin.art}" alt="${displayTitle}" style="max-height:100%;max-width:92%;object-fit:contain;filter:drop-shadow(0 10px 22px rgba(0,0,0,0.65));">`
      : `<div style="width:220px;height:290px;display:flex;align-items:center;justify-content:center;">${renderDollSVG(variant, state.altPose, false).replace('class="doll-svg"', 'style="width:220px;height:290px;overflow:visible;"')}</div>`;

    const switcherHtml = tiers.map((t) => {
      const un = ownedCount >= t.need;
      const active = t.key === tier.key;
      if (isClubMode) {
        return `
          <button class="synergy-node-btn ${un ? 'unlocked' : 'locked'}" data-club-tier="${t.key}" type="button" style="opacity:${active ? 1 : 0.72};transform:${active ? 'scale(1.12)' : 'scale(1)'}">
            <div class="synergy-icon-wrap" style="width:46px;height:46px;">
              <img class="ring-img" src="${t.icon}" alt="${t.label}" style="width:46px;height:46px;">
              ${!un ? '<img class="synergy-lock-mini" src="assets/x3ui/interact_lock.png" alt="锁定" style="width:16px;height:16px;">' : ''}
            </div>
            <span class="synergy-node-label" style="font-size:11px;">${t.label}</span>
          </button>`;
      }
      return `
        <button class="synergy-node-btn ${un ? 'unlocked' : 'locked'}" data-club-tier="${t.key}" type="button" style="opacity:${active ? 1 : 0.78};">
          <span class="synergy-b-pill" style="height:30px;padding:0 10px;${active ? 'border-color:#ffe39a;box-shadow:0 0 8px rgba(255,224,145,0.45);' : ''}">${un ? '✓ ' : `${t.need}/${total} `}${t.label}</span>
        </button>`;
    }).join('');

    screen.innerHTML = `
      <div class="game-topbar">
        <div class="top-left">
          <span class="x3-title">${modalHeading}</span>
        </div>
        <div class="res-pill">
          <img src="assets/x3ui/icon_stardust.png" alt="典藏星尘">
          <span>${state.stardust}</span>
        </div>
      </div>
      <div class="club-stage-body">
        <div class="club-figure-box">${figHtml}</div>
        <div style="width:100%;display:flex;flex-direction:column;align-items:center;gap:8px;">
          <div class="club-info-strip">
            <div style="font-size:13px;font-weight:700;color:#f2c45a;">${tier.full} · 演出预览</div>
            <div style="font-size:11px;color:#eadfcd;margin-top:2px;">
              ${wearStatusLabel}：<strong>${displayTitle}</strong><br>
              由典藏收集进度（${tier.need}/${total}）解锁，已拥有的每一款典藏皮肤均可直接触发。
            </div>
          </div>
          <div class="club-switcher-row">${switcherHtml}</div>
        </div>
      </div>
      <div class="game-bottombar">
        <button class="btn-return-wood" id="btnClubBack" type="button" aria-label="返回皮肤页" title="返回皮肤页">
          <img src="assets/x3ui/btn_return_wood.png" alt="返回">
        </button>
        <div class="overview-bottom-hint">${isClubMode ? '已拥有该系列全部典藏皮肤均可触发互动' : '已拥有该系列全部典藏皮肤均可触发演出'}</div>
      </div>`;

    $('btnClubBack').onclick = closeClubScreen;
    screen.querySelectorAll('[data-club-tier]').forEach((b) => {
      b.onclick = () => {
        const target = tiers.find((x) => x.key === b.dataset.clubTier);
        if (!target) return;
        if (ownedCount < target.need) {
          showToast(`收集达到 ${target.need}/${total} 款后解锁${target.full}`);
        } else {
          openClubScreen(target);
        }
      };
    });
  }

  // ===== 业务操作：获得一款 / 重复转化 / 领取私密皮 =====
  function grantVariant(variantId, fromSelect) {
    const series = curSeries();
    const v = getVariant(series, variantId);
    const total = series.variants.length;

    if (series.ownedIds.includes(v.id)) {
      state.stardust += 100;
      openModal('duplicate', { variant: v, amount: 100 });
      render();
      return;
    }

    const prevCount = series.ownedIds.length;
    series.ownedIds.push(v.id);
    const newCount = series.ownedIds.length;
    state.selectedKey = v.id;
    if (prevCount === 0) {
      series.equippedKey = v.id;
    }

    const tiers = getSynergyTiers(series);
    const newlyUnlocked = tiers.filter((t) => prevCount < t.need && newCount >= t.need);

    if (newCount >= total) {
      showToast(`已集齐 ${newCount}/${total}！解锁${newlyUnlocked.map((x) => x.full).join('、')}与私密皮肤「${series.privateSkin.name}」`);
    } else if (newlyUnlocked.length > 0) {
      showToast(`已收录「${v.name}」(${newCount}/${total}) · ${newlyUnlocked.map((x) => x.full).join('、')}已对已拥有各款生效！`);
    } else {
      showToast(`${fromSelect ? '自选获得' : '获得'}「${series.seriesName} · ${v.name}」(${newCount}/${total})`);
    }
    render();
  }

  function claimPrivateSkin() {
    const series = curSeries();
    if (series.ownedIds.length < series.variants.length) return;
    series.privateClaimed = true;
    state.selectedKey = 'private';
    series.equippedKey = 'private';
    closeModal();
    showToast(`私密皮肤「${series.privateSkin.fullName}」已解锁并穿戴！`);
    render();
  }

  // ===== 弹窗系统（收集进度 / 现役至尊 0/3 / 自选礼盒 / 重复转星尘） =====
  function openModal(type, payload = null) {
    $('gameToast').classList.remove('show');
    state.modalType = type;
    state.modalPayload = payload;
    const mask = $('modalMask');
    const mount = $('modalMount');
    const series = curSeries();
    const total = series.variants.length;
    const ownedCount = series.ownedIds.length;

    if (type === 'progress') {
      const tiers = getSynergyTiers(series);
      const rowsHtml = series.variants.map((v) => {
        const got = series.ownedIds.includes(v.id);
        return `
          <div class="sup-row">
            <div class="sup-row-icon">
              <img class="bead-frame" src="assets/x3ui/chroma_bead_frame.png" alt="" style="width:36px;height:36px;">
              <div class="bead-core" style="--c1:${v.c1};--c2:${v.c2};width:26px;height:26px;"></div>
            </div>
            <div class="sup-row-info">
              <div class="sup-row-name">${v.name}</div>
              <div class="sup-row-sub">${v.camera}</div>
            </div>
            <div class="sup-row-right">
              ${got
                ? '<span class="sup-row-state got">已拥有</span><img class="sup-row-check" src="assets/x3ui/chroma_check.png" alt="已拥有">'
                : `<button class="x3-btn x3-btn-orange" data-quick-get="${v.id}" type="button" style="min-width:58px;height:26px;font-size:11px;padding:0 8px;border-width:6px 10px;">获得</button>`}
            </div>
          </div>`;
      }).join('');

      const nodeList = total >= 4
        ? [
            { need: 1, title: '首款解锁', desc: '穿戴试穿', got: ownedCount >= 1 },
            ...tiers.map((t) => ({ need: t.need, title: t.label, desc: t.need === total ? '含私密皮肤' : '全款通用', got: ownedCount >= t.need }))
          ]
        : tiers.map((t) => ({ need: t.need, title: t.label, desc: t.need === total ? '含私密皮肤' : '全款通用', got: ownedCount >= t.need }));
      const filledCount = nodeList.filter((nd) => nd.got).length;
      const trackInset = (50 / nodeList.length).toFixed(2);
      const trackSpan = 100 - 100 / nodeList.length;
      const trackPct = nodeList.length > 1
        ? Math.max(0, Math.min(trackSpan, ((filledCount - 1) / (nodeList.length - 1)) * trackSpan)).toFixed(2)
        : '0';
      const nodesHtml = nodeList.map((nd) => `
        <div class="modal-node-item">
          <div class="modal-node-dot">
            <img src="assets/x3ui/${nd.got ? 'sup_node_filled.png' : 'sup_node_empty.png'}" alt="">
          </div>
          <div class="modal-node-title">${nd.title}</div>
          <div class="modal-node-desc">${nd.need}/${total} · ${nd.desc}</div>
        </div>`).join('');

      const canClaim = ownedCount >= total && !series.privateClaimed;
      mount.innerHTML = `
        <div class="sup-modal">
          <div class="sup-modal-title">
            <img src="assets/x3ui/sup_title.png" alt="">
            <span>典藏收集进度</span>
          </div>
          <button class="sup-modal-close" id="btnCloseModal" type="button" aria-label="关闭">
            <img src="assets/x3ui/sup_close.png" alt="关闭">
          </button>
          <div class="sup-modal-scroll">
            ${rowsHtml}
            <div class="modal-track-box">
              <div class="modal-track-head">
                <span>系列串联进度（已拥有款式通用）</span>
                <strong>${ownedCount}/${total}</strong>
              </div>
              <div class="modal-nodes" style="--n-cols:${nodeList.length};--track-inset:${trackInset}%;">
                <div class="modal-track-line"></div>
                ${filledCount > 1 ? `<div class="modal-track-fill" style="width:${trackPct}%"></div>` : ''}
                ${nodesHtml}
              </div>
            </div>
            <div class="modal-prize-box">
              <div class="modal-prize-top">
                <div class="modal-prize-thumb"><img src="${series.privateSkin.card}" alt="${series.privateSkin.name}"></div>
                <div style="flex:1;min-width:0;">
                  <div style="font-size:12.5px;font-weight:700;color:#f2c45a;">集齐奖励 · 私密皮肤「${series.privateSkin.name}」</div>
                  <div style="font-size:10.5px;color:#d6c8b8;margin-top:2px;">${series.privateSkin.desc}</div>
                </div>
              </div>
              <div class="modal-prize-actions">
                <button class="x3-btn x3-btn-blue" id="btnModalPreviewPri" type="button">预览私密皮肤</button>
                <button class="x3-btn ${canClaim ? 'x3-btn-orange' : 'x3-btn-gray'}" id="btnModalClaimPri" type="button" ${canClaim ? '' : 'disabled'}>
                  ${series.privateClaimed ? '已领取' : canClaim ? '领取私密皮肤' : `还差 ${total - ownedCount} 款`}
                </button>
              </div>
            </div>
          </div>
        </div>`;

      mount.querySelectorAll('[data-quick-get]').forEach((b) => {
        b.onclick = () => {
          grantVariant(b.dataset.quickGet, false);
          openModal('progress');
        };
      });
      $('btnModalPreviewPri').onclick = () => {
        state.selectedKey = 'private';
        closeModal();
        render();
      };
      if (canClaim) {
        $('btnModalClaimPri').onclick = () => claimPrivateSkin();
      }
    } else if (type === 'supreme') {
      // 现役至尊套装 0/3 原版对照窗（行标题金色、副标题还原原件「周年抽奖」、真实原件图标）
      mount.innerHTML = `
        <div class="sup-modal">
          <div class="sup-modal-title">
            <img src="assets/x3ui/sup_title.png" alt="">
            <span>至尊套装</span>
          </div>
          <button class="sup-modal-close" id="btnCloseModal" type="button" aria-label="关闭">
            <img src="assets/x3ui/sup_close.png" alt="关闭">
          </button>
          <div class="sup-modal-scroll" style="gap:10px;">
            <div style="display:flex;flex-direction:column;gap:10px;">
              <div class="sup-row">
                <img src="assets/x3ui/sup_icon_skin_elina.png" alt="" style="width:48px;height:48px;object-fit:contain;">
                <div class="sup-row-info">
                  <div class="sup-row-name">高级皮肤</div>
                  <div class="sup-row-sub">排行榜获取<br>未获得</div>
                </div>
                <img class="sup-row-lock" src="assets/x3ui/sup_lock.png" alt="未获得">
              </div>
              <div class="sup-row">
                <img src="assets/x3ui/sup_icon_frame.png" alt="" style="width:48px;height:48px;object-fit:contain;">
                <div class="sup-row-info">
                  <div class="sup-row-name">主题头像框</div>
                  <div class="sup-row-sub">周年抽奖<br>未获得</div>
                </div>
                <img class="sup-row-lock" src="assets/x3ui/sup_lock.png" alt="未获得">
              </div>
              <div class="sup-row">
                <img src="assets/x3ui/sup_icon_title.png" alt="" style="width:48px;height:48px;object-fit:contain;">
                <div class="sup-row-info">
                  <div class="sup-row-name">至尊头衔</div>
                  <div class="sup-row-sub">周年抽奖<br>未获得</div>
                </div>
                <img class="sup-row-lock" src="assets/x3ui/sup_lock.png" alt="未获得">
              </div>
            </div>
            <div class="modal-track-box" style="margin-top:12px;">
              <div class="modal-track-head">
                <span>至尊套装收集进度</span>
                <strong>0/3</strong>
              </div>
              <div class="modal-nodes" style="--n-cols:3;--track-inset:16.67%;">
                <div class="modal-track-line"></div>
                <div class="modal-node-item"><div class="modal-node-dot"><img src="assets/x3ui/sup_node_empty.png" alt=""></div></div>
                <div class="modal-node-item"><div class="modal-node-dot"><img src="assets/x3ui/sup_node_empty.png" alt=""></div></div>
                <div class="modal-node-item"><div class="modal-node-dot"><img src="assets/x3ui/sup_node_empty.png" alt=""></div></div>
              </div>
            </div>
          </div>
        </div>`;
    } else if (type === 'select') {
      const unowned = series.variants.filter((v) => !series.ownedIds.includes(v.id));
      let pickedId = (payload && payload.preselect && !series.ownedIds.includes(payload.preselect))
        ? payload.preselect
        : (unowned[0] ? unowned[0].id : null);

      const renderSelectInner = () => {
        const optsHtml = series.variants.map((v) => {
          const got = series.ownedIds.includes(v.id);
          const picked = pickedId === v.id;
          return `
            <button class="select-option ${picked ? 'picked' : ''}" data-sel-opt="${v.id}" type="button" ${got ? 'disabled' : ''}>
              <div style="display:flex;align-items:center;gap:6px;">
                <span class="card-mini-dot" style="width:13px;height:13px;background:linear-gradient(135deg,${v.c1} 50%,${v.c2} 50%)"></span>
                <strong style="font-size:12.5px;color:#f2c45a;">${v.name}</strong>
              </div>
              <span style="font-size:10.5px;color:#c8beae;">${v.camera}</span>
              <span style="font-size:10.5px;font-weight:700;color:${got ? '#84eb9f' : '#f5d287'}">${got ? '已拥有（不可重复选）' : picked ? '已选中' : '可自选'}</span>
            </button>`;
        }).join('');

        mount.innerHTML = `
          <div class="sup-modal">
            <div class="sup-modal-title">
              <img src="assets/x3ui/sup_title.png" alt="">
              <span>典藏自选礼盒</span>
            </div>
            <button class="sup-modal-close" id="btnCloseModal" type="button" aria-label="关闭">
              <img src="assets/x3ui/sup_close.png" alt="关闭">
            </button>
            <div class="sup-modal-scroll" style="justify-content:space-between;">
              <div style="display:flex;flex-direction:column;gap:10px;">
                <div style="display:flex;align-items:center;gap:12px;padding:4px 2px;">
                  <div class="item-slot">
                    <img src="assets/x3ui/icon_chest.png" alt="自选礼盒">
                    <span class="item-slot-qty">×1</span>
                  </div>
                  <div style="font-size:12px;color:#dfd4c0;line-height:1.45;">
                    任选一款尚未拥有的「${series.seriesName}」典藏皮肤。若本系列已集齐，开启将自动折算为典藏星尘。
                  </div>
                </div>
                <div class="select-grid">${optsHtml}</div>
              </div>
              <div style="display:flex;justify-content:center;gap:10px;margin-top:12px;">
                ${pickedId
                  ? `<button class="x3-btn x3-btn-orange" id="btnConfirmSelect" type="button">确认领取</button>`
                  : `<button class="x3-btn x3-btn-orange" id="btnConfirmDup" type="button">已集齐 · 折算星尘</button>`}
              </div>
            </div>
          </div>`;

        $('btnCloseModal').onclick = closeModal;
        mount.querySelectorAll('[data-sel-opt]').forEach((b) => {
          b.onclick = () => {
            pickedId = b.dataset.selOpt;
            renderSelectInner();
          };
        });
        if ($('btnConfirmSelect')) {
          $('btnConfirmSelect').onclick = () => {
            closeModal();
            grantVariant(pickedId, true);
          };
        }
        if ($('btnConfirmDup')) {
          $('btnConfirmDup').onclick = () => {
            closeModal();
            grantVariant(series.variants[0].id, true);
          };
        }
      };

      mask.classList.add('open');
      renderSelectInner();
      return;
    } else if (type === 'duplicate') {
      const { variant, amount } = payload;
      mount.innerHTML = `
        <div class="sup-modal">
          <div class="sup-modal-title">
            <img src="assets/x3ui/sup_title.png" alt="">
            <span>重复皮肤转化</span>
          </div>
          <button class="sup-modal-close" id="btnCloseModal" type="button" aria-label="关闭">
            <img src="assets/x3ui/sup_close.png" alt="关闭">
          </button>
          <div style="flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;gap:14px;padding:12px 6px;">
            <div style="font-size:13px;color:#f4e6cb;">
              已拥有「<strong>${series.seriesName} · ${variant.name}</strong>」，自动转化为：
            </div>
            <div class="item-slot" style="width:84px;height:84px;">
              <img src="assets/x3ui/icon_stardust.png" alt="典藏星尘" style="width:62px;height:62px;">
              <span class="item-slot-qty">×${amount}</span>
            </div>
            <div style="font-size:16px;font-weight:700;color:#f2c45a;">典藏星尘 ×${amount}</div>
            <div style="font-size:12px;color:#c9bfae;line-height:1.55;">
              当前持有：${state.stardust} 典藏星尘。<br>已计入账号典藏星尘余额。
            </div>
            <button class="x3-btn x3-btn-green" id="btnDupOk" type="button" style="margin-top:6px;">知道了</button>
          </div>
        </div>`;
      $('btnDupOk').onclick = closeModal;
    }

    if ($('btnCloseModal')) $('btnCloseModal').onclick = closeModal;
    mask.classList.add('open');
  }

  function closeModal() {
    state.modalType = null;
    state.modalPayload = null;
    $('modalMask').classList.remove('open');
    $('modalMount').innerHTML = '';
  }

  // ===== 绑定交互事件 =====
  function bindEvents() {
    $('btnCamWide').onclick = () => { state.closeup = false; render(); };
    $('btnCamClose').onclick = () => { state.closeup = true; render(); };
    $('btnSwitchPose').onclick = () => { state.altPose = 1 - state.altPose; render(); };

    $('btnBottomReturn').onclick = () => { state.overviewOpen = true; render(); };
    $('btnOpenOverview').onclick = () => { state.overviewOpen = true; render(); };
    $('btnCloseOverview').onclick = () => { state.overviewOpen = false; render(); };

    $('bottomTabs').querySelectorAll('[data-btab]').forEach((b) => {
      b.onclick = () => showToast(`当前正查看英雄皮肤`);
    });

    $('modalMask').onclick = (e) => {
      if (e.target === $('modalMask')) closeModal();
    };
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape') {
        if (state.modalType) closeModal();
        else if (state.clubOpen) closeClubScreen();
      }
    });

    // 右侧评审 Tab 切换
    document.querySelectorAll('.rtab').forEach((tab) => {
      tab.onclick = () => {
        document.querySelectorAll('.rtab').forEach((t) => {
          t.classList.remove('active');
          t.setAttribute('aria-selected', 'false');
        });
        document.querySelectorAll('.rpane').forEach((p) => p.classList.remove('active'));
        tab.classList.add('active');
        tab.setAttribute('aria-selected', 'true');
        $(`pane-${tab.dataset.tab}`).classList.add('active');
      };
    });

    // 模拟控制区按钮
    $('simGetNext').onclick = () => {
      state.overviewOpen = false;
      closeClubScreen();
      const series = curSeries();
      const missing = series.variants.find((v) => !series.ownedIds.includes(v.id));
      if (missing) {
        grantVariant(missing.id, false);
      } else {
        grantVariant(series.variants[0].id, false);
      }
    };

    $('simOpenSelect').onclick = () => {
      state.overviewOpen = false;
      closeClubScreen();
      render();
      openModal('select');
    };

    $('simDuplicate').onclick = () => {
      state.overviewOpen = false;
      closeClubScreen();
      const series = curSeries();
      if (series.ownedIds.length === 0) {
        showToast('当前尚未拥有任何款式，请先点击「获得一款」后再模拟重复获得');
        return;
      }
      grantVariant(series.ownedIds[0], false);
    };

    $('simFillAll').onclick = () => {
      state.overviewOpen = false;
      closeClubScreen();
      const series = curSeries();
      series.variants.forEach((v) => {
        if (!series.ownedIds.includes(v.id)) series.ownedIds.push(v.id);
      });
      state.selectedKey = 'private';
      showToast(`已集齐 ${series.variants.length}/${series.variants.length}！现在可领取私密皮肤「${series.privateSkin.name}」`);
      render();
      openModal('progress');
    };

    $('simCompareSupreme').onclick = () => {
      state.overviewOpen = false;
      closeClubScreen();
      state.seriesIdx = 0;
      state.selectedKey = 'supreme_pair';
      state.supremeSubTab = 'supreme';
      state.closeup = false;
      render();
    };

    $('simReset').onclick = () => {
      state.overviewOpen = false;
      closeClubScreen();
      const series = curSeries();
      series.ownedIds = [];
      series.privateClaimed = false;
      series.equippedKey = null;
      state.selectedKey = series.variants[0].id;
      state.closeup = false;
      state.altPose = 0;
      showToast(`已重置「${series.heroName} · ${series.seriesName}」为 0/${series.variants.length}`);
      render();
    };

    // 列表模式切换
    $('toggleListMode').querySelectorAll('.toggle-chip').forEach((chip) => {
      chip.onclick = () => {
        state.listMode = chip.dataset.val;
        $('toggleListMode').querySelectorAll('.toggle-chip').forEach((c) => c.classList.toggle('active', c === chip));
        render();
      };
    });

    // 串联方案切换
    $('toggleSynergyMode').querySelectorAll('.toggle-chip').forEach((chip) => {
      chip.onclick = () => {
        state.synergyMode = chip.dataset.val;
        $('toggleSynergyMode').querySelectorAll('.toggle-chip').forEach((c) => c.classList.toggle('active', c === chip));
        render();
      };
    });
  }

  bindEvents();
  render();
})();
