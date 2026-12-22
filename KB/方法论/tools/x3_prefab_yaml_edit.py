# -*- coding: utf-8 -*-
"""离线改 Unity prefab YAML 的小工具（不占 Unity）：按节点路径定位组件，改颜色 / 开关 / 换图 / 改尺寸。

用法（当库 import）:
    from x3_prefab_yaml_edit import Prefab
    p = Prefab(path)
    p.set_text_color('Root/SelectedPanel/Txt_SelDesc', '#432D1D')
    p.set_effect_enabled('Root/SelectedPanel/Txt_SelDesc', 'Outline', False)
    p.set_sprite('Root/SelectedPanel/Img_ProgBg', '<guid>')          # fileID 21300000
    p.set_rect('Root/SelectedPanel/Img_ProgBg', size=(674, 40))      # 也可 pos=(x,y) / offset_min / offset_max
    p.save()
路径 = 从 prefab 根节点名之后开始，用 '/' 连接（同 FindByFullPath）。每次定位断言唯一，找不到/多个直接抛错。
只做逐字段文本替换，不重排 YAML，diff 干净。改完仍需 Unity 里打开确认 + 实机截图，本工具不替代视觉验收。
"""
import re

OUTLINE = 'e19747de3f5aca642ab2be37e372fb86'
SHADOW = 'cfabb0440166ab443bba8876756fdfa9'
HDR = re.compile(r'^--- !u!(\d+) &(-?\d+).*$', re.M)


def _hex(c):
    c = c.lstrip('#')
    if len(c) == 6:
        c += 'FF'
    v = [int(c[i:i + 2], 16) / 255 for i in range(0, 8, 2)]
    return '{r: %s, g: %s, b: %s, a: %s}' % tuple(('%.3f' % x).rstrip('0').rstrip('.') if x not in (0, 1) else str(int(x)) for x in v)


