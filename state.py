from pyocd.core.helpers import ConnectHelper
PACK = r"C:\Keil_v5\ARM\PACK\Keil\STM32F1xx_DFP\2.4.1"
s = ConnectHelper.session_with_chosen_probe(target_override="stm32f103c8", options={"pack": PACK})
with s:
    t = s.board.target
    t.halt()
    print("PC  =", hex(t.read_core_register("pc")))
    print("LR  =", hex(t.read_core_register("lr")))
    print("SP  =", hex(t.read_core_register("sp")))
    x = t.read_core_register("xpsr"); print("xPSR=", hex(x), "IPSR=", x & 0x1ff)
    print("CFSR=", hex(t.read32(0xE000ED28)), "HFSR=", hex(t.read32(0xE000ED2C)))
    print("dbg_stage =", t.read32(0x20000000))
    print("adc_irq   =", t.read32(0x20000008))
    t.resume()
