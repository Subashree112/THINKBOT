"""Helper used by tests: actually run a code sample in the given language and return stdout."""
import os, shutil, subprocess, sys, tempfile


def available(lang):
    return {"python": True, "java": bool(shutil.which("javac") and shutil.which("java")),
            "c": bool(shutil.which("gcc")), "cpp": bool(shutil.which("g++"))}[lang]


def run_code(lang, code, timeout=30):
    """Compile (if needed) and run trusted, built-in sample code. Returns (ok, stdout_or_error)."""
    with tempfile.TemporaryDirectory() as d:
        try:
            if lang == "python":
                p = os.path.join(d, "main.py"); open(p, "w").write(code)
                r = subprocess.run([sys.executable, "-I", p], capture_output=True, text=True, timeout=timeout)
            elif lang == "java":
                open(os.path.join(d, "Main.java"), "w").write(code)
                c = subprocess.run(["javac", "Main.java"], cwd=d, capture_output=True, text=True, timeout=timeout)
                if c.returncode: return False, c.stderr
                r = subprocess.run(["java", "-cp", d, "Main"], capture_output=True, text=True, timeout=timeout)
            else:
                ext, cc = ("c", "gcc") if lang == "c" else ("cpp", "g++")
                src = os.path.join(d, f"main.{ext}"); open(src, "w").write(code)
                exe = os.path.join(d, "prog")
                c = subprocess.run([cc, src, "-o", exe, "-lm"], capture_output=True, text=True, timeout=timeout)
                if c.returncode: return False, c.stderr
                r = subprocess.run([exe], capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return False, "timeout"
        if r.returncode: return False, r.stderr
        return True, r.stdout


def norm(text):
    return "\n".join(line.rstrip() for line in text.strip().splitlines())
