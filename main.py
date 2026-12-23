# Run-length decoder, tuned for CPU time (incl. start-up): no `re`, only modules Python has
# already loaded (os) or built in (_operator), 3 big C-level passes instead of a Python loop.
import os
from _operator import mul  # built-in module: faster than str.__mul__ and costs no import

B = getattr(os, "O_BINARY", 0)


def main():
    d = os.getenv('MAKEFUN_INPUT_DIR') or '/input'
    o = os.getenv('MAKEFUN_OUTPUT_DIR') or '/output'
    name = os.listdir(d)[0]
    data = os.read(os.open(d + '/' + name, os.O_RDONLY | B), 1 << 20)
    # counts: turn every letter into a space, split on whitespace
    counts = data.translate(bytes.maketrans(b'abcdefghijklmnopqrstuvwxyz', b' ' * 26)).split()
    counts.append(b'1')  # pairs with the final LF, which stays in `letters`
    # letters: drop the digits, keep the LF
    letters = data.translate(None, b'0123456789').decode()
    out = ''.join(map(mul, letters, map(int, counts))).encode()
    fd = os.open(o + '/' + name[:-3] + '.out', os.O_WRONLY | os.O_CREAT | os.O_TRUNC | B, 0o644)
    while out:
        out = out[os.write(fd, out):]
    os._exit(0)  # the OS closes both files; skips interpreter shutdown


main()
