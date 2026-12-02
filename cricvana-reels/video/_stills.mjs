import {bundle} from '@remotion/bundler';
import {selectComposition, renderStill} from '@remotion/renderer';
import fs from 'fs';
const [,, propsPath, outDir, spec] = process.argv;
const props = JSON.parse(fs.readFileSync(propsPath, 'utf8'));
const serveUrl = process.env.BUNDLE || await bundle({entryPoint: process.cwd() + '/src/index.ts'});
fs.writeFileSync('/tmp/bundle_url', serveUrl);
const comp = await selectComposition({serveUrl, id: 'Reel', inputProps: props});
const FPS = 30, PAD = 0.12;
const frames = props.timeline.map(t => Math.ceil((t.dur + PAD) * FPS));
let start = 0; const want = [];
frames.forEach((n, i) => { for (const off of spec.split(',').map(Number)) { if (off < n) want.push([i, start + off]); } start += n; });
fs.mkdirSync(outDir, {recursive: true});
for (const [i, fr] of want) {
  await renderStill({composition: comp, serveUrl, inputProps: props, frame: fr, output: `${outDir}/s${String(i).padStart(2,'0')}_${fr}.jpg`, imageFormat: 'jpeg', jpegQuality: 70, scale: 0.5});
}
console.log('done', want.length, comp.durationInFrames);
