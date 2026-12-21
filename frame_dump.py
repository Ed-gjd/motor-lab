import sys
from pyocd.core.helpers import ConnectHelper
PACK = r"C:\Keil_v5\ARM\PACK\Keil\STM32F1xx_DFP\2.4.1"
s = ConnectHelper.session_with_chosen_probe(target_override="stm32f103c8", options={"pack": PACK})
s.open()
t = s.board.target
print("state", t.get_state(), "pc=%#010x sp=%#010x" % (t.read_core_register("pc"), t.read_core_register("sp")))
sp = t.read_core_register("sp")
f = t.read_memory_block32(sp, 8)
for n, v in zip(["r0","r1","r2","r3","r12","lr","pc","xpsr"], f):
    print("  stacked %-5s = %#010x" % (n, v))
print("  CFSR=%#010x HFSR=%#010x SHCSR=%#010x MMFAR=%#010x BFAR=%#010x" % (
    t.read32(0xE000ED28), t.read32(0xE000ED2C), t.read32(0xE000ED24), t.read32(0xE000ED34), t.read32(0xE000ED38)))
for name, addr in [("htim1.Instance@0x20000190", 0x20000190)]:
    print("  %s = %#010x" % (name, t.read32(addr)))
s.close()
