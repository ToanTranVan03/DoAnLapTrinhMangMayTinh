from ck0736fix_common import *
import time,json
h=c.harness('fix-profile',34730)
try:
 h.init();h.down('R')
 text=(R/'scripts/ck0734fix.py').read_text(encoding='utf8').rsplit('\ntry:\n if case in',1)[0].replace('1700000000000',str(int(time.time()*1000)-2000000))
 exec(compile(text,'fixtureArchive','exec'),h.__dict__)
 h.fixtureArchive(32<<20,'profile32',limit=True);h.up('R');h.openui();h.nav(10);h.mode('replay');h.js('LanReplay.load("profile32")');assert h.js('LanReplay.stats().frames')==20000
 # Real browser + canvas, instrument draw calls while keeping method behavior.
 h.js('window.__draws=0;window.__ticks=0;const original=LanAnimation.Engine.prototype.draw,originalFrame=LanAnimation.Engine.prototype.frame;LanAnimation.Engine.prototype.draw=function(t){window.__draws++;return original.call(this,t)};LanAnimation.Engine.prototype.frame=function(t){window.__ticks++;return originalFrame.call(this,t)};true')
 results=[]
 for version in ['before','after']:
  if version=='before':
   old=(S/'before/engine.js').read_text(encoding='utf8');old=old[old.index('  setScene(scene)'):].split('\n',1)[0].strip();h.js('LanAnimation.Engine.prototype.setScene='+old.replace('setScene(scene)','function(scene)',1))
  else:
   # Applying the finalized method is diagnostic browser instrumentation, not a backend change.
   h.js('LanAnimation.Engine.prototype.setScene=function(scene){this.scene=scene;if(!this.inTick)this.draw(performance.now());this.wake()}')
  h.click('#nrReset');h.click('#nrPlay');a=h.js('({draws:__draws,ticks:__ticks,...LanReplay.stats()})');time.sleep(3);b=h.js('({draws:__draws,ticks:__ticks,...LanReplay.stats()})');h.click('#nrPause')
  delta=b['ticks']-a['ticks'];draw=b['draws']-a['draws'];assert delta>20
  results.append(dict(version=version,draws=draw,animationFrames=delta,drawsPerFrame=draw/delta,framesPreserved=h.js('LanReplay.stats().frames'),method='Same application/browser/canvas; original versus single-paint setScene method, shared finalized tick wrapper'))
 save('canvas-profile.json',results);assert results[0]['drawsPerFrame']>1.8 and results[1]['drawsPerFrame']<1.2
 checkpoint('canvas-profile','PASS')
finally:h.finish()
