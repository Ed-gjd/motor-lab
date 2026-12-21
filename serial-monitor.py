#!/usr/bin/env python3
"""FOC 板串口监视器（Windows 侧，COM7 @115200）

用法：
    python motor-lab\\serial-monitor.py                 # 默认 COM7 115200
    python motor-lab\\serial-monitor.py --port COM7 --baud 115200
    python motor-lab\\serial-monitor.py --csv motor-lab\\log.csv

输出：每行带毫秒时间戳；同时落一份 CSV（时间, 原始行）。
Ctrl+C 退出。
"""
import argparse
import sys
import time

try:
    import serial
except ImportError:
    print("缺少 pyserial：先运行  python -m pip install pyserial")
    sys.exit(1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", default="COM7")
    ap.add_argument("--baud", type=int, default=115200)
    ap.add_argument("--csv", default="")
    ap.add_argument("--duration", type=float, default=0,
                    help="秒；到点自动退出，0=一直跑")
    args = ap.parse_args()

    try:
        ser = serial.Serial(args.port, args.baud, timeout=1)
    except Exception as e:
        print(f"打不开 {args.port}: {e}")
        print("排查：1) 端口是否被其他串口助手占用  2) 设备管理器里是否还有该 COM 口")
        sys.exit(2)

    csv_fp = open(args.csv, "w", encoding="utf-8") if args.csv else None
    if csv_fp:
        csv_fp.write("t_s,line\n")
    print(f"已连接 {args.port} @ {args.baud}，Ctrl+C 停止")
    t0 = time.time()
    n = 0
    try:
        while True:
            if args.duration and (time.time() - t0) >= args.duration:
                break
            raw = ser.readline()
            if not raw:
                continue
            line = raw.decode("utf-8", errors="replace").strip()
            if not line:
                continue
            ts = time.time() - t0
            print(f"[{ts:8.2f}s] {line}", flush=True)
            if csv_fp:
                csv_fp.write(f"{ts:.3f},{line}\n")
                csv_fp.flush()
            n += 1
    except KeyboardInterrupt:
        print(f"\n共收到 {n} 行")
    finally:
        ser.close()
        if csv_fp:
            csv_fp.close()


if __name__ == "__main__":
    main()
