from pathlib import Path
import base64
from zipfile import ZipFile,ZIP_DEFLATED
base=Path('src')
def data(file,kind):
    return 'data:'+kind+';base64,'+base64.b64encode((base/file).read_bytes()).decode()
def read(file):
    return Path(file).read_text(encoding='utf-8-sig')
page=read('index.html')
for name in ['shared-font-library','metallic-text-render','signals','scene']:
    page=page.replace(f'<script src="src/{name}.js"></script>','<script>'+read(base/(name+'.js'))+'</script>')
page=page.replace('src/audio.wav',data('audio.wav','audio/wav'))
css=read(base/'shared-fonts.css').replace('font/cellmotion-square.woff2',data('font/cellmotion-square.woff2','font/woff2'))
page=page.replace('<link data-stg-shared-fonts rel="stylesheet" href="src/shared-fonts.css">','<link data-stg-shared-fonts><style>'+css+'</style>')
page=page.replace('<title>','<!-- CellMotion Metallic Text · B2W adaptation\n'+read(base/'LICENSE')+'\n'+read(base/'font/OFL.txt')+'-->\n<title>')
Path('B2W-Live.html').write_text(page,encoding='utf8')
with ZipFile('B2W-Project.zip','w',compression=ZIP_DEFLATED) as z:
    for p in [Path('index.html'),Path('render.py'),Path('pack.py'),Path('README.md'),*base.rglob('*')]:
        if p.is_file():z.write(p)

