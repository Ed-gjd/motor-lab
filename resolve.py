#!/usr/bin/env python3
"""把地址解析成 函数名+偏移。用法: python resolve.py 0x08004936 [0x...]"""
import re, sys
MAP = r"motor-lab\stm32_foc\MDK-ARM\stm32_foc_test\stm32_foc_test.map"
syms = []
pat = re.compile(r'^\s+(\S+)\s+0x([0-9a-fA-F]{8})\s+(Thumb Code|ARM Code|Code|Data|Number|Section)\s+(\d+)\s+(\S+)')
for line in open(MAP, encoding='utf-8', errors='replace'):
    m = pat.match(line)
    if m:
        name, addr, kind, size, obj = m.groups()
        syms.append((int(addr, 16), int(size), name, kind, obj))
syms.sort()
def resolve(addr):
    best = None
    for a, sz, name, kind, obj in syms:
        if a <= addr < a + max(sz, 1):
            best = (a, sz, name, kind, obj)
        elif a > addr:
            break
    if best:
        a, sz, name, kind, obj = best
        return f"{addr:#010x} -> {name} +{addr-a}  ({obj}, size {sz})"
    return f"{addr:#010x} -> ???"
for a in sys.argv[1:]:
    print(resolve(int(a, 16)))
