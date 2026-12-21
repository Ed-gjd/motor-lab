import sys, time
from pyocd.core.helpers import ConnectHelper
PACK = r"C:\Keil_v5\ARM\PACK\Keil\STM32F1xx_DFP\2.4.1"
s = ConnectHelper.session_with_chosen_probe(target_override="stm32f103c8", options={"pack": PACK})
s.open(); t = s.board.target
t.halt()
b = t.read32(0x40012C44)
t.write32(0x40012C44, b & ~0x8000)
t.resume()
print("MOE cleared: BDTR %#06x -> %#06x" % (b, t.read32(0x40012C44)))
s.close()
