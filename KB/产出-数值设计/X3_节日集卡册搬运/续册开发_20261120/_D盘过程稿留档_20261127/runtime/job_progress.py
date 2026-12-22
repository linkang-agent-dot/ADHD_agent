import psutil,json,time
for p in psutil.process_iter(['pid','name','cmdline','create_time']):
    args=p.info['cmdline'] or []
    if any('X3PrestigeMerge_Handbook_20261120' in a and a.endswith('.py') for a in args):
        try:
            io=p.io_counters();cpu=p.cpu_times()
            print(json.dumps({'pid':p.pid,'script':next(a.rsplit('\\',1)[-1] for a in args if a.endswith('.py')),'seconds':round(time.time()-p.create_time()),'cpu_seconds':round(cpu.user+cpu.system,1),'read_MB':round(io.read_bytes/1e6),'write_MB':round(io.write_bytes/1e6)}))
        except psutil.Error:pass
