#!/usr/bin/env python3
"""fswatch - Filesystem usage watcher with alerts."""
import os, argparse, time, json, sys

def get_mounts():
    mounts = []
    if sys.platform == 'darwin':
        import subprocess
        out = subprocess.check_output(['df', '-h'], text=True)
        for line in out.strip().split('\n')[1:]:
            parts = line.split()
            if len(parts) >= 6 and parts[0].startswith('/'):
                mounts.append({'device': parts[0], 'size': parts[1], 'used': parts[2],
                              'avail': parts[3], 'pct': parts[4], 'mount': parts[-1]})
    else:
        try:
            with open('/proc/mounts') as f:
                for line in f:
                    parts = line.split()
                    if parts[0].startswith('/dev'):
                        st = os.statvfs(parts[1])
                        total = st.f_blocks * st.f_frsize
                        free = st.f_bavail * st.f_frsize
                        used = total - free
                        pct = (used / total * 100) if total else 0
                        mounts.append({'device': parts[0], 'mount': parts[1],
                                      'total': total, 'used': used, 'free': free, 'pct': f"{pct:.0f}%"})
        except: pass
    return mounts

def main():
    p = argparse.ArgumentParser(description='Filesystem usage watcher')
    p.add_argument('-t', '--threshold', type=int, default=85, help='Alert threshold (%)')
    p.add_argument('-w', '--watch', action='store_true')
    p.add_argument('-i', '--interval', type=int, default=60)
    p.add_argument('-j', '--json', action='store_true')
    args = p.parse_args()

    def show():
        mounts = get_mounts()
        if args.json:
            print(json.dumps(mounts, indent=2)); return
        for m in mounts:
            pct_val = int(m['pct'].rstrip('%'))
            icon = '⚠️' if pct_val >= args.threshold else '✓'
            bar_len = 25
            filled = int(bar_len * pct_val / 100)
            bar = '█' * filled + '░' * (bar_len - filled)
            print(f"  {icon} {m['mount']:<20} [{bar}] {m['pct']:>4}  {m.get('avail','?'):>6} free")

    if args.watch:
        try:
            while True:
                print(f"\033[2J\033[H[{time.strftime('%H:%M:%S')}] Filesystem Usage (threshold: {args.threshold}%)\n")
                show()
                time.sleep(args.interval)
        except KeyboardInterrupt: pass
    else:
        show()

if __name__ == '__main__':
    main()
