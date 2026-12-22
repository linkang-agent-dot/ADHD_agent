"""Check Valentine title config against observed UI and request sources; no runtime claims."""
import csv
import json
from datetime import datetime
from pathlib import Path

BASE = Path('D:/gamelab_cache/tiles_survive/probe_20261116')
OUT = Path(__file__).resolve().parent.parent / 'TilesSurvive'

def rows(name):
    with (BASE / 'tables' / (name + '.csv')).open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))

def code(name):
    return (BASE / 'code' / (name + '.lua')).read_text(encoding='utf-8')

def excerpt(text, start, end):
    return text[text.index(start):text.index(end, text.index(start))]

lang = json.loads((BASE / 'lang/zh-CN.json').read_text(encoding='utf-8'))
all_dress = rows('dress_up_main')
dress = next(r for r in all_dress if r['Id'] == 'title_chief_achievement_2026valentine')
item = next(r for r in rows('itemlist') if r['InternalId'] == '209426')
assert item['Para1'] == dress['Id'] and dress['InternalId'] == '29200622'
assert json.loads(dress['Item']) == [209426] and dress['WordMax'] == '9'
assert sum(r['WordMax'] not in ('', '0') for r in all_dress) == 1
suffix_keys = json.loads(dress['WordPhrase'])
suffixes = [lang[k] for k in suffix_keys]
assert suffixes == ['宝贝', '甜心', '饲养员', '老板', '骑士', '国王', '王后', '守卫', '太阳', '玫瑰']
text = code('customizedtitletextpopupuimediator')
check = code('customizedtitlecheckpopupuimediator')
select = code('customizedtitleselectpopupuimediator')
cell = code('customizedtitleselectcell')
contacts = code('nametitlegivecontactscomponent')
send = code('dressupsendcustomdressupparameter')
reset = code('dressupresetcustomdressuptextparameter')
assert 'self.curCharCount = #val' in text and 'self.curCharCount = #self.curInputStr' in text
assert 'self.curCharCount <= self._config.WordMax' in text
assert 'self.filterList = temp.WordPhrase' in text and 'self.filterList[chooseIndex + 1]' in text
assert 'PlayerCheckTextParameter.new()' in text and 'param.Args.text = val' in text
assert 'string.find(self.curInputStr, "^%s+")' in text and 'string.find(self.curInputStr, "%s+$")' in text
assert 'param.Args.amount = 1' in check and 'param.Args.i_item = self._config.Item[1]' in check
assert 'param.Args.to_uid = self._playerInfo.uid' in check and 'param.Args.i_item_id' in check
assert 'self.METHOD = "SendCustomDressUp"' in send and 'self.METHOD = "ResetCustomDressUpText"' in reset
assert 'GetAllAllianceMembers' in contacts and 'GetContactListByPowerSort(FRIEND)' in contacts
assert 'param.uid = data.uid' in contacts and 'UINameConstant.CustomizedTitleTextPopupUIMediator' in contacts
assert 'self.curSelect = data.index' in select and 'param.Args.index = tonumber(self.curSelect)' in select
assert 'string.format("%s%s",self._info.text,I18N(self._info.word_key))' in cell
assert 'self._reCustomObj:SetVisible((not self._info.text) or self._info.text == "")' in cell
proof = {
    'at': datetime.now().astimezone().isoformat(timespec='seconds'), 'result': 'PASS',
    'scope': 'static config/UI/request checks only; server execution and text bridge untested',
    'dress_row': dress, 'dress_table_rows': len(all_dress), 'suffix_keys': suffix_keys,
    'suffixes_zh': suffixes, 'word_max': 9,
    'count_semantics': 'Lua #string counts bytes, not Unicode characters; actual bridge and native input control untested',
    'lua_reference': 'https://www.lua.org/manual/5.4/manual.html#3.4.7',
    'input_check': excerpt(text, 'function CustomizedTitleTextPopupUIMediator:OnNameInputCheck', '--字符检查回调'),
    'confirm_gate': excerpt(text, 'function CustomizedTitleTextPopupUIMediator:RefreshConfirmBtn', '--================================================================================================================'),
    'confirm_requests': excerpt(check, 'function CustomizedTitleCheckPopupUIMediator:OnConfirmBtnClick', '--================================================================================================================'),
    'reset_request_ui': excerpt(text, '    if self.isRule and self.CurChooseIndex then\n        if self._param.isReCustom', '--================================================================================================================'),
    'recipient_tabs': ['alliance members except self', 'friends except self'],
    'recipient_limit_text': lang['dress_up_title_outlook_customize_present_fail_toast'] if 'dress_up_title_outlook_customize_present_fail_toast' in lang else {k:v for k,v in lang.items() if 'customize' in k and 'present_fail' in k},
    'retained_unrelated_source': 'nametitlegiftselectconfirmuimediator.lua declares GiftSelectConfirmUIMediator/GiveGiftList, not this title confirmation',
    'limitations': [
        'WordMax9 limits the entered prefix in observed Lua checks, not number of active titles or gifts',
        'native ValidatedInputField maxInputCount semantics/bridge encoding/runtime acceptance untested; do not claim nine Chinese characters',
        'self-use request amount1 does not prove server deduction or gift consumption quantity',
        'gift recipient cap numeric value and registration rules unresolved; toast alone is insufficient',
        'reset interface existence and empty-text reset UI do not prove unrestricted renaming or a free reset count',
        'server stored records and selected index are not captured; multiple-record UI does not establish unlimited capacity',
        'same project static exports may be overridden by dynamic assets/hotfix/server state']}
(OUT / 'valentine_custom_evidence.json').write_text(json.dumps(proof, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps({'result':'PASS', 'dress_id':dress['InternalId'], 'word_max':9, 'suffixes':10,
                  'recipient_cap_resolved':False, 'runtime_verified':False}, ensure_ascii=False))
