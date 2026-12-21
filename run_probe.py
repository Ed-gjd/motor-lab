import time
from pyocd.core.helpers import ConnectHelper
from pyocd.core.target import Target
PACK = r"C:\Keil_v5\ARM\PACK\Keil\STM32F1xx_DFP\2.4.1"
s = ConnectHelper.session_with_chosen_probe(target_override="stm32f103c8", options={"pack": PACK})
s.open()
t = s.board.target
t.reset_and_halt()
print("ACTLR@reset = %#010x" % t.read32(0xE000E008))
t.resume()
time.sleep(3)
print("3s 后 hw ACTLR = %#010x" % t.read32(0xE000E008))
print("3s 后状态 = %s" % t.get_state())
s.close()
