# Read by main.py, in main.py's names, when the stretch data[a:b] holds a count above 20000:
# pack it again with runs as long as the longest count the line can hold.
zeros = data.translate(bytes.maketrans(b'0123456789', b'0' * 10))
k = 7
while k > 1 and b'0' * k not in zeros:
    k -= 1
big = min(10 ** k - 1, 1000000)
letters = data[a:b].translate(None, b'0123456789\n')
long = [None] * 123
for c in set(letters):
    long[c] = bytes((c,)) * big
out = Struct(f[a + 1:b + 1]).pack(*map(long.__getitem__, letters))
