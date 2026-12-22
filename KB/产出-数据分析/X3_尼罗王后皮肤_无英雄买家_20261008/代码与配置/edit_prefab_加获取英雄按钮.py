import io,re,random,sys
src,dst=sys.argv[1],sys.argv[2]
t=io.open(src,encoding='utf-8',newline='').read()
assert '\r' not in t
ids=set(re.findall(r'&(\d+)',t))
def nid():
    while True:
        v=str(random.randint(10**18,9*10**18))
        if v not in ids: ids.add(v); return v
BTN_GO='8769219103468203615'; BTN_RT='1114639654222122337'; OK_PI='1287655289240638675'; OK_RT='4527983787220607102'
SRC_GUID='b1ca6c4dc2dc6db40b991ee2a7b368d7'
blocks=re.split(r'(?=^--- !u!)',t,flags=re.M)
def find(hdr):
    r=[i for i,b in enumerate(blocks) if b.startswith(hdr)]; assert len(r)==1,hdr; return r[0]
iGO=find(f'--- !u!1 &{BTN_GO}\n'); iRT=find(f'--- !u!224 &{BTN_RT}\n'); iPI=find(f'--- !u!1001 &{OK_PI}\n'); iST=find(f'--- !u!224 &{OK_RT} stripped\n')
assert 'm_Name: Btn\n' in blocks[iGO] and 'UIBtnObtainHero' not in t
HLG,PI,ST=nid(),nid(),nid()
# 1) Btn 加 HorizontalLayoutGroup
old='  m_Component:\n  - component: {fileID: %s}\n'%BTN_RT
assert blocks[iGO].count(old)==1
blocks[iGO]=blocks[iGO].replace(old,old+'  - component: {fileID: %s}\n'%HLG)
# 2) Btn 子节点：新按钮在左，确定在右
old='  m_Children:\n  - {fileID: %s}\n'%OK_RT
assert blocks[iRT].count(old)==1
blocks[iRT]=blocks[iRT].replace(old,'  m_Children:\n  - {fileID: %s}\n  - {fileID: %s}\n'%(ST,OK_RT))
# 3) 复制按钮 PrefabInstance
pi=blocks[iPI].replace(f'&{OK_PI}\n',f'&{PI}\n',1)
assert pi.count('      value: UIBtnUse\n')==1
pi=pi.replace('      value: UIBtnUse\n','      value: UIBtnObtainHero\n')
add=('    - target: {fileID: 5627359795803594431, guid: %s,\n        type: 3}\n      propertyPath: languageKey\n      value: Text_Hero_Sell_Event_Need\n      objectReference: {fileID: 0}\n'
     '    - target: {fileID: 6077102145485921542, guid: %s,\n        type: 3}\n      propertyPath: m_IsActive\n      value: 0\n      objectReference: {fileID: 0}\n')%(SRC_GUID,SRC_GUID)
assert pi.count('    m_RemovedComponents: []\n')==1
pi=pi.replace('    m_RemovedComponents: []\n',add+'    m_RemovedComponents: []\n')
st=blocks[iST].replace(f'&{OK_RT} stripped\n',f'&{ST} stripped\n',1).replace(f'm_PrefabInstance: {{fileID: {OK_PI}}}',f'm_PrefabInstance: {{fileID: {PI}}}')
assert f'fileID: {PI}' in st
hlg=('--- !u!114 &%s\nMonoBehaviour:\n  m_ObjectHideFlags: 0\n  m_CorrespondingSourceObject: {fileID: 0}\n  m_PrefabInstance: {fileID: 0}\n  m_PrefabAsset: {fileID: 0}\n'
     '  m_GameObject: {fileID: %s}\n  m_Enabled: 1\n  m_EditorHideFlags: 0\n  m_Script: {fileID: 11500000, guid: 30649d3a9faa99c48a7b1166b86bf2a0, type: 3}\n  m_Name: \n  m_EditorClassIdentifier: \n'
     '  m_Padding:\n    m_Left: 0\n    m_Right: 0\n    m_Top: 0\n    m_Bottom: 0\n  m_ChildAlignment: 4\n  m_Spacing: 60\n  m_ChildForceExpandWidth: 0\n  m_ChildForceExpandHeight: 0\n'
     '  m_ChildControlWidth: 0\n  m_ChildControlHeight: 0\n  m_ChildScaleWidth: 0\n  m_ChildScaleHeight: 0\n  m_ReverseArrangement: 0\n')%(HLG,BTN_GO)
blocks.insert(iRT+1,hlg)
blocks.append(pi if pi.endswith('\n') else pi+'\n'); blocks.append(st)
out=''.join(blocks)
io.open(dst,'w',encoding='utf-8',newline='').write(out)
print('HLG',HLG,'PI',PI,'ST',ST)
