# Read by main.py, in main.py's names, when the stretch data[a:a + b] holds a count above the
# runs' length. The first time, lengthen the runs to 20000 (the longest count of the brief's long
# tail) and pack again; a count above that is decoded pair by pair (the stretch has ~1000 pairs).
if len(run[letters[0]]) < 20000:
    run[97:] = [bytes((c,)) * (20000 * (c in data)) for c in range(97, 123)]
    out = run[0](*map(run.__getitem__, letters))
if b'\0' in out:
    counts = data[a:a + b].translate(bytes.maketrans(b'abcdefghijklmnopqrstuvwxyz', b' ' * 26)).split()
    out = b''.join([bytes((c,)) * int(k) for c, k in zip(letters, counts)])
