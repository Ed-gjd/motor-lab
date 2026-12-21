import time
from pyocd.core.helpers import ConnectHelper
from pyocd.core.target import Target
PACK = r"C:\Keil_v5\ARM\PACK\Keil\STM32F1xx_DFP\2.4.1"
BASE, TOP = 0x20000318, 0x20000718
PAT = 0xCAFEBABE
s = ConnectHelper.session_with_chosen_probe(target_override="stm32f103c8", options={"pack": PACK})
s.open(); t = s.board.target
t.reset_and_halt()
t.write32(0xE000ED28, 0xFFFFFFFF)
t.resume()
time.sleep(0.30)          # 处在 HAL_Delay(400) 里, 控制环还没开
t.halt()
sp = t.read_core_register("sp")
lo = BASE
hi = (sp - 0x40) & ~3
print("停在 t=0.3s, sp=%#010x, 填充栈区 %#010x..%#010x (%d 字节)" % (sp, lo, hi, hi-lo))
t.write_memory_block32(lo, [PAT]*((hi-lo)//4))
t.resume()
time.sleep(1.5)
if t.get_state() != Target.State.HALTED:
    t.halt()
print("状态: pc=%#010x" % t.read_core_register("pc"))
words = t.read_memory_block32(lo, (hi-lo)//4)
lowest = None
for i,w in enumerate(words):
    if w != PAT:
        lowest = lo + 4*i
        break
print("栈底 %#010x, 最深触及 %s" % (lo, ("%#010x" % lowest) if lowest else "未触及(与初始相同)"))
if lowest:
    print("  相对栈底深度 = %d 字节; 距栈顶 %d 字节" % (lowest-lo, TOP-lowest))
    print("  触及处前后: %s" % [hex(x) for x in words[max(0,(lowest-lo)//4-3):(lowest-lo)//4+4]])
s.close()
