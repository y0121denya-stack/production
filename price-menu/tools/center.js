// 要素内の文字インクの上下左右の余白（3倍解像度）を測る。使い方: node price-menu/tools/center.js <htmlの絶対パス> <CSSセレクタ>...
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  const p = await b.newPage({ viewport:{width:794,height:1123}, deviceScaleFactor:3 });
  await p.goto('file://' + process.argv[2], { waitUntil:'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  for (const sel of process.argv.slice(3)) {
    const els = await p.$$(sel);
    for (const [k, el] of els.entries()) {
      const a = await el.screenshot();
      await el.evaluate(e => { e.dataset.c = e.style.color; e.style.color = 'transparent'; });
      const bb = await el.screenshot();
      await el.evaluate(e => { e.style.color = e.dataset.c; });
      const r = await p.evaluate(async ([A,B]) => {
        const ld = async s => { const i=new Image(); i.src='data:image/png;base64,'+s; await i.decode(); const c=document.createElement('canvas'); c.width=i.width; c.height=i.height; const x=c.getContext('2d'); x.drawImage(i,0,0); return [x.getImageData(0,0,c.width,c.height).data,c.width,c.height]; };
        const [d1,W,H]=await ld(A); const [d2]=await ld(B); let t=H,bt=-1,l=W,rt=-1;
        for(let y=0;y<H;y++)for(let x=0;x<W;x++){const i=(y*W+x)*4; if(Math.abs(d1[i]-d2[i])+Math.abs(d1[i+1]-d2[i+1])+Math.abs(d1[i+2]-d2[i+2])>60){if(y<t)t=y;if(y>bt)bt=y;if(x<l)l=x;if(x>rt)rt=x;}}
        return [t,H-1-bt,l,W-1-rt];
      }, [a.toString('base64'), bb.toString('base64')]);
      console.log(sel, k, 'top', r[0], 'bottom', r[1], '| left', r[2], 'right', r[3]);
    }
  }
  await b.close();
})();
