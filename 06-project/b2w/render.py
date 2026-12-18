"""Render a deterministic UHD master from the same scene used in index.html."""
import base64, json, os, subprocess, shutil, threading, time, tempfile, sys
from pathlib import Path
from http.server import HTTPServer,SimpleHTTPRequestHandler
from playwright.sync_api import sync_playwright
os.chdir(Path(__file__).resolve().parent)
ff=shutil.which('ffmpeg') or 'ffmpeg'
frames=Path(tempfile.gettempdir())/'B2W-frame-cache-30s'
frames.mkdir(exist_ok=True)
class RenderHandler(SimpleHTTPRequestHandler):
    def log_message(self,*a): pass
    def do_POST(self):
        i=int(self.path[1:])
        assert 0<=i<1800
        data=self.rfile.read(int(self.headers['Content-Length']))
        assert data[:2]==b'\xff\xd8' and data[-2:]==b'\xff\xd9'
        (frames/f'{i:04}.jpg').write_bytes(data)
        self.send_response(204)
        self.end_headers()
def render():
    http=HTTPServer(('127.0.0.1',0),RenderHandler)
    threading.Thread(target=http.serve_forever,daemon=True).start()
    with sync_playwright() as p:
        b=p.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader','--disable-background-timer-throttling','--disable-renderer-backgrounding'])
        t=b.new_page(viewport={'width':1280,'height':720})
        t.on('pageerror',lambda e:print(e,flush=True))
        t.goto(f'http://127.0.0.1:{http.server_port}/index.html?render')
        t.evaluate('ready')
        if Path('B2W.json').exists():
            t.evaluate('applySettings',json.loads(Path('B2W.json').read_text(encoding='utf-8-sig')))
        poster=t.evaluate("()=>{draw(16.894);return canvas.toDataURL().split(',')[1]}")
        Path('B2W-Poster.png').write_bytes(base64.b64decode(poster))
        start=time.time()
        for i in range(0,1800,60):
            t.evaluate("""async start=>{
              for(let i=start;i<start+60;i++){
                draw(i/60);
                let jpg=await new Promise(r=>canvas.toBlob(r,'image/jpeg',.98));
                const status=await fetch('/'+i,{method:'POST',body:jpg});
                if(!status.ok)throw Error('frame '+i);
              }
            }""",i)
            print(i+60,'/ 1800',round(time.time()-start,1),'s',flush=True)
        b.close()
    http.shutdown()
def mux():
    enc=['-c:v','h264_qsv','-global_quality','16','-preset','fast'] if '--qsv' in sys.argv else ['-c:v','libx264','-preset','veryfast','-crf','15']
    subprocess.run([ff,'-hide_banner','-v','error','-y','-framerate','60','-start_number','0','-i',str(frames/'%04d.jpg'),'-i','src/audio.wav','-vf','scale=in_range=full:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,format=nv12','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',*enc,'-g','60','-c:a','aac','-b:a','320k','-t','30','-movflags','+faststart','B2W-Arc-30s-4K.mp4'],check=True)
if __name__=='__main__':
    if '--encode' not in sys.argv:render()
    mux()
    print('Master ready')

