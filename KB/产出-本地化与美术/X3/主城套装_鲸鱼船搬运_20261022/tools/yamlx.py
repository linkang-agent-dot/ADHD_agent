import re, collections
def split(t):
    head, *ds = re.split(r'(?m)^(?=--- !u!)', t)
    out = collections.OrderedDict()
    for d in ds:
        m = re.match(r'--- !u!(\d+) &(-?\d+)', d); out[m.group(2)] = [m.group(1), d]
    return head, out
def root(docs):
    tf = [k for k, (c, b) in docs.items() if c == '4' and 'm_Father: {fileID: 0}' in b][0]
    go = re.search(r'm_GameObject: \{fileID: (-?\d+)', docs[tf][1]).group(1)
    return tf, go
def kids(docs, tf):
    body = docs[tf][1].split('m_Children:')[1].split('m_Father')[0]
    return re.findall(r'- \{fileID: (-?\d+)\}', body)
def name_of_tf(docs, tf):
    m = re.search(r'm_GameObject: \{fileID: (-?\d+)', docs[tf][1])
    if not m or m.group(1) not in docs: return '(stripped)'
    return re.search(r'm_Name: (.*)', docs[m.group(1)][1]).group(1).strip()
def comps(docs, go):
    return re.findall(r'component: \{fileID: (-?\d+)\}', docs[go][1])
