const { chromium } = require('playwright'); const fs=require('fs'), path=require('path');
(async()=>{ const [dir,out]=process.argv.slice(2); fs.mkdirSync(out,{recursive:true});
 const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1080,height:1350},deviceScaleFactor:1});
 for(const f of fs.readdirSync(dir).filter(f=>f.endsWith('.html')).sort()){
  await p.goto('file://'+path.join(dir,f)); await p.waitForTimeout(150);
  await p.screenshot({path:path.join(out,f.replace('.html','.png'))}); console.log(f);}
 await b.close();})();
