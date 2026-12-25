# Read by main.py for a short line (up to a few hundred pairs), in main.py's names: loading
# struct would cost more than it saves, so decode pair by pair. A long run is written as one
# block of at most 64 KB named again and again in one writev, so no big buffer is touched.
counts = data.translate(bytes.maketrans(b'abcdefghijklmnopqrstuvwxyz', b' ' * 26)).split()
parts = []
for c, k in zip(data.translate(None, b'0123456789\n'), counts):
    k = int(k)
    p = bytes((c,)) * min(k, 65536)
    parts += [p] * (k >> 16)
    parts.append(p[:k & 65535])
parts.append(b'\n')
for i in range(0, len(parts), 1024):  # writev takes at most 1024 blocks
    part = parts[i:i + 1024]
    left = sum(map(len, part)) - os.writev(fd, part)
    if left:  # a short write: send the rest plainly
        rest = b''.join(part)[-left:]
        while rest:
            rest = rest[os.write(fd, rest):]
os._exit(0)
