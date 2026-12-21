import time
from pyocd.core.helpers import ConnectHelper
from pyocd.core.target import Target
PACK = r"C:\Keil_v5\ARM\PACK\Keil\STM32F1xx_DFP\2.4.1"
s = ConnectHelper.session_with_chosen_probe(target_override="stm32f103c8", options={"pack": PACK})
s.open()
t = s.board.target
t.reset_and_halt()
# ACTLR(0xE000E008).DISDEFWBUF = bit1 : 禁用写缓冲 -> 总线错误变精确
actlr = t.read32(0xE000E008)
t.write32(0xE000E008, actlr | 0x2)
print("ACTLR %#010x -> %#010x" % (actlr, t.read32(0xE000E008)))
t.write32(0xE000ED28, 0xFFFFFFFF)   # 清 CFSR
HF = 0x08002C88
t.set_breakpoint(HF)
t.resume()
t0 = time.time()
while time.time() - t0 < 6:
    if t.get_state() == Target.State.HALTED:
        break
    time.sleep(0.02)
if t.get_state() != Target.State.HALTED:
    print("6s 内没炸 (pc=%#010x)" % t.read_core_register("pc"))
else:
    sp = t.read_core_register("sp")
    print("HALT pc=%#010x sp=%#010x after %.2fs" % (t.read_core_register("pc"), sp, time.time()-t0))
    names = ["r0","r1","r2","r3","r12","lr","pc","xpsr"]
    for n, v in zip(names, t.read_memory_block32(sp, 8)):
        print("  stacked %-5s = %#010x" % (n, v))
    cfsr = t.read32(0xE000ED28); hfsr = t.read32(0xE000ED2C)
    bfar = t.read32(0xE000ED38); mmfar = t.read32(0xE000ED34)
    print("  CFSR=%#010x HFSR=%#010x" % (cfsr, hfsr))
    print("  BFAR=%#010x (valid=%s)  MMFAR=%#010x" % (bfar, bool(cfsr & (1<<15)), mmfar))
    print("  PRECISERR=%s IMPRECISERR=%s IBUSERR=%s UNSTKERR=%s" % (
        bool(cfsr & (1<<9)), bool(cfsr & (1<<10)), bool(cfsr & 1), bool(cfsr & (1<<3))))
s.close()
