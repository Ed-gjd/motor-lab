#!/usr/bin/env python3
"""事后尸检：不复位，直接看当前 CPU 状态 + 异常栈帧"""
from pyocd.core.helpers import ConnectHelper

PACK = r"C:\Keil_v5\ARM\PACK\Keil\STM32F1xx_DFP\2.4.1"
s = ConnectHelper.session_with_chosen_probe(target_override="stm32f103c8", options={"pack": PACK})
with s:
    t = s.board.target
    t.halt()
    pc = t.read_core_register("pc"); lr = t.read_core_register("lr")
    sp = t.read_core_register("sp"); xpsr = t.read_core_register("xpsr")
    print(f"PC  = {pc:#010x}")
    print(f"LR  = {lr:#010x}")
    print(f"SP  = {sp:#010x}")
    print(f"xPSR= {xpsr:#010x}  (IPSR={xpsr & 0x1ff})")
    # 异常栈帧在 EXC_RETURN 指向的位置；用 MSP 读 8 个字
    msp = t.read_core_register("msp")
    print(f"MSP = {msp:#010x}")
    base = sp if (xpsr & 0x1ff) else sp
    frame = t.read_memory_block32(sp, 8)
    for n, v in zip(["r0","r1","r2","r3","r12","lr","pc","xpsr"], frame):
        print(f"  stack@{sp:#010x}+ {n:4s} = {v:#010x}")
    cfsr = t.read32(0xE000ED28); hfsr = t.read32(0xE000ED2C)
    shcsr = t.read32(0xE000ED24); bfar = t.read32(0xE000ED38); mmfar = t.read32(0xE000ED34)
    print(f"CFSR ={cfsr:#010x}  HFSR={hfsr:#010x}  SHCSR={shcsr:#010x}")
    print(f"BFAR ={bfar:#010x}  MMFAR={mmfar:#010x}")
    print(f"dbg_stage = {t.read32(0x20000000)}")
    # VTOR / 向量表
    print(f"VTOR ={t.read32(0xE000ED08):#010x}")
    t.resume()
