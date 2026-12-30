"""Bound local Sage executions. This is not a security sandbox."""
import os
import signal
import subprocess
import threading


def run_sage(code, *, timeout=60, limit=65536):
    process = subprocess.Popen(["sage", "-c", code], stdout=subprocess.PIPE,
                               stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL,
                               start_new_session=os.name == "posix")
    output = bytearray()
    exceeded = threading.Event()

    def terminate():
        try:
            if os.name == "posix":
                os.killpg(process.pid, signal.SIGKILL)
            else:
                process.kill()
        except ProcessLookupError:
            pass

    def read():
        with process.stdout as stream:
            while True:
                chunk = stream.read1(4096)
                if not chunk:
                    return
                space = limit - len(output)
                output.extend(chunk[:space])
                if len(chunk) > space:
                    exceeded.set()
                    terminate()
                    return

    reader = threading.Thread(target=read, daemon=True)
    reader.start()
    try:
        process.wait(timeout=timeout)
    except subprocess.TimeoutExpired:
        terminate()
        process.wait()
        raise
    finally:
        reader.join(timeout=1)
    if exceeded.is_set():
        raise RuntimeError(f"Sage exceeded {limit} output bytes")
    return f"Sage exit {process.returncode}\n{output.decode('utf8', errors='replace')}"
