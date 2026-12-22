# -*- coding: utf-8 -*-
from defs import *
import GenNumericCode
import Utils

SPECIAL_PARAMS_COUNTS = {
	100: 2,
	400: 2,
	510: 2,
	902: 2,
	# 6002 完成指定引导：EventTxt「完成引导{0}」只有 1 个占位符（那个 {0} 是次数不是引导 ID），
	# 按占位符数算出 ParamCount=1 会被 GetTaskEventKeyType 归到 NoParameterKey，
	# 于是玩家完成【任何】一条引导都会给该类型任务记数 —— 船只入口在开局第一条引导就被解锁。
	# 这里显式抬到 2，让它走 OneParameterKey 按 Parameter1（引导 ID）匹配。
	6002: 2,
}

# 非热更任务类型
COMMON_TASK_TYPES = set({
	410,
	450,
	451,
	500,
	510,
	321,
	320,
	2003,
	2005
})


@converter
def user_convert_func(item):
	if not item.EnumName:
		raise Exception("ID: %s EnumName不能为空" % item.ID)
	
	eventTxtNums = get_param_nums(item.EventTxt)
	eventParamCount = len(eventTxtNums)
	eventTxtNum2 = get_param_nums(item.EventTxt2)
	eventParamCount2 = len(eventTxtNum2)
	if eventParamCount > 0:
		if eventTxtNums[0] != 0 or eventTxtNums[-1] != eventParamCount - 1:
			raise Exception("ID: %s EventTxt额外参数配置错误" % item.ID)
	
	if eventParamCount2 > 0:
		if eventTxtNum2[0] != 0 or eventTxtNum2[-1] != eventParamCount2 - 1:
			raise Exception("ID: %s EventTxt2额外参数配置错误" % item.ID)
	
	if item.EventTxt and item.EventTxt2:
		if eventParamCount != eventParamCount2:
			raise Exception("ID: %s EventTxt和EventTxt1额外参数个数不一致" % item.ID)
	
	item.setAttrNameFieldDef("ParamCount", DOMAIN_ALL, Int(), "额外参数个数")
	item.ParamCount = eventParamCount or eventParamCount2
	if item.ID in SPECIAL_PARAMS_COUNTS:
		item.ParamCount = SPECIAL_PARAMS_COUNTS[item.ID]
	
	return item


def get_param_nums(eventTxt):
	return Utils.get_param_nums(eventTxt)


@convertTable
def table_convert_func(otable):
	attrName2ID = {}
	attrName2Desc = {}
	attrName2ParamCount = {}
	taskAllTypes = []
	NeedRefreshInitProgressTypes = []
	KvkSeasonClearPlayerTaskTypes = []
	KvkSeasonClearUnionTaskTypes = []
	for item in otable.table:
		name = item.EnumName
		if name in attrName2ID:
			raise Exception("发现重复的枚举名字: %s" % name)
		attrName2ID[name] = item.ID
		desc = ""
		if item.EventTxt:
			desc = item.getLangVal("EventTxt")
		if not desc and item.EventTxt2:
			desc = item.getLangVal("EventTxt2")
		attrName2Desc[name] = desc
		attrName2ParamCount[name] = item.ParamCount
		delattr(item, "EnumName")
		taskAllTypes.append(item.ID)
		
		if item.RefreshCount:
			NeedRefreshInitProgressTypes.append(item.ID)
		
		if item.KVKFinishClear:
			if item.TaskTarget == 1:
				KvkSeasonClearUnionTaskTypes.append(item.ID)
			else:
				KvkSeasonClearPlayerTaskTypes.append(item.ID)
		
		delattr(item, "RefreshCount")
	
	# 增加新行数据
	row = otable.addNewRow("AllTaskTypes", DOMAIN_ALL, List(Int()), "所有任务类型")
	setattr(row, "AllTaskTypes", taskAllTypes)
	
	# 增加新行数据
	row = otable.addNewRow("NeedRefreshInitProgressTypes", DOMAIN_ALL, List(Int()), "需要刷新任务初始进度的任务类型")
	setattr(row, "NeedRefreshInitProgressTypes", NeedRefreshInitProgressTypes)
	
	# 增加新行数据
	row = otable.addNewRow("KvkSeasonClearPlayerTaskTypes", DOMAIN_ALL, List(Int()), "Kvk赛季结算清除玩家任务类型")
	setattr(row, "KvkSeasonClearPlayerTaskTypes", KvkSeasonClearPlayerTaskTypes)
	
	# 增加新行数据
	row = otable.addNewRow("KvkSeasonClearUnionTaskTypes", DOMAIN_ALL, List(Int()), "KvK赛季结算清除联盟任务类型")
	setattr(row, "KvkSeasonClearUnionTaskTypes", KvkSeasonClearUnionTaskTypes)
	
	GenNumericCode.gen_tasktype_code(attrName2ID, attrName2Desc, attrName2ParamCount, COMMON_TASK_TYPES)
	return otable
