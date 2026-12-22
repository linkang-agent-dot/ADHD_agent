"""Only source-proven components already present in the original runtime DLL are exempted."""
def original_empty_signal_receiver(script,node):
 events=node.get('m_Events',{})
 return script.get('m_ClassName')=='SignalReceiver' and script.get('m_Namespace')=='UnityEngine.Timeline' and script.get('m_AssemblyName')=='Unity.Timeline.dll' and set(events)=={'m_Signals','m_Events'} and events['m_Signals']==[] and events['m_Events']==[]
