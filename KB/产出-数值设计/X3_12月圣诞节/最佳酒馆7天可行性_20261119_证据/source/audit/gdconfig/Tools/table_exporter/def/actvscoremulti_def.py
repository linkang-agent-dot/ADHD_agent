# -*- coding: utf-8 -*-
from defs import *
import Utils


@converter
def user_convert_func(item):
	if not Utils.check_is_invalid_soldier_recruit_task_ids(item.TaskID):
		raise Exception("TaskID %d is invalid must be include %s" % (item.TaskID, Utils.SOLDIER_RECRUIT_SPECIAL_ID))
	return item


@convertTable
def table_convert_func(otable):
	MultiContentInfos = {}
	MultiContentMaxStage = {}
	MultiContenStageList = {}
	MultiContentStageInfos = {}
	MultiContentStageDurations = {}
	MultiContentRankIds = {}
	for item in otable.table:
		ContentID = item.ContentID
		Stage = item.Stage
		if ContentID not in MultiContentInfos:
			MultiContentInfos[ContentID] = {}
		MultiContentInfos[ContentID][Stage] = item.ID
		if ContentID not in MultiContentMaxStage:
			MultiContentMaxStage[ContentID] = Stage
		
		if Stage > MultiContentMaxStage[ContentID]:
			MultiContentMaxStage[ContentID] = Stage
		
		if ContentID not in MultiContentRankIds:
			MultiContentRankIds[ContentID] = []
		# RankID 为数组：[0]=主榜，[1:]=本服副榜，同一 ContentID 内所有榜 ID 不得重复
		for rankId in item.RankID:
			if rankId in MultiContentRankIds[ContentID]:
				assert False, "ContentID: %s RankID: %s must be unique" % (ContentID, rankId)
			MultiContentRankIds[ContentID].append(rankId)
		
		# 记录所有关卡的阶段列表
		if ContentID not in MultiContenStageList:
			MultiContenStageList[ContentID] = []
		
		if Stage not in MultiContenStageList[ContentID]:
			MultiContenStageList[ContentID].append(Stage)
		
		# 将任务ID添加到对应的关卡列表中
		if ContentID not in MultiContentStageInfos:
			MultiContentStageInfos[ContentID] = {}
		if Stage in MultiContentStageInfos[ContentID]:
			assert False, "ContentID: %s Stage: %s must be unique" % (ContentID, Stage)
		MultiContentStageInfos[ContentID][Stage] = item.ID
		
		if ContentID not in MultiContentStageDurations:
			MultiContentStageDurations[ContentID] = {}
		
		StageDuration = item.StageDuration
		if StageDuration > 0 and Stage not in MultiContentStageDurations[ContentID]:
			MultiContentStageDurations[ContentID][Stage] = StageDuration
	
	ActvScoreStageInfos = {}
	for ContentID, StageList in MultiContenStageList.items():
		StageList.sort()
		
		ActvScoreStageInfos[ContentID] = {}
		ActvScoreStageInfos[ContentID]["MaxStage"] = MultiContentMaxStage[ContentID]
		ActvScoreStageInfos[ContentID]["StageList"] = StageList
		ActvScoreStageInfos[ContentID]["ContentID"] = ContentID
		ActvScoreStageInfos[ContentID]["Sid2IDs"] = {}
		ActvScoreStageInfos[ContentID]["StageEndDays"] = {}
		Sid2IDs = ActvScoreStageInfos[ContentID]["Sid2IDs"]
		EndDays = ActvScoreStageInfos[ContentID]["StageEndDays"]
		index = 1
		for Stage in StageList:
			if index != Stage:
				assert False, "ContentID: %s Stage: %s and Index: %s must be the same" % (ContentID, Stage, index)
			Sid2IDs[Stage] = MultiContentStageInfos[ContentID][Stage]
			EndDays[Stage] = EndDays.get(Stage - 1, 0) + MultiContentStageDurations[ContentID].get(Stage, 0)
			index += 1
	
	# 增加新行数据
	row = otable.addNewRow("MultiActvScoreStageInfos", DOMAIN_ALL,
	                       Dict(Int(), CustomMessageType("CMultiActvScoreStageInfos",
	                                                     [[DOMAIN_ALL, "ContentID", Int(),
	                                                       "ContentID"],
	                                                      [DOMAIN_ALL, "MaxStage", Int(),
	                                                       "MaxStage"],
	                                                      [DOMAIN_ALL, "StageList",
	                                                       List(Int()), "StageList"],
	                                                      [DOMAIN_ALL, "Sid2IDs",
	                                                       Dict(Int(), Int()), "Sid2IDs"],
	                                                      [DOMAIN_ALL, "StageEndDays",
	                                                       Dict(Int(), Int()), "StageEndDays"],
	                                                      ])), "任务的阶段信息")
	setattr(row, "MultiActvScoreStageInfos", ActvScoreStageInfos)
	
	return otable
