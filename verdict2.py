import time
from pyocd.core.helpers import ConnectHelper
from pyocd.core.target import Target
PACK = r"C:\Keil_v5\ARM\PACK\Keil\STM32F1xx_DFP\2.4.1"
HF=0x08002C88
s = ConnectHelper.session_with_chosen_probe(target_override="stm32f103c8", options={"pack": PACK})
s.open(); t = s.board.target
t.reset_and_halt()
t.write32(0xE000ED28, 0xFFFFFFFF)
t.write32(0x40012C44, t.read32(0x40012C44) & ~0x8000)
t.set_breakpoint(HF)
t0=time.time(); t.resume(); hit=False
while time.time()-t0 < 8:
    if t.get_state()==Target.State.HALTED: hit=True; break
    time.sleep(0.02)
print("HardFault: %s  (%.2fs)" % ("命中" if hit else "未命中", time.time()-t0))
if hit:
    sp=t.read_core_register("sp"); f=t.read_memory_block32(sp,8)
    print("  CFSR=%#010x HFSR=%#010x" % (t.read32(0xE000ED28), t.read32(0xE000ED2C)))
    print("  stacked pc=%#010x lr=%#010x xpsr=%#010x" % (f[6], f[5], f[7]))
    t.remove_breakpoint(HF)
print("  dbg_cnt = %d" % t.read32(0x20000000))
print("  dbg_ccr = %s" % [t.read32(0x20000054+4*i) for i in range(3)])
if hit:
    print("  内存 @ dbg 附近: %s" % [hex(t.read32(0x20000054+4*i)) for i in range(3)])
s.close()
