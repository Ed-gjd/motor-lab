import time
from pyocd.core.helpers import ConnectHelper
from pyocd.core.target import Target
PACK = r"C:\Keil_v5\ARM\PACK\Keil\STM32F1xx_DFP\2.4.1"
CB = 0x08000E84          # HAL_ADCEx_InjectedConvCpltCallback
s = ConnectHelper.session_with_chosen_probe(target_override="stm32f103c8", options={"pack": PACK})
s.open(); t = s.board.target
t.reset_and_halt()
t.write32(0xE000ED28, 0xFFFFFFFF)
t.write32(0x40012C44, t.read32(0x40012C44) & ~0x8000)
t.set_breakpoint(CB)
t.resume()
for k in range(1, 4):
    t0 = time.time()
    while time.time()-t0 < 3:
        if t.get_state() == Target.State.HALTED: break
        time.sleep(0.005)
    print("停在第 %d 次控制中断入口, cnt=%d" % (k, t.read32(0x20000000)))
    if k < 3:
        t.resume()
t.remove_breakpoint(CB)
t.write32(0xE000ED28, 0xFFFFFFFF)
trace = []
bad = None
for i in range(6000):
    pc = t.read_core_register("pc")
    trace.append(pc)
    if len(trace) > 40: trace.pop(0)
    if t.read32(0xE000ED28) & 0x400:
        bad = i; break
    t.step()
print("单步 %d 步后 CFSR 置位: %s" % (len(trace) if bad is None else bad, bad is not None))
print("PC 轨迹(最后若干条):")
for p in trace[-25:]:
    print("   %#010x" % p)
s.close()
