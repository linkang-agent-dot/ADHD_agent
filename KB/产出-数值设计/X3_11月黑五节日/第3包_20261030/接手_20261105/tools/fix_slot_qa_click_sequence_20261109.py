from pathlib import Path
R=Path(__file__).resolve().parents[1]
for name in ['record_slot_exchange_20261109.py','slot_live_action_20261109.py']:
 p=R/'tools'/name;s=p.read_text(encoding='utf-8')
 s=s.replace('go.GetComponent<TFW.EventTriggerListener>().OnPointerClick(p);','var listener=go.GetComponent<TFW.EventTriggerListener>();listener.OnPointerDown(p);listener.OnPointerUp(p);listener.OnPointerClick(p);')
 s=s.replace('target.GetComponent<TFW.EventTriggerListener>().OnPointerClick(pointer);','var listener=target.GetComponent<TFW.EventTriggerListener>();listener.OnPointerDown(pointer);listener.OnPointerUp(pointer);listener.OnPointerClick(pointer);')
 s=s.replace('slot_exchange_retry2','slot_exchange_retry3')
 p.write_text(s,encoding='utf-8')
