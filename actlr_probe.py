import time
from pyocd.core.helpers import ConnectHelper
from pyocd.core.target import Target
PACK = r"C:\Keil_v5\ARM\PACK\Keil\STM32F1xx_DFP\2.4.1"
s = ConnectHelper.session_with_chosen_probe(target_override="stm32f103c8", options={"pack": PACK})
s.open()
t = s.board.target
t.reset_and_halt()
print("ACTLR after reset = %#010x" % t.read32(0xE000E008))
t.write32(0x40012C44, t.read32(0x40012C44) & ~0x8000)  # 顺手关 MOE, 别让电机发热
t.resume()
t0 = time.time()
while time.time() - t0 < 8:
    if t.get_state() == Target.State.HALTED:
        break
    time.sleep(0.02)
if t.get_state() != Target.State.HALTED:
    print("8s 没炸 pc=%#010x" % t.read_core_register("pc"))
else:
    sp = t.read_core_register("sp")
    print("HALT pc=%#010x sp=%#010x t=%.2fs" % (t.read_core_register("pc"), sp, time.time()-t0))
    print("ACTLR now = %#010x" % t.read32(0xE000E008))
    for n, v in zip(["r0","r1","r2","r3","r12","lr","pc","xpsr"], t.read_memory_block32(sp, 8)):
        print("  stacked %-5s = %#010x" % (n, v))
    cfsr = t.read32(0xE000ED28)
    print("  CFSR=%#010x HFSR=%#010x BFAR=%#010x MMFAR=%#010x" % (
        cfsr, t.read32(0xE000ED2C), t.read32(0xE000ED38), t.read32(0xE000ED34)))
    print("  PRECISERR=%s IMPRECISERR=%s BFARVALID=%s" % (
        bool(cfsr & (1<<9)), bool(cfsr & (1<<10)), bool(cfsr & (1<<15))))
s.close()
