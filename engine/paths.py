"""Central paths. Override with environment variables; no path is hard-coded elsewhere."""
import os, sys
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
PROJECT=os.environ.get('DRF_PROJECT', os.path.join(ROOT,'projects','warm-winter-2'))
WORK=os.environ.get('DRF_WORK', '/mnt/project-files/winter-warm-2/')       # VO, audio, outputs
FOOTAGE=os.environ.get('DRF_FOOTAGE', '/mnt/user-data/uploads/Downloads/بركس-20261209T110546Z-1-001/')
BUILD=os.environ.get('DRF_BUILD', '/tmp/drf-build/')                       # scratch renders
BRAND=os.environ.get('DRF_BRAND', os.path.join(ROOT,'brand')+'/')
FONT_INTER=os.environ.get('DRF_FONT_INTER','/usr/share/fonts/opentype/inter/')
FONT_CAIRO=os.environ.get('DRF_FONT_CAIRO','/home/user/fonts_dl/static/')
for d in (BUILD, BUILD+'no/', BUILD+'ar/', BUILD+'mo/'): os.makedirs(d, exist_ok=True)
if HERE not in sys.path: sys.path.insert(0, HERE)
