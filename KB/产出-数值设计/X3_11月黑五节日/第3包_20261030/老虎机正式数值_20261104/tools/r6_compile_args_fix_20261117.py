import io, os
a = [l.rstrip('\n') for l in io.open(r'D:/x3slot_r6/compile_args.txt', encoding='utf-8')]
out = []
i = 0
while i < len(a):
    k, v = a[i], a[i + 1]
    i += 2
    if k == '--add':
        rel = v.replace(os.sep, '/').replace(chr(92), '/').split('client/Assets/Scripts/')[-1]
        if os.path.exists(os.path.join(r'C:/x3-project/client/Assets/Scripts', rel)):
            out += ['--overlay', rel + '=' + v]
            continue
    out += [k, v]
io.open(r'D:/x3slot_r6/compile_args2.txt', 'w', encoding='utf-8').write('\n'.join(out) + '\n')
print(len(out), sum(1 for x in out if x == '--add'), 'adds')
