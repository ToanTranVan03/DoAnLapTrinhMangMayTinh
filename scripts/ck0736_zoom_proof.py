import ck0736_run as c
import inspect,json,math,time
h=c.harness('zoom-proof',33230)
s=inspect.getsource(h.browser)
s=s.replace("profile=Path(tempfile.mkdtemp(prefix='chrome-',dir=W));BROWSER=", "profile=Path(tempfile.mkdtemp(prefix='chrome-',dir=W));(profile/'Default').mkdir();(profile/'Default/Preferences').write_text(json.dumps({'partition':{'default_zoom_level':math.log(1.25)/math.log(1.2)}}));BROWSER=")
h.math=math;exec(compile(s,'chrome-zoom-pref','exec'),h.__dict__)
try:
 h.up('R');h.openui();h.cdp('Emulation.clearDeviceMetricsOverride');time.sleep(.4)
 result=h.js('({dpr:devicePixelRatio,inner:[innerWidth,innerHeight],outer:[outerWidth,outerHeight],screen:[screen.width,screen.height]})');c.save('zoom-proof.json',result);print(result)
finally:h.finish()
