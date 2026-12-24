# Run-length decoder, tuned for CPU time (incl. start-up): no `re`, only modules Python has
# already loaded (os) or built in (_struct), 3 big C-level passes instead of a Python loop.
import os
from _struct import pack  # built-in module behind `struct`: no import cost

B = getattr(os, "O_BINARY", 0)


TO_S = bytes.maketrans(b'abcdefghijklmnopqrstuvwxyz', b's' * 26)
TO_ZERO = bytes.maketrans(b'0123456789', b'0' * 10)


def main():
    d = os.getenv('MAKEFUN_INPUT_DIR') or '/input'
    o = os.getenv('MAKEFUN_OUTPUT_DIR') or '/output'
    name = os.listdir(d)[0]
    data = os.read(os.open(d + '/' + name, os.O_RDONLY | B), 1 << 20)
    # The line "a3b2c1" with letters -> 's', minus its first byte, is "3s2s1"; add "ss" and it
    # is the struct format of fields 3s, 2s, 1s, 1s. An 's' field of width n copies the first
    # n bytes of its argument, so if the argument for a letter is that letter repeated at
    # least as often as any count, ONE pack() call writes every run (the last field is the LF).
    fmt = b'<' + data.translate(TO_S, b'\r\n')[1:] + b'ss'  # (a stray CR is ignored)
    letters = data.translate(None, b'0123456789\r\n')
    present = [c for c in range(97, 123) if c in letters]
    m = 20000  # covers nearly every count; a longer one shows up as NUL padding
    while True:
        run = [None] * 123
        for c in present:
            run[c] = bytes((c,)) * m
        out = pack(fmt, *map(run.__getitem__, letters), b'\n')
        if b'\0' not in out:
            break
        # some count is above m: find the longest count (in digits) and size the runs to it
        zeros = data.translate(TO_ZERO)
        k = 7
        while k > 1 and b'0' * k not in zeros:
            k -= 1
        m = min(10 ** k - 1, 1000000)  # no count is larger than this
    fd = os.open(o + '/' + name[:-3] + '.out', os.O_WRONLY | os.O_CREAT | os.O_TRUNC | B, 0o644)
    while out:
        out = out[os.write(fd, out):]
    os._exit(0)  # the OS closes both files; skips interpreter shutdown


main()
