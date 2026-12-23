import os
from _operator import mul

B = getattr(os, "O_BINARY", 0)


def main():
    d = os.environ.get('MAKEFUN_INPUT_DIR') or '/input'
    o = os.environ.get('MAKEFUN_OUTPUT_DIR') or '/output'
    name = os.listdir(d)[0]
    fd = os.open(d + '/' + name, os.O_RDONLY | B)
    data = os.read(fd, 1 << 20)
    os.close(fd)
    # counts: turn every letter into a space, split on whitespace
    counts = data.translate(bytes.maketrans(b'abcdefghijklmnopqrstuvwxyz', b' ' * 26)).split()
    counts.append(b'1')  # pairs with the final LF, which stays in `letters`
    # letters: drop the digits, keep the LF
    letters = data.translate(None, b'0123456789').decode()
    out = ''.join(map(mul, letters, map(int, counts))).encode()
    fd = os.open(o + '/' + name[:-3] + '.out', os.O_WRONLY | os.O_CREAT | os.O_TRUNC | B, 0o644)
    while out:
        out = out[os.write(fd, out):]
    os.close(fd)
    os._exit(0)


main()
