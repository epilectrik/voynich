"""Suspend or resume the PHASE_815 and PHASE_816 job trees (fit, calibration, locked runs, Q2): python pause816.py suspend|resume"""
import sys, time, psutil
act = sys.argv[1]
roots = [p for p in psutil.process_iter(['name', 'cmdline']) if p.info['name'] == 'python.exe'
         and any(x in ' '.join(p.info['cmdline'] or []) for x in ('fit815.py', 'cal816.py', 'run815.py', 'run816.py', 'q2_816.py'))]
procs = []
for r in roots:
    procs.append(r)
    procs += [c for c in r.children(recursive=True) if c.name() == 'python.exe']
for p in procs:
    try:
        p.suspend() if act == 'suspend' else p.resume()
    except Exception as e:
        print('fail', p.pid, e)
time.sleep(1)
print(time.strftime('%H:%M:%S'), act, [(p.pid, p.status()) for p in procs])
