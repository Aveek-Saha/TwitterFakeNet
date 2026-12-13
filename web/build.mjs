import {build} from 'esbuild';
import {mkdir,copyFile,readFile,writeFile} from 'node:fs/promises';
import {resolve} from 'node:path';
import {fileURLToPath} from 'node:url';

process.chdir(fileURLToPath(new URL('../',import.meta.url)));
const output=resolve('dist');
await mkdir(output,{recursive:true});
for(const file of ['index.html','summary.js','style.css']){
  await copyFile('web/'+file,output+'/'+file);
}
const packages=['echarts','zrender','tslib','d3-force','d3-dispatch','d3-quadtree','d3-timer','three',
                '@fontsource-variable/geist','@fontsource-variable/geist-mono'];
const notices=['The ASCII hero adapts Aveek Saha’s portfolio, https://home.aveek.io/ (Apache-2.0).'];
for(const name of packages){
  const path='node_modules/'+name;
  notices.push(name+'\n'+await readFile(path+(name==='tslib'?'/LICENSE.txt':'/LICENSE'),'utf8'));
  if(name.startsWith('@fontsource')){
    const font=name.split('/')[1];
    await copyFile(path+'/files/'+font+'-latin-wght-normal.woff2',output+'/'+font+'.woff2');
  }
}
notices.push(await readFile('node_modules/echarts/NOTICE','utf8'));
await writeFile(output+'/licenses.txt', notices.join('\n\n'));
await build({entryPoints:['web/app.js','web/hero.ts'],outdir:output,platform:'browser',
             bundle:true,format:'iife',target:'es2020',minify:true,legalComments:'inline',
             define:{'process.env.NODE_ENV':'"production"'}});
