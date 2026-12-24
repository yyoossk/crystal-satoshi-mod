import sys, importlib; sys.path.insert(0,'/home/claude/w/tools')
src, out = sys.argv[1], sys.argv[2]; rom = bytearray(open(src,'rb').read()); log=[]
for p in sys.argv[3:]: importlib.import_module(p).apply(rom, log)
open(out,'wb').write(rom); print('\n'.join(log))
