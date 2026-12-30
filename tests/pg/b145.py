import sys; sys.path.insert(0,'/home/claude/w/tools')
from lib import fix_checksum
import p145_postgame as P
rom=bytearray(open(sys.argv[1],'rb').read()); log=[]
P.apply(rom,log); fix_checksum(rom); open(sys.argv[2],'wb').write(rom); print('\n'.join(log))
