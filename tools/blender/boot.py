"""Entry point used by run.ps1: sends all output to a log file (the Store launcher
has no console) and runs the requested script with this folder importable."""
import sys, os, traceback, time
log = open(os.environ["SS_LOG"], "w", buffering=1, encoding="utf8")
sys.stdout = sys.stderr = log
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.dont_write_bytecode = True
rest = sys.argv[sys.argv.index("--") + 1:]
sys.argv = rest
t = time.time()
try:
    exec(compile(open(rest[0], encoding="utf8").read(), rest[0], "exec"), {"__name__": "__main__", "__file__": rest[0]})
    print("OK %.1fs" % (time.time() - t))
except BaseException:
    traceback.print_exc()
    log.flush()
    os._exit(1)
