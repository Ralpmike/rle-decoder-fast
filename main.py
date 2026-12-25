# Run-length decoder, tuned for CPU time (start-up included). Python compiles this file anew on
# every run, so it holds only the common path, in few statements: short lines go to short.py,
# and a stretch with a count above 20000 to big.py, each read only when it is needed.
import os
d = os.getenv('MAKEFUN_INPUT_DIR') or '/input'
name = os.listdir(d)[0]
data = os.read(os.open(d + '/' + name, 0), 1 << 20)
fd = os.open((os.getenv('MAKEFUN_OUTPUT_DIR') or '/output') + '/' + name[:-3] + '.out', 577, 420)  # 577: write, create, truncate; 420 = 0o644
if len(data) < 3000:
    exec(open(__file__[:-7] + 'short.py').read())  # a plain loop, without loading struct
from _struct import Struct
# "a3b2c1" -> letters to 's' -> "s3s2s1": from one 's' to the next is a struct field "3s"
# whose argument is a long run of that letter; packing copies its first 3 bytes.
f = data.translate(bytes.maketrans(b'abcdefghijklmnopqrstuvwxyz', b's' * 26), b'\n') + b's'
# The runs are handed to pack by a small code object built for each stretch: constant c is
# the run of letter c, so the bytecode is LOAD_CONST (83, 'S') then the letter, once a pair.
run = [None] * 97 + [bytes((c,)) * (20000 * (c in data)) for c in range(97, 123)]
code = compile('0', '', 'eval')
a = 0
end = len(f) - 1
while a < end:
    b = f.find(b"s", min(a + 3000, end))  # about 3 KB of the line, cut before a letter
    letters = data[a:b].translate(None, b'0123456789\n')
    n = len(letters)
    body = bytearray(b'S') * (2 * n)
    body[1::2] = letters
    run[0] = Struct(f[a + 1:b + 1]).pack
    # RESUME, LOAD_CONST 0 (pack), PUSH_NULL, the runs, CALL n (with its 3 cache entries), RETURN_VALUE
    out = eval(code.replace(co_code=b'\x95\x00S\x00"\x00' + body + bytes((71, n >> 8, 53, n & 255, 0, 0, 0, 0, 0, 0, 36, 0)),
                            co_consts=tuple(run), co_stacksize=n + 2))
    if b'\0' in out:
        exec(open(__file__[:-7] + 'big.py').read())  # a count above 20000 left NUL padding
    while out:
        out = out[os.write(fd, out):]
    a = b
os.write(fd, b'\n')
os._exit(0)  # the OS closes both files; skips interpreter shutdown
