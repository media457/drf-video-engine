import os as _os; _HERE=_os.path.dirname(_os.path.abspath(__file__)); _W=_os.environ.get('NASEEM_WORK','/home/user/naseem'); _F=_os.environ.get('NASEEM_FOOTAGE','/mnt/user-data/uploads/بركس-20261209T110546Z-1-001'); _FONT=_os.environ.get('THMANYAH_BOLD','/mnt/user-data/uploads/Fonts/thmanyahserifdisplay-Bold.otf')
import sys; sys.path.insert(0,_HERE+'/../eng')
from render import render
from timeline import S
t0,t1,out=float(sys.argv[1]),float(sys.argv[2]),sys.argv[3]
render(S,out,t0,t1)
