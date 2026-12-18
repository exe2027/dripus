#!/usr/bin/env python3
import json, socket, sys
SOCK = '/tmp/dripus-fase2.sock'
def cmd(obj, timeout=120):
    s = socket.socket(socket.AF_UNIX)
    s.settimeout(timeout)
    s.connect(SOCK)
    f = s.makefile('rw')
    f.write(json.dumps(obj) + '\n'); f.flush()
    line = f.readline()
    s.close()
    return json.loads(line) if line else None
if __name__ == '__main__':
    print(json.dumps(cmd(json.loads(sys.argv[1])), indent=1)[:4000])
