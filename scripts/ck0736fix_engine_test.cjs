// Deterministic scheduling regression using the real Engine source, not network fixtures.
const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict');
const file=process.argv[2]||'src/main/resources/web/assets/animation/engine.js';
const scope={window:{},document:{hidden:false},performance:{now:()=>100},requestAnimationFrame:()=>1,cancelAnimationFrame:()=>{},setTimeout:()=>1,clearTimeout:()=>{}};
vm.runInNewContext(fs.readFileSync(file,'utf8'),scope,{filename:file});
const Engine=scope.window.LanAnimation.Engine;const e=new Engine({getContext:()=>({})});let draws=0,seen=[];
e.draw=()=>{draws++;seen.push(e.scene.title)};e.visible=true;e.playing=true;e.onTick=()=>e.setScene({sources:[],title:'latest'});
e.frame(16);assert.equal(draws,1,'A tick with setScene must paint exactly once, after the tick');assert.equal(seen[0],'latest');
e.setScene({sources:[],title:'outside'});assert.equal(draws,2,'External scene update must still paint immediately');
e.onTick=()=>{throw Error('diagnostic')};assert.throws(()=>e.frame(32),/diagnostic/);
e.setScene({sources:[],title:'after-error'});assert.equal(draws,3,'Exception must not leave inTick stuck');
scope.document.hidden=true;e.frame(48);assert.equal(draws,3,'Hidden frame does not draw');
scope.document.hidden=false;e.onTick=()=>e.emit('body','A',7);e.frame(64);assert.equal(e.items.length,1,'Valid animation item preserved');assert.equal(e.items[0].chunk,7);
console.log('PASS Engine single paint, latest scene, external paint, exception recovery, hidden lifecycle and valid items (8 assertions)');
