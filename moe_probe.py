import time
from pyocd.core.helpers import ConnectHelper
from pyocd.core.target import Target
PACK = r"C:\Keil_v5\ARM\PACK\Keil\STM32F1xx_DFP\2.4.1"
s = ConnectHelper.session_with_chosen_probe(target_override="stm32f103c8", options={"pack": PACK})
s.open()
t = s.board.target
t.reset_and_halt()
HF = 0x08002C88
t.set_breakpoint(HF)
t.resume()
# 程序会自己启动 TIM1；我们趁它还没炸，把 MOE 清掉
t0 = time.time()
killed = False
while time.time() - t0 < 5:
    if t.get_state() == Target.State.HALTED:
        print("炸了，用时 %.2fs" % (time.time()-t0)); killed = True; break
    bdtr = t.read32(0x40012C44)
    if bdtr & 0x8000:
        t.write32(0x40012C44, bdtr & ~0x8000)
        print("已清 MOE (BDTR %#06x -> %#06x), t=%.3fs" % (bdtr, t.read32(0x40012C44), time.time()-t0))
        break
    time.sleep(0.005)
if not killed:
    t0 = time.time()
    while time.time() - t0 < 8:
        if t.get_state() == Target.State.HALTED:
            print("MOE关断后仍然炸了，用时 %.2fs" % (time.time()-t0)); killed = True; break
        time.sleep(0.02)
    if not killed:
        print("MOE 关断后跑满 8s 没炸 (pc=%#010x, BDTR=%#06x)" % (t.read_core_register("pc"), t.read32(0x40012C44)))
s.close()
