import time
from pyocd.core.helpers import ConnectHelper
PACK = r"C:\Keil_v5\ARM\PACK\Keil\STM32F1xx_DFP\2.4.1"
s = ConnectHelper.session_with_chosen_probe(target_override="stm32f103c8", options={"pack": PACK})
with s:
    t = s.board.target
    for i in range(10):
        t.halt()
        pc = t.read_core_register("pc"); sp = t.read_core_register("sp")
        st = t.read32(0x20000000); irq = t.read32(0x20000008)
        print(f"#{i} PC={pc:#010x} SP={sp:#010x} dbg_stage={st} irq={irq}")
        t.resume()
        time.sleep(0.15)
