# Run-length decoder, tuned for CPU time (incl. start-up): no `re`, no Python loop per pair.
# Short lines: a plain loop (no module to load). Long lines: the struct packer expands
# every run in C, one stretch of the line at a time so its memory is reused.
import os

B = getattr(os, "O_BINARY", 0)  # Windows only: keep bytes as they are


def main():
    d = os.getenv('MAKEFUN_INPUT_DIR') or '/input'
    o = os.getenv('MAKEFUN_OUTPUT_DIR') or '/output'
    name = os.listdir(d)[0]
    data = os.read(os.open(d + '/' + name, os.O_RDONLY | B), 1 << 20)
    fd = os.open(o + '/' + name[:-3] + '.out', os.O_WRONLY | os.O_CREAT | os.O_TRUNC | B, 0o644)
    w = os.write
    if len(data) < 3000:
        # short line (up to a few hundred pairs): loading struct would cost more than it saves
        counts = data.translate(bytes.maketrans(b'abcdefghijklmnopqrstuvwxyz', b' ' * 26)).split()
        letters = data.translate(None, b'0123456789\r\n')
        out = b''.join([bytes((c,)) * int(n) for c, n in zip(letters, counts)]) + b'\n'
        while out:
            out = out[w(fd, out):]
        os._exit(0)

    from _struct import Struct
    from _operator import itemgetter  # built in: picks every run in one C call
    # "a3b2c1" -> letters to 's' -> "s3s2s1": from one 's' to the next is a struct field
    # "3s" whose argument is a long run of that letter; packing copies its first 3 bytes.
    f = data.translate(bytes.maketrans(b'abcdefghijklmnopqrstuvwxyz', b's' * 26), b'\r\n') + b's'
    run = [b''] * 123  # index 10 (LF): an empty extra argument, so itemgetter always gives a tuple
    for c in range(97, 123):
        if c in data:
            run[c] = bytes((c,)) * 20000  # covers nearly every count; a longer one leaves NUL padding
    find = f.find
    a = 0
    end = len(f) - 1
    while a < end:
        b = find(b's', a + 8192)  # a stretch of about 8 KB of the line, cut before a letter
        if b < 0:
            b = end
        letters = data[a:b].translate(None, b'0123456789\r\n')
        # Struct() is not cached, unlike struct.pack, so each stretch's memory is freed and reused
        out = Struct(f[a + 1:b + 1] + b'0s').pack(*itemgetter(*letters, 10)(run))
        if b'\0' in out:
            # a count above 20000 here: size the runs to the longest count the line can hold
            zeros = data.translate(bytes.maketrans(b'0123456789', b'0' * 10))
            k = 7
            while k > 1 and b'0' * k not in zeros:
                k -= 1
            big = min(10 ** k - 1, 1000000)
            long = [None] * 123
            for c in set(letters):
                long[c] = bytes((c,)) * big
            out = Struct(f[a + 1:b + 1]).pack(*map(long.__getitem__, letters))
        while out:
            out = out[w(fd, out):]
        a = b
    w(fd, b'\n')
    os._exit(0)  # the OS closes both files; skips interpreter shutdown


main()
