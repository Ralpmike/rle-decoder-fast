# Read by main.py for a short line (up to a few hundred pairs), in main.py's names:
# loading struct would cost more than it saves, so decode pair by pair and exit.
counts = data.translate(bytes.maketrans(b'abcdefghijklmnopqrstuvwxyz', b' ' * 26)).split()
letters = data.translate(None, b'0123456789\n')
out = b''.join([bytes((c,)) * int(n) for c, n in zip(letters, counts)]) + b'\n'
while out:
    out = out[os.write(fd, out):]
os._exit(0)
