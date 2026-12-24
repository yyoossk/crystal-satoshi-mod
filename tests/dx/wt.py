import sys, os; sys.path.insert(0,'/home/claude/w/play'); sys.path.insert(0,'/home/claude/w/sameboy-harness/python')
import bot, hon
os.environ['GBWATCHLOG']='/tmp/dx/watch.log'
rom=sys.argv[1]; tag=sys.argv[2]
bot.TEST='/tmp/dx/test_'+tag+'.gbc'; rom=bot.make_test_rom(rom)
b=bot.Bot(state='/home/claude/w/play/pt_s11a.st', out='/tmp/dx/'+tag, rom=rom); b.fs=[]
b.g.cmd('watch D600 1')
hon.warp_to(b,'FuchsiaCity',32,8); b.wait(60)
b.g.cmd('wmark after_warp'); b.g.cmd('wflush'); b.g.sync()
print('b6', bytes(b.g.wpeek(6,0xD600,16)).hex(), b.g.peek(0xFF70,1))