class Prefab:
    def __init__(self, path):
        self.path = path
        self.raw = open(path, 'rb').read()
        self.txt = self.raw.decode('utf-8')
        self._index()

    def _index(self):
        self.docs = {}
        ms = list(HDR.finditer(self.txt))
        for i, m in enumerate(ms):
            end = ms[i + 1].start() if i + 1 < len(ms) else len(self.txt)
            self.docs[m.group(2)] = (m.group(1), m.end(), end)
        self.go_name, self.go_comps, self.tr_go, self.tr_parent = {}, {}, {}, {}
        for fid, (cls, s, e) in self.docs.items():
            b = self.txt[s:e]
            if cls == '1':
                nm = re.search(r'm_Name: (.*)', b)
                if not nm:  # 嵌套 prefab 的 stripped GameObject 没有 m_Name，跳过
                    continue
                self.go_name[fid] = nm.group(1).strip()
                self.go_comps[fid] = re.findall(r'component: \{fileID: (-?\d+)\}', b)
            elif cls in ('4', '224'):
                g = re.search(r'm_GameObject: \{fileID: (-?\d+)\}', b)
                if not g:
                    continue
                p = re.search(r'm_Father: \{fileID: (-?\d+)\}', b)
                self.tr_go[fid] = g.group(1)
                self.tr_parent[fid] = p.group(1) if p else '0'
        self.go_tr = {g: t for t, g in self.tr_go.items()}

    def _path(self, go):
        parts, t = [], self.go_tr.get(go)
        while t and t != '0' and t in self.tr_go:
            parts.append(self.go_name[self.tr_go[t]])
            t = self.tr_parent.get(t)
        return '/'.join(reversed(parts[:-1]))  # 去掉根节点名

    def go(self, path):
        hits = [g for g in self.go_name if self._path(g) == path]
        if len(hits) != 1:
            raise KeyError('%s: %d hits' % (path, len(hits)))
        return hits[0]

    def _comp(self, path, pred):
        hits = []
        for c in self.go_comps[self.go(path)]:
            cls, s, e = self.docs[c]
            if pred(cls, self.txt[s:e]):
                hits.append(c)
        if len(hits) != 1:
            raise KeyError('%s: component hits %d' % (path, len(hits)))
        return hits[0]

    def _sub(self, fid, pattern, repl):
        cls, s, e = self.docs[fid]
        body = self.txt[s:e]
        nb, n = re.subn(pattern, repl, body, count=1, flags=re.M)
        if n != 1:
            raise ValueError('pattern not found: %s' % pattern)
        self.txt = self.txt[:s] + nb + self.txt[e:]
        self._index()

    def _text(self, path):
        return self._comp(path, lambda c, b: c == '114' and 'm_FontData' in b)

    def _image(self, path):
        return self._comp(path, lambda c, b: c == '114' and 'm_Sprite' in b)

    def set_text_color(self, path, hexcolor):
        self._sub(self._text(path), r'^(  m_Color: )\{[^}]*\}', r'\g<1>' + _hex(hexcolor))

    def set_image_color(self, path, hexcolor):
        self._sub(self._image(path), r'^(  m_Color: )\{[^}]*\}', r'\g<1>' + _hex(hexcolor))

    def set_font_size(self, path, size):
        self._sub(self._text(path), r'^(    m_FontSize: )\d+', r'\g<1>%d' % size)

    def set_effect_enabled(self, path, kind, on):
        g = OUTLINE if kind == 'Outline' else SHADOW
        fid = self._comp(path, lambda c, b: c == '114' and g in b)
        self._sub(fid, r'^(  m_Enabled: )\d', r'\g<1>%d' % (1 if on else 0))

    def set_effect_color(self, path, kind, hexcolor, distance=None):
        g = OUTLINE if kind == 'Outline' else SHADOW
        fid = self._comp(path, lambda c, b: c == '114' and g in b)
        self._sub(fid, r'^(  m_EffectColor: )\{[^}]*\}', r'\g<1>' + _hex(hexcolor))
        if distance:
            self._sub(fid, r'^(  m_EffectDistance: )\{[^}]*\}', r'\g<1>{x: %s, y: %s}' % distance)

    def add_effect(self, path, kind, hexcolor, distance=(1, -1), enabled=True):
        """给节点新挂 Outline/Shadow：新 fileID 的 MonoBehaviour 追加到文件尾 + 挂进 GameObject.m_Component 表尾（Unity 打开后照常识别）。"""
        import random
        go = self.go(path)
        g = OUTLINE if kind == 'Outline' else SHADOW
        if any(g in self.txt[self.docs[c][1]:self.docs[c][2]] for c in self.go_comps[go]):
            raise ValueError('%s already has %s' % (path, kind))
        fid = str(random.randint(10 ** 17, 9 * 10 ** 18))
        while fid in self.docs:
            fid = str(random.randint(10 ** 17, 9 * 10 ** 18))
        doc = ('--- !u!114 &%s\nMonoBehaviour:\n  m_ObjectHideFlags: 0\n  m_CorrespondingSourceObject: {fileID: 0}\n'
               '  m_PrefabInstance: {fileID: 0}\n  m_PrefabAsset: {fileID: 0}\n  m_GameObject: {fileID: %s}\n  m_Enabled: %d\n'
               '  m_EditorHideFlags: 0\n  m_Script: {fileID: 11500000, guid: %s, type: 3}\n  m_Name: \n  m_EditorClassIdentifier: \n'
               '  m_EffectColor: %s\n  m_EffectDistance: {x: %s, y: %s}\n  m_UseGraphicAlpha: 1\n') % (
            fid, go, 1 if enabled else 0, g, _hex(hexcolor), _n(distance[0]), _n(distance[1]))
        cls, s, e = self.docs[go]
        body = self.txt[s:e]
        last = list(re.finditer(r'^  - component: \{fileID: -?\d+\}\n', body, flags=re.M))[-1]
        body = body[:last.end()] + '  - component: {fileID: %s}\n' % fid + body[last.end():]
        self.txt = self.txt[:s] + body + self.txt[e:]
        if not self.txt.endswith('\n'):
            self.txt += '\n'
        self.txt += doc
        self._index()
        return fid

    def add_component(self, path, script_guid, fields):
        """给节点新挂任意 MonoBehaviour（如 AspectRatioFitter guid 86710e43de46f6f4bac7c8e50813a599）。
        fields = 组件自身字段的 YAML 行（不含公共头），例如 '  m_AspectMode: 4\\n  m_AspectRatio: 1.3333\\n'。"""
        import random
        go = self.go(path)
        fid = str(random.randint(10 ** 17, 9 * 10 ** 18))
        while fid in self.docs:
            fid = str(random.randint(10 ** 17, 9 * 10 ** 18))
        doc = ('--- !u!114 &%s\nMonoBehaviour:\n  m_ObjectHideFlags: 0\n  m_CorrespondingSourceObject: {fileID: 0}\n'
               '  m_PrefabInstance: {fileID: 0}\n  m_PrefabAsset: {fileID: 0}\n  m_GameObject: {fileID: %s}\n  m_Enabled: 1\n'
               '  m_EditorHideFlags: 0\n  m_Script: {fileID: 11500000, guid: %s, type: 3}\n  m_Name: \n  m_EditorClassIdentifier: \n%s') % (
            fid, go, script_guid, fields)
        cls, s, e = self.docs[go]
        body = self.txt[s:e]
        last = list(re.finditer(r'^  - component: \{fileID: -?\d+\}\n', body, flags=re.M))[-1]
        body = body[:last.end()] + '  - component: {fileID: %s}\n' % fid + body[last.end():]
        self.txt = self.txt[:s] + body + self.txt[e:]
        if not self.txt.endswith('\n'):
            self.txt += '\n'
        self.txt += doc
        self._index()
        return fid

    def reparent(self, child_path, new_parent_path):
        """把节点挪到另一个父节点下（追加为最后一个子节点）：改 child 的 m_Father + 两边父节点的 m_Children 表。"""
        ct = self.go_tr[self.go(child_path)]
        old_p = self.tr_parent[ct]
        np_ = self.go_tr[self.go(new_parent_path)]
        cls, s, e = self.docs[old_p]
        body = self.txt[s:e]
        nb, n = re.subn(r'^  - \{fileID: %s\}\n' % ct, '', body, count=1, flags=re.M)
        if n != 1:
            raise ValueError('child not in old parent m_Children')
        self.txt = self.txt[:s] + nb + self.txt[e:]
        self._index()
        cls, s, e = self.docs[np_]
        body = self.txt[s:e]
        if re.search(r'^  m_Children: \[\]', body, flags=re.M):
            nb = re.sub(r'^  m_Children: \[\]\n', '  m_Children:\n  - {fileID: %s}\n' % ct, body, count=1, flags=re.M)
        else:
            m = re.search(r'^  m_Children:\n((?:  - \{fileID: -?\d+\}\n)*)', body, flags=re.M)
            nb = body[:m.end()] + '  - {fileID: %s}\n' % ct + body[m.end():]
        self.txt = self.txt[:s] + nb + self.txt[e:]
        self._index()
        self._sub(ct, r'^(  m_Father: )\{fileID: -?\d+\}', r'\g<1>{fileID: %s}' % np_)

    def clone_go(self, src_path, new_parent_path, new_name, index=None):
        """复制一个「无子节点」的简单 UI 节点（GameObject + RectTransform + 其全部组件），挂到新父节点下。
        新 fileID 随机生成，组件内 m_GameObject 指向新 GO；index=None 追加到末尾，否则插到父节点 m_Children 第 index 位。
        用途：给模板格加一层品质框/装饰图等（11-17 远航赛任务格 Img_Frame）。返回新 GameObject fileID。"""
        import random
        def nid():
            f = str(random.randint(10 ** 17, 9 * 10 ** 18))
            while f in self.docs:
                f = str(random.randint(10 ** 17, 9 * 10 ** 18))
            return f
        sg = self.go(src_path)
        st = self.go_tr[sg]
        cls, s, e = self.docs[st]
        if not re.search(r'^  m_Children: \[\]', self.txt[s:e], flags=re.M):
            raise ValueError('clone_go 只支持无子节点的源节点')
        ng, mapping = nid(), {}
        mapping[sg] = ng
        for c in self.go_comps[sg]:
            mapping[c] = nid()
        np_ = self.go_tr[self.go(new_parent_path)]
        out = []
        for old in [sg] + self.go_comps[sg]:
            cls, s, e = self.docs[old]
            body = self.txt[s:e]
            for o, n in mapping.items():
                body = re.sub(r'\{fileID: %s\}' % o, '{fileID: %s}' % n, body)
            if old == sg:
                body = re.sub(r'^(  m_Name: ).*$', r'\g<1>' + new_name, body, count=1, flags=re.M)
            if old == st:
                body = re.sub(r'^(  m_Father: )\{fileID: -?\d+\}', r'\g<1>{fileID: %s}' % np_, body, count=1, flags=re.M)
            hdr = self.txt[self.txt.rfind('\n', 0, s - 1) + 1:s].strip()
            hdr = re.sub(r'&-?\d+', '&' + mapping[old], hdr)
            out.append(hdr + body if body.startswith('\n') else hdr + '\n' + body.lstrip('\n'))
        if not self.txt.endswith('\n'):
            self.txt += '\n'
        self.txt += ''.join(o if o.endswith('\n') else o + '\n' for o in out)
        self._index()
        nt = mapping[st]
        cls, s, e = self.docs[np_]
        body = self.txt[s:e]
        if re.search(r'^  m_Children: \[\]', body, flags=re.M):
            nb = re.sub(r'^  m_Children: \[\]\n', '  m_Children:\n  - {fileID: %s}\n' % nt, body, count=1, flags=re.M)
        else:
            m = re.search(r'^  m_Children:\n((?:  - \{fileID: -?\d+\}\n)*)', body, flags=re.M)
            items = re.findall(r'  - \{fileID: -?\d+\}\n', m.group(1))
            items.insert(len(items) if index is None else index, '  - {fileID: %s}\n' % nt)
            nb = body[:m.start(1)] + ''.join(items) + body[m.end(1):]
        self.txt = self.txt[:s] + nb + self.txt[e:]
        self._index()
        return ng

    def set_active(self, path, on):
        """GameObject.m_IsActive 开关（节点保留，只是默认不显示）。"""
        self._sub(self.go(path), r'^(  m_IsActive: )\d', r'\g<1>%d' % (1 if on else 0))

    def set_sprite(self, path, guid, image_type=None):
        fid = self._image(path)
        self._sub(fid, r'^(  m_Sprite: )\{[^}]*\}', r'\g<1>{fileID: 21300000, guid: %s, type: 3}' % guid)
        if image_type is not None:
            self._sub(fid, r'^(  m_Type: )\d', r'\g<1>%d' % image_type)

    def set_rect(self, path, size=None, pos=None, offset_min=None, offset_max=None):
        """RectTransform：size/pos 改 m_SizeDelta/m_AnchoredPosition；offset_* 换算到 SizeDelta+AnchoredPosition（锚点拉伸时用）。"""
        t = self.go_tr[self.go(path)]
        if offset_min is not None and offset_max is not None:
            (x0, y0), (x1, y1) = offset_min, offset_max
            size = (x1 - x0, y1 - y0)
            pos = ((x0 + x1) / 2, (y0 + y1) / 2)  # pivot 0.5 时成立
        if size is not None:
            self._sub(t, r'^(  m_SizeDelta: )\{[^}]*\}', r'\g<1>{x: %s, y: %s}' % tuple(_n(v) for v in size))
        if pos is not None:
            self._sub(t, r'^(  m_AnchoredPosition: )\{[^}]*\}', r'\g<1>{x: %s, y: %s}' % tuple(_n(v) for v in pos))

    def set_anchor(self, path, amin=None, amax=None, pivot=None):
        """RectTransform 锚点/轴心（11-17 远航赛第五轮加）：改锚后记得同步 set_rect 的 size/pos（数值按新锚解释）。"""
        t = self.go_tr[self.go(path)]
        for key, v in (('m_AnchorMin', amin), ('m_AnchorMax', amax), ('m_Pivot', pivot)):
            if v is not None:
                self._sub(t, r'^(  %s: )\{[^}]*\}' % key, r'\g<1>{x: %s, y: %s}' % tuple(_n(x) for x in v))

    def set_comp_field(self, path, script_guid, field, value, indent=2):
        """按脚本 guid 找组件，改任一字段的整行值（如 HLG m_Spacing、Text m_FontStyle、BetterOutline m_EffectColor）。
        indent=4 用于 m_FontData 下的子字段。value 原样写入（颜色可传 _hex('#RRGGBBAA')）。"""
        fid = self._comp(path, lambda c, b: c == '114' and script_guid in b)
        self._sub(fid, r'^(%s%s: ).*$' % (' ' * indent, field), r'\g<1>' + str(value).replace('\\', '\\\\'))

    def child_index(self, path):
        """节点在父节点 m_Children 里的序号（clone_go(index=) 插队用）。"""
        t = self.go_tr[self.go(path)]
        p = self.tr_parent[t]
        cls, s, e = self.docs[p]
        ids = re.findall(r'^  - \{fileID: (-?\d+)\}', re.search(r'^  m_Children:\n((?:  - \{fileID: -?\d+\}\n)*)', self.txt[s:e], flags=re.M).group(1), flags=re.M)
        return ids.index(t)

    def save(self):
        data = self.txt.encode('utf-8')
        if self.raw.startswith(b'\xef\xbb\xbf') and not data.startswith(b'\xef\xbb\xbf'):
            data = b'\xef\xbb\xbf' + data
        open(self.path, 'wb').write(data)


def _n(v):
    return str(int(v)) if float(v).is_integer() else str(v)
