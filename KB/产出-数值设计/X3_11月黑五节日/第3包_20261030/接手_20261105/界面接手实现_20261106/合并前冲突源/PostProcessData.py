# -*- coding: UTF-8 -*-
from defs import *
<<<<<<< HEAD
from actvonline_def import ACTV_TYPE_SLOT_MACHINE, ACTV_TYPE_SLOT_MACHINE_DAILY, ACTV_TYPE_UNION_TASK, check_activity_is_cross, ACTV_TYPE_MULTI_STAGE_RANK, ACTV_TYPE_UNION_RECHARGE_BARGAIN
=======
from actvonline_def import ACTV_TYPE_UNION_TASK, check_activity_is_cross, ACTV_TYPE_MULTI_STAGE_RANK, ACTV_TYPE_UNION_RECHARGE_BARGAIN, ACTV_TYPE_SERVER_RECHARGE_BARGAIN
>>>>>>> 3cc61def0df120be16d53b48fe50c54344d50e94
from rankcfg_def import check_rank_is_cross
import Utils
import GenNumericCode
import LogMgr


# 主要处理生成好数据以后的，跨表后处理
def process_data():
	deal_item_and_blueprints_data()
	deal_blueprintstype_and_blueprints_data()
	deal_blueprintstype_and_blueprintsclass_data()
	deal_unionclassdetail_and_unionclass_data()
	deal_actvromancetask_data()
	deal_idle_level_and_fish_data()
	deal_numeric_data()
	deal_rallyband_data()
	deal_worldtrend_data()
	deal_map_data()
	deal_endow_reward_data()
	deal_pack_data()
	deal_recommend_pack_data()
	deal_actv_score_data()
	deal_item_obtain_data()
	deal_hero_skill_data()
	deal_mecha_skill_data()
	deal_function_unlock_data()
	deal_actv_online_data()
	deal_actv_kvk_season_data()
	deal_dateevent_data()
	deal_union_data()
	deal_actv_battle_pass_data()
	deal_actv_invasion_data()
	deal_actv_kvk_data()
	deal_arena_data()
	deal_ship_equip_task_data()
	deal_ship_equip_data()
	deal_hero_data()
	deal_item_and_ship_equip_data()
	deal_actv_intelligence_data()
	deal_actv_luckywheel_and_craftong_data()
	deal_intelligence_task_data()
	deal_actv_idle_data()
	deal_hero_equip_data()
	deal_chain_pack_data()
	deal_furniture_decorate_skin_data()
	deal_actv_battle_pass_score()
	deal_piggy_bank_data()
	deal_power_up_data()
	deal_guide_dialogue_reward()
	deal_rank_data()
	deal_check_actv_privilege()
	deal_check_union_actv_task()
	deal_check_feature_open_time_cycle()


# 上线即开类型的 TimeCycle 行一导出，GameServer 启动就写下该类型的上线日、开始计时（只写一次）。
# 预埋时若只关了引用方（ActvOnline 等 IsOn=0）、TimeCycle 行还开着，上线日会在真正开放前就写下，
# 真开放时老服直接落在后面几天甚至错过；所以要求每一行都被导出的配置引用，预埋请把 TimeCycle 行 IsOn 置 0。
# 见 AIDocs/jinhai-era/17 §2.1
def deal_check_feature_open_time_cycle():
	from timecycle_def import FEATURE_OPEN_TYPE_IDS
	import RowObjTransform
	timeCycleTableData = Utils.getTableData("TimeCycle")
	if timeCycleTableData is None:
		return
	referencedIds = RowObjTransform.getDependConfigs().get("TimeCycle", set())
	orphanIds = sorted(item.ID for item in timeCycleTableData.table
					   if item.getPrimaryKey() == "ID" and item.TriggerType in FEATURE_OPEN_TYPE_IDS and item.ID not in referencedIds)
	if orphanIds:
		raise Exception("TimeCycle %s 是上线即开类型，但没有被任何导出的配置引用；导出即开始计时上线日，预埋请把这些 TimeCycle 行 IsOn 置 0" % orphanIds)


def deal_check_union_actv_task():
	ActvOnline = Utils.getTableData("ActvOnline")
	content_ids = {}
	for item in ActvOnline.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		if item.ActvType != ACTV_TYPE_UNION_TASK:
			continue
		content_ids[item.ContentID] = 1
	TaskType = Utils.getTableData("TaskType")
	union_task_type = {}
	for item in TaskType.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		if not item.TaskTarget:
			continue
		union_task_type[item.ID] = 1
	ActvTask = Utils.getTableData("ActvTask")
	for item in ActvTask.table:
		if item.getPrimaryKey() != "ID":
			continue
		if item.ContentID not in content_ids:
			continue
		if item.TaskType not in union_task_type:
			raise Exception("联盟活动contentID %s 存在非联盟活动 %s" % (item.ContentID, item.TaskType))


def deal_check_actv_privilege():
	ActvOnline = Utils.getTableData("ActvOnline")
	actv_privilege = {}
	for item in ActvOnline.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		if not item.Privilege:
			continue
		actv_privilege[item.ContentID] = item.Privilege
	ActvTask = Utils.getTableData("ActvTask")
	actv_task_privilege = {}
	for item in ActvTask.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		if not item.Privilege:
			continue
		if item.ContentID not in actv_task_privilege:
			actv_task_privilege[item.ContentID] = []
		actv_task_privilege[item.ContentID].extend(item.Privilege)
	for contentID, privilege in actv_task_privilege.items():
		if contentID not in actv_privilege:
			raise Exception("任务活动contentID %s 存在特权 对应的 actvOnline 中没有配置特权" % (contentID))
		if actv_privilege[contentID] not in privilege:
			raise Exception(
				"任务活动contentID %s 存在特权 %s 和对应的 actvOnline 中配置特权 %s 对应不上" % (contentID, privilege,
				                                                                                 actv_privilege[
					                                                                                 contentID]))


def deal_actv_battle_pass_score():
	BattlePassScoreData = Utils.getTableData("BattlePassScore")
	for item in BattlePassScoreData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		if not item.RewardGroup:
			continue
		if not item.BuyLv:
			continue
		
		GroupIds = Utils.getTableRowDataByPrimaryKey("BattlePassScoreReward",
		                                             "GroupIds").GroupIds
		
		for index in range(0, len(GroupIds[item.RewardGroup]["Vals"]) - 1):
			id = GroupIds[item.RewardGroup]["Vals"][index]
			if not Utils.getTableRowDataByPrimaryKey("BattlePassScoreReward", id).UpgradePrice:
				raise Exception("ID: %s BattlePassScore ID: %s BattlePassScoreReward: 升级钻石不能为空" % (
					item.getPrimaryKey(), id))
			if not Utils.getTableRowDataByPrimaryKey("BattlePassScoreReward", id).Count:
				raise Exception("ID: %s BattlePassScore ID: %s BattlePassScoreReward: 积分需求不能为空" % (
					item.getPrimaryKey(), id))


def deal_actv_idle_data():
	itemTableData = Utils.getTableData("ActvIdle")
	RewardGroupInfos = Utils.getTableRowDataByPrimaryKey("ActvIdleLvReward", "GroupInfos").GroupInfos
	for item in itemTableData.table:
		if item.getPrimaryKey() != "ID":
			continue
		RewardGroup = item.RewardGroup;
		GroupLevel = item.GroupLevel
		if RewardGroup not in RewardGroupInfos:
			raise Exception("钓鱼活动ID %s 的对应RewardGroup: %s 找不到" % (item.ID, RewardGroup))
		for rewardId in RewardGroupInfos[RewardGroup]["IDs"]:
			rewardInfo = Utils.getTableRowDataByPrimaryKey("ActvIdleLvReward", rewardId)
			level = rewardInfo.Level + GroupLevel * 10000;
			idleInfo = Utils.getTableRowDataByPrimaryKey("IdleLevel", level)
			if idleInfo == None:
				raise Exception("钓鱼活动ID %s 的 ActvIdleLvReward %s 找不到对应关卡数据: %s 找不到" % (
					item.ID, rewardInfo.ID, level))


def deal_item_and_blueprints_data():
	itemTableData = Utils.getTableData("Item")
	for item in itemTableData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		BlueprintID = item.Blueprint
		item.setAttrNameFieldDef("ItemProductType", DOMAIN_ALL, Int(), "产品类型")
		item.ItemProductType = 0
		if BlueprintID != 0:
			blueprintItemData = Utils.getTableRowDataByPrimaryKey("Blueprints", BlueprintID)
			item.ItemProductType = blueprintItemData.Type


SHIP_EQUIP_TYPE = 17
ITEM_USE_TYPE_AUTO = 1  # 自动使用


def deal_item_and_ship_equip_data():
	itemTableData = Utils.getTableData("Item")
	ShipEquipTypeBoxItemIDs = {}
	for item in itemTableData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		if item.Type == SHIP_EQUIP_TYPE:
			if item.UseType != ITEM_USE_TYPE_AUTO:
				shipEquipID = item.UseParameter[0]
				if shipEquipID != 0:
					equipQuality = Utils.getTableRowDataByPrimaryKey("ShipEquip", shipEquipID).EquipQuality
					if equipQuality not in ShipEquipTypeBoxItemIDs:
						ShipEquipTypeBoxItemIDs[equipQuality] = {}
						ShipEquipTypeBoxItemIDs[equipQuality]["Vals"] = []
					ShipEquipTypeBoxItemIDs[equipQuality]["Vals"].append(item.ID)
			elif item.UseType == ITEM_USE_TYPE_AUTO:
				shipEquipID = item.UseParameter[0]
				shipEquipDk = Utils.getTableRowDataByPrimaryKey("ShipEquip", shipEquipID).DKIcon
				if item.DKIcon != shipEquipDk:
					raise Exception("道具表图标配置错误 ItemID: %s DK_Icon: %s 不等于ShipEquipID:%s DK_Icon: %s" % (
						item.ID, item.DKIcon, shipEquipID, shipEquipDk))
	
	row = itemTableData.addNewRow("ShipEquipTypeBoxItemIDs", DOMAIN_ALL, Dict(Int(), ListInnerMessage(Int())),
	                              "装备宝箱列表")
	setattr(row, "ShipEquipTypeBoxItemIDs", ShipEquipTypeBoxItemIDs)


def deal_blueprintstype_and_blueprints_data():
	blueprintsTableData = Utils.getTableData("Blueprints")
	for item in blueprintsTableData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		bpType = item.Type
		item.setAttrNameFieldDef("Class", DOMAIN_ALL, Int(), "蓝图大类型")
		item.Class = 0
		if bpType != 0:
			blueprinttypeData = Utils.getTableRowDataByPrimaryKey("BlueprintsType", bpType)
			item.Class = blueprinttypeData.Class
	
	# btData = Utils.getTableData("BlueprintsType")
	# for btItem in btData.table:
	# 	if btItem.getPrimaryKey() != "ID":
	# 		continue
	# 	if btItem.ID == bpType:
	# 		item.Class = btItem.Class
	
	blueprintsTypeData = Utils.getTableData("BlueprintsType")
	for item in blueprintsTypeData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		item.setAttrNameFieldDef("BPIDs", DOMAIN_ALL, List(Int()), "蓝图小类型对应的蓝图IDs")
		item.BPIDs = []
		for bpItem in blueprintsTableData.table:
			if bpItem.getPrimaryKey() != "ID":
				continue
			if bpItem.Type == item.ID:
				item.BPIDs.append(bpItem.ID)
	
	for item in blueprintsTypeData.table:
		if item.getPrimaryKey() != "ID":
			continue
		item.BPIDs.sort()


def deal_blueprintstype_and_blueprintsclass_data():
	AllClasseInfos = Utils.getTableRowDataByPrimaryKey("BlueprintsType", "ClasseInfos").ClasseInfos
	blueprintsClassData = Utils.getTableData("BlueprintsClass")
	for item in blueprintsClassData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		bpClass = item.ID
		ClasseInfos = AllClasseInfos[bpClass]
		item.setAttrNameFieldDef("IDs", DOMAIN_ALL, List(Int()), "蓝图大类型对应的IDs数据")
		item.IDs = ClasseInfos["IDs"]


def deal_unionclassdetail_and_unionclass_data():
	unionclassTableData = Utils.getTableData("UnionClass")
	
	unionclassdetailTableData = Utils.getTableData("UnionClassDetail")
	for item in unionclassdetailTableData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		item.setAttrNameFieldDef("ClassIDs", DOMAIN_ALL, List(Int()), "权限ClassIDs")
		item.ClassIDs = []
		for item2 in unionclassTableData.table:
			if item2.getPrimaryKey() != "ID":
				continue
			if item.Permission in item2.Permission and item2.ID not in item.ClassIDs:
				item.ClassIDs.append(item2.ID)


def deal_actvromancetask_data():
	StageInfos = Utils.getTableRowDataByPrimaryKey("ActvRomanceTask", "StageInfos").StageInfos
	ContentIndexIds = Utils.getTableRowDataByPrimaryKey("ActvRomanceReward", "ContentIndexIds").ContentIndexIds
	for contentID, contentInfo in ContentIndexIds.items():
		maxId = contentInfo["Vals"][-1]
		rowRewardData = Utils.getTableRowDataByPrimaryKey("ActvRomanceReward", maxId)
		totalTaskCount = StageInfos[contentID]["TaskTotalCount"]
		if rowRewardData.RequiredScore > totalTaskCount:
			raise Exception("ID: %s ActvRomanceTask requiredScore:%s TaskCount:%s 任务数量不一致" % (
				contentID, rowRewardData.RequiredScore, totalTaskCount))


def deal_idle_level_and_fish_data():
	IdleLevelTableData = Utils.getTableData("IdleLevel")
	IdleFishTableData = Utils.getTableData("IdleFish")
	Fish2Level = {}
	for item in IdleLevelTableData.table:
		if item.getPrimaryKey() != "ID":
			continue
		if item.Boss not in Fish2Level:
			Fish2Level[item.Boss] = item.ID
		elif item.ID < Fish2Level[item.Boss]:
			Fish2Level[item.Boss] = item.ID
	
	for item in IdleFishTableData.table:
		if item.getPrimaryKey() != "ID":
			continue
		item.setAttrNameFieldDef("UnlockLevel", DOMAIN_ALL, Int(), "解锁关卡")
		item.UnlockLevel = Fish2Level[item.ID]


def deal_numeric_data():
	PropertyData = Utils.getTableData("Property")
	BuffTemplate = Utils.getTableData("BuffTemplate")
	
	attrName2ID = {}
	attrName2Name = {}
	attrName2ValueType = {}
	
	for item in PropertyData.table:
		if item.getPrimaryKey() != "ID":
			continue
		paramName = item.ParamName
		if paramName in attrName2ID:
			raise Exception("发现重复的属性名: %s" % paramName)
		attrName2ID[item.ParamName] = item.ID
		preLanName = item.getLangVal("Name")
		attrName2Name[item.ParamName] = preLanName
		attrName2ValueType[item.ParamName] = item.ValType == 2
	
	Parent2SubNumericIDs = {}
	for item in BuffTemplate.table:
		if item.getPrimaryKey() == "Parent2SubNumericIDs":
			Parent2SubNumericIDs = item.Parent2SubNumericIDs
			break
	
	GenNumericCode.gen_numeric_code(attrName2ID, attrName2Name, attrName2ValueType, Parent2SubNumericIDs)


def deal_rallyband_data():
	RallyBandTableData = Utils.getTableData("RallyBand")
	MonsterTableData = Utils.getTableData("UnitConfigMonster")
	monster2Level = {}
	for item in RallyBandTableData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		monsterLevel2Weight = {}
		monsterID2Weight = {}
		for i in range(len(item.MonsterIDs)):
			monsterID2Weight[item.MonsterIDs[i]] = item.Weights[i]
		
		maxLevel = 0
		for monsterID, weight in monsterID2Weight.items():
			level = monster2Level.get(monsterID, 0)
			if level == 0:
				level = Utils.getTableRowDataByPrimaryKey("UnitConfigMonster", monsterID).Level
				monster2Level[monsterID] = level
			if level > maxLevel:
				maxLevel = level
		
		item.setAttrNameFieldDef("MaxRallyMonsterLevel", DOMAIN_ALL, Int(), "最大集结怪等级")
		item.MaxRallyMonsterLevel = maxLevel
		
		for i in range(maxLevel):
			level = maxLevel - i
			if level not in monsterLevel2Weight:
				monsterLevel2Weight[level] = {}
				monsterLevel2Weight[level]["Weights"] = []
				monsterLevel2Weight[level]["MonsterIDs"] = []
				monsterLevel2Weight[level]["Level"] = level
			
			for monsterID, weight in monsterID2Weight.items():
				if monster2Level[monsterID] > level:
					continue
				monsterLevel2Weight[level]["Weights"].append(weight)
				monsterLevel2Weight[level]["MonsterIDs"].append(monsterID)
			
			if len(monsterLevel2Weight[level]["Weights"]) == 0:
				del monsterLevel2Weight[level]
		
		item.setAttrNameFieldDef("RallyMonsterLevelWeights", DOMAIN_ALL,
		                         Dict(Int(), CustomMessageType("CRallyMonsterLevelWeights",
		                                                       [[DOMAIN_ALL, "Weights", List(Int(), ), "Weights"],
		                                                        [DOMAIN_ALL, "MonsterIDs", List(Int(), ),
		                                                         "MonsterIDs"],
		                                                        [DOMAIN_ALL, "Level", Int(), "Level"]])),
		                         "不同等级怪物权重")
		item.RallyMonsterLevelWeights = monsterLevel2Weight
		
		delattr(item, "MonsterIDs")
		delattr(item, "Weights")


def deal_worldtrend_data():
	WorldTrendTableData = Utils.getTableData("WorldTrend")
	PersonalTaskTableData = Utils.getTableData("WTPersonalTask")
	RankTypeMaxRewardNum = Utils.getTableRowDataByPrimaryKey("RankRewardSlotCfg",
	                                                         "RankTypeMaxRewardNum").RankTypeMaxRewardNum
	
	for item in PersonalTaskTableData.table:
		if item.getPrimaryKey() != "ID":
			continue
		if item.ID < 0:
			raise Exception("ID: %s 个人任务ID不能小于0" % item.ID)
	
	personalTask = PersonalTaskTableData.table[0]
	primaryKey = personalTask.getPrimaryKey()
	tableDef = personalTask.getTableDef()
	MaxLevel = 0
	for item in WorldTrendTableData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		if item.PlayerLvLimit > MaxLevel:
			MaxLevel = item.PlayerLvLimit
		
		if item.RankID > 0:
			maxRankRewardNum = RankTypeMaxRewardNum[item.RankID]
			if item.StageCount != maxRankRewardNum:
				raise Exception(
					"ID: %s 排行榜 Count: %s 不等于最大奖励数量: %s" % (item.ID, item.StageCount, maxRankRewardNum))
		
		item.setAttrNameFieldDef("PlayerWorldTrendTaskID", DOMAIN_ALL, Int(), "玩家世界大势任务ID")
		item.PlayerWorldTrendTaskID = 0
		if item.EventBody != 1:  # 1 所有玩家
			continue
		taskID = -item.ID
		item.PlayerWorldTrendTaskID = taskID
		
		rowObj = RowObject(tableDef, primaryKey, taskID)
		rowObj.ID = taskID
		rowObj.TaskType = item.TaskType
		rowObj.Count = item.Count
		rowObj.Parameter1 = item.Parameter1
		rowObj.Parameter2 = item.Parameter2
		rowObj.PreTrace = item.PreTrace
		rowObj.Reward = 0
		PersonalTaskTableData.table.append(rowObj)
	
	BuildingMaxLevels = Utils.getTableRowDataByPrimaryKey("Building", "MaxLevels").MaxLevels
	playerLevel = BuildingMaxLevels[1426001]
	if playerLevel != MaxLevel:
		raise Exception("玩家最大等级: %s 不等于天下大势限制的最大等级: %s" % (playerLevel, MaxLevel))


def deal_map_data():
	MapMergeTableData = Utils.getTableData("MapMerge")
	
	SortedOpenAreas = Utils.getTableRowDataByPrimaryKey("Map", "SortedOpenAreas").SortedOpenAreas
	AlreadyGap = []
	Gap2OriginSeaAreaID = {}
	Stage2SeaArea2MapMergeID = {}
	ALL_MAP_MERGE_ID = 103
	AllKeys = set()
	SeaArea2FirstSeaArea = {}
	for item in MapMergeTableData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		AllKeys.add(item.ID)
		minIndex = -1
		firstAreaID = 0
		for areaID in item.Area:
			index = SortedOpenAreas.index(areaID)
			if minIndex == -1 or index < minIndex:
				minIndex = index
				firstAreaID = areaID
		
		item.setAttrNameFieldDef("FirstAreaID", DOMAIN_ALL, Int(), "合并地图的第一个区域ID")
		item.FirstAreaID = firstAreaID
		SeaArea2FirstSeaArea[item.MergeSeaArea] = firstAreaID
		
		if item.ID != ALL_MAP_MERGE_ID:
			Stage2SeaArea2MapMergeID[firstAreaID] = item.ID
		
		for gapID in item.Gap:
			if gapID in AlreadyGap:
				continue
			AlreadyGap.append(gapID)
			Gap2OriginSeaAreaID[gapID] = firstAreaID
	
	if ALL_MAP_MERGE_ID not in AllKeys:
		raise Exception("ALL_MAP_MERGE_ID: %s 不存在" % ALL_MAP_MERGE_ID)
	
	# 增加新行数据
	row = MapMergeTableData.addNewRow("Gap2OriginSeaAreaID", DOMAIN_ALL, Dict(Int(), Int()), "Gap对应的初始海域ID")
	setattr(row, "Gap2OriginSeaAreaID", Gap2OriginSeaAreaID)
	
	row = MapMergeTableData.addNewRow("Stage2SeaArea2MapMergeID", DOMAIN_ALL, Dict(Int(), Int()),
	                                  "阶段对应的海域对应的合并地图ID")
	setattr(row, "Stage2SeaArea2MapMergeID", Stage2SeaArea2MapMergeID)
	
	row = MapMergeTableData.addNewRow("AllMapMergeID", DOMAIN_ALL, Int(), "所有合并地图ID")
	setattr(row, "AllMapMergeID", ALL_MAP_MERGE_ID)
	
	row = MapMergeTableData.addNewRow("SeaArea2FirstSeaArea", DOMAIN_ALL, Dict(Int(), Int()), "海域对应的第一个区域ID")
	setattr(row, "SeaArea2FirstSeaArea", SeaArea2FirstSeaArea)


def deal_endow_reward_data():
	global AllRewardItemIDs, RewardID2ItemIDs
	emmbedRewards = {}
	ShopItemTableData = Utils.getTableData("ShopItemCfg")
	for item in ShopItemTableData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		AllRewardItemIDs.add(item.ItemID)
	
	MAGIC_NUM = 10000000
	RewardTableData = Utils.getTableData("Reward")
	for item in RewardTableData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		itemType = item.ItemType
		if itemType == 1:
			itemData = Utils.getTableRowDataByPrimaryKey("Item", item.ItemID)
			
			if itemData is None:
				raise Exception("Reward表中 ID: %s 不存在的道具ID %s" % (item.ID, item.ItemID))
			
			if itemData.Type == 99:
				raise Exception("ID: %s 不能投放预览道具 %s" % (item.ID, itemData.ID))
			
			if item.GoodsQuality > 0:
				if itemData.Type != 10:
					raise Exception("ID: %s 不需要填商品品质 %s" % (item.ID, item.ItemID))
				
				item.ItemID = item.ItemID + item.GoodsQuality * MAGIC_NUM
		
		delattr(item, "GoodsQuality")
		
		rewardID = item.RewardID
		if itemType != 1:
			if itemType == 3:
				if rewardID not in emmbedRewards:
					emmbedRewards[rewardID] = []
				emmbedRewards[rewardID].append(item.ItemID)
			continue
		
		AllRewardItemIDs.add(item.ItemID)
		if rewardID not in RewardID2ItemIDs:
			RewardID2ItemIDs[rewardID] = set({})
		RewardID2ItemIDs[rewardID].add(item.ItemID)
	
	sortKeys = list(emmbedRewards.keys())
	sortKeys.sort(reverse=True)
	for rewardID in sortKeys:
		if rewardID not in RewardID2ItemIDs:
			RewardID2ItemIDs[rewardID] = set({})
		
		for subRewardID in emmbedRewards[rewardID]:
			rewards = RewardID2ItemIDs.get(subRewardID)
			if not rewards:
				continue
			for itemID in rewards:
				RewardID2ItemIDs[rewardID].add(itemID)


def get_reward_item_ids(rewardID):
	rewardItemIDs = RewardID2ItemIDs.get(rewardID)
	if rewardItemIDs is None:
		return set({})
	return rewardItemIDs


def deal_pack_data():
	PackTableData = Utils.getTableData("Pack")
	invalidGuildGifts = set()
	
	PlayerUseCfgIds = Utils.getTableRowDataByPrimaryKey("TimeCycle", "PlayerUseCfgIds").PlayerUseCfgIds
	PlayerUseCfgIdsSet = set(PlayerUseCfgIds)
	
	PackTaskGifts = {}
	for item in PackTableData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		TriggerType = item.TriggerType
		if item.PackType == 1 and item.IsOn:
			if TriggerType != 1:
				timeCycleID = item.TimeCycleID
				if timeCycleID <= 0:
					raise Exception("Pack ID: %s 没有配置TimeCycleID" % item.ID)
				
				timeCycleData = Utils.getTableRowDataByPrimaryKey("TimeCycle", timeCycleID)
				if timeCycleData.TriggerType != 5 or (timeCycleID not in PlayerUseCfgIdsSet):
					raise Exception(
						"Pack ID: %s TimeCycleID: %s 配置错误 TriggerType=5, Attribute = 1" % (item.ID, timeCycleID))
		
		needCycle = False
		
		if TriggerType == 12:
			taskId = item.TriggerParamVals[0]
			if taskId not in PackTaskGifts:
				PackTaskGifts[taskId] = []
			PackTaskGifts[taskId].append(item.ID)
		
		if TriggerType == 1:
			timeCycleID = item.TriggerParamVals[0]
			if timeCycleID > 0:
				timeCycleData = Utils.getTableRowDataByPrimaryKey("TimeCycle", timeCycleID)
				if not timeCycleData:
					raise Exception("Pack ID: %s TimeCycleID: %s 配置错误" % (item.ID, timeCycleID))
				needCycle = timeCycleData.NeedCycle
				if timeCycleData.DurationType == 0:
					raise Exception("Pack ID: %s TimeCycleID: %s 配置错误 必须配置持续时间" % (item.ID, timeCycleID))

		# 27 = 英雄天赋觉醒（X3NEW-3173）。第四参是「开服门 TimeCycleID」，与 Pack.TimeCycleID 是
		# 两个不同的行：那个管触发后礼包开多久（上方硬闸要求 TriggerType=5），这个管什么时候才允许触发。
		# 存在性由 pack_def.py 的依赖登记把住，这里补两条它拿不到的跨表约束：
		#   ① Attribution 必须为 1 —— 否则不进 PlayerUseCfgIds，TimeCycleMeta.OnTimeStartEvent 直接
		#      return，per-player 的 OnTimeCycleStart 永不发出、到点补触发静默失效（无任何报错）；
		#   ② 锚点必须是 2（服务器开服）—— 第四参语义就是开服天数，配成绝对时间/注册时间/海域开服
		#      都不是策划要表达的东西，而错配同样不报错、只是门在错误的时刻开。
		#
		# ⚠️ 本块是 TriggerType=29 唯一的 Attribution / 锚点校验处，**不在 def/pack_def.py 里**。
		#    2026-09-10 有人在 def 侧搜不到就判定「没有导表闸兜底、填错照过」——
		#    变异实测：Attribution!=1 与锚点!=2 各以退出码 1 被拦（见下两处 raise），
		#    干净 tsv 导表 exit 0 不误伤，两次产物 494/494 逐字节一致。
		# 第三参（皮肤ID）是全部触发条件里唯一「可翻转」的判据，由此它必须靠 TriggerExamine 兜底：
		# 满档是终态、觉醒事件一生只发一次 —— 玩家满档那刻若正好持有该皮肤则不触发，之后皮肤没了
		# 也不会再有事件唤起它，只能靠登录时重跑 OnInit 的 TriggerExamine 分支补
		# （HeroTalentAwakenCondition.cs 的 `cfg.TriggerExamine && CheckHeroTalentAwakenTo(...)`）。
		# TriggerExamine=0 时那条路整个跳过，这个洞就没人补 —— 且不报错、只是礼包永远不出。
		if TriggerType == 29 and len(item.TriggerParamVals) >= 3 and not item.TriggerExamine:
			raise Exception(
				"Pack ID: %s 配了第三参皮肤ID，TriggerExamine 必须为 1 —— 皮肤判据可翻转，"
				"满档时已持有则不触发，之后失去皮肤只能靠登录时 OnInit 的 TriggerExamine 补" % item.ID)

		if TriggerType == 29 and len(item.TriggerParamVals) >= 4:
			gateTimeCycleID = item.TriggerParamVals[3]
			if gateTimeCycleID not in PlayerUseCfgIdsSet:
				raise Exception(
					"Pack ID: %s 第四参开服门 TimeCycleID: %s 必须配 Attribution=1（玩家级），否则到点补触发静默失效" % (
						item.ID, gateTimeCycleID))
			gateTimeCycleData = Utils.getTableRowDataByPrimaryKey("TimeCycle", gateTimeCycleID)
			if gateTimeCycleData.TriggerType != 2:
				raise Exception(
					"Pack ID: %s 第四参开服门 TimeCycleID: %s 的 TriggerType 必须为 2（服务器开服），当前 %s" % (
						item.ID, gateTimeCycleID, gateTimeCycleData.TriggerType))
		
		timeCycleID = item.TimeCycleID
		if timeCycleID > 0:
			timeCycleData = Utils.getTableRowDataByPrimaryKey("TimeCycle", timeCycleID)
			if not timeCycleData:
				raise Exception("Pack ID: %s TimeCycleID: %s 配置错误" % (item.ID, timeCycleID))
			
			if Utils.CheckTimeCycleDurationIsInvalid(timeCycleData.DurationType, timeCycleData.Duration):
				raise Exception(
					"Pack ID:%s 时间控制器ID:%s 持续时间配置错误，持续时间需要少1s" % (item.ID, timeCycleID))
			if not needCycle:
				needCycle = timeCycleData.NeedCycle
		
		if item.GuildGift > 0:
			giftCfg = Utils.getTableRowDataByPrimaryKey("UnionGiftCfg", item.GuildGift)
			if giftCfg.Type != 2:
				invalidGuildGifts.add(item.ID)
		
		item.setAttrNameFieldDef("NeedCycle", DOMAIN_ALL, Bool(), "是否需要循环")
		item.NeedCycle = needCycle
	
	PackGroup2IDs = Utils.getTableRowDataByPrimaryKey("Pack", "Group2IDs").Group2IDs
	PackABTestGroup = Utils.getTableRowDataByPrimaryKey("ConstCfg", "PackABTestGroup")
	for group in PackABTestGroup.PackABTestGroup:
		packIds = PackGroup2IDs[group]["Vals"]
		if len(packIds) != 2:
			raise Exception("PackABTestGroup %s 配置错误 个数必须是2 ids: %s" % (group, packIds))
		aPackCfg = Utils.getTableRowDataByPrimaryKey("Pack", packIds[0])
		bPackCfg = Utils.getTableRowDataByPrimaryKey("Pack", packIds[1])
		
		if aPackCfg.TriggerType != bPackCfg.TriggerType:
			raise Exception("PackABTestGroup %s 配置错误 TriggerParameter不一致 ids: %s" % (group, packIds))
		
		parmCount = len(aPackCfg.TriggerParamVals)
		if parmCount != len(bPackCfg.TriggerParamVals):
			raise Exception("PackABTestGroup %s 配置错误 TriggerParameter个数不一致 ids: %s" % (group, packIds))
		
		for i in range(parmCount):
			if aPackCfg.TriggerParamVals[i] != bPackCfg.TriggerParamVals[i]:
				raise Exception("PackABTestGroup %s 配置错误 TriggerParameter不一致 ids: %s" % (group, packIds))
	
	if len(invalidGuildGifts) > 0:
		raise Exception("Pack的工会礼物配置不对: %s" % (invalidGuildGifts))
	
	for taskId in PackTaskGifts:
		packTaskData = Utils.getTableRowDataByPrimaryKey("FunctionUnlockTask", taskId)
		packTaskData.setAttrNameFieldDef("GiftCfgIds", DOMAIN_ALL, List(Int()), "触发任务的礼包ID")
		packTaskData.GiftCfgIds = PackTaskGifts[taskId]
		if packTaskData.PreTrace == 1:
			raise Exception("PackTaskID: %s 触发任务的礼包ID不能是开始触发 %s" % (taskId, PackTaskGifts[taskId]))
	
	WeekIds = []
	PackWeekTableData = Utils.getTableData("PackWeek")
	day = 24 * 60 * 60 * 1000
	week_day = 7 * day
	lastWeekStartTime = 0
	for item in PackWeekTableData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		for packID in item.Pack:
			packCfg = Utils.getTableRowDataByPrimaryKey("Pack", packID)
			if packCfg.PackType != 17:
				raise Exception("PackWeek的PackID:%s %s 不是每周礼包" % (item.ID, packID))
		
		timeCycleID = item.Time
		timeCycleCfg = Utils.getTableRowDataByPrimaryKey("TimeCycle", timeCycleID)
		if not timeCycleData:
			raise Exception("PackWeek ID: %s TimeCycleID: %s 配置错误" % (item.ID, timeCycleID))
		if timeCycleCfg.NeedCycle or timeCycleCfg.TriggerType != 6:
			WeekIds.append(item.ID)
			break
			# raise Exception("PackWeek的TimeCycleID:%s %s 不支持循环以及只支持开服后第几周后开启" % (item.ID, timeCycleID))
		
		stratTime = int(timeCycleCfg.StartTime)
		addDay = int(stratTime / day)
		if addDay % 7 != 1:
			raise Exception("PackWeek的TimeCycleID:%s %s 开始时间必须是周一0点开放" % (item.ID, timeCycleID))
		
		if lastWeekStartTime > 0 and stratTime <= lastWeekStartTime:
			raise Exception("PackWeek开启时间必现递增 %s %s" % (item.ID, stratTime))
		
		lastWeekStartTime = stratTime
		if int(timeCycleCfg.Duration) != week_day - 1000:
			raise Exception("PackWeek的Duration:%s %s 必须是6d23h59m59s" % (item.ID, timeCycleCfg.Duration))
		WeekIds.append(item.ID)
		
	lastWeedId = WeekIds[-1]
	lastWeekItem = Utils.getTableRowDataByPrimaryKey("PackWeek", lastWeedId)
	lastTimeCycleId = lastWeekItem.Time
	lastTimeCycleCfg = Utils.getTableRowDataByPrimaryKey("TimeCycle", lastTimeCycleId)
	if lastTimeCycleCfg.CycleType == 0:
		raise Exception("PackWeek的最后一周TimeCycleID:%s %s 必须是循环类型" % (lastWeedId, lastTimeCycleId))
	
	# 增加新行数据
	row = PackWeekTableData.addNewRow("WeekIds", DOMAIN_ALL, List(Int()), "周礼包ID")
	setattr(row, "WeekIds", WeekIds)
	
	ChainPackData = Utils.getTableData("ChainPack")
	for item in ChainPackData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		if item.TimeCycle > 0:
			timeCycleData = Utils.getTableRowDataByPrimaryKey("TimeCycle", item.TimeCycle)
			if not timeCycleData:
				raise Exception("ChainPack ID: %s TimeCycleID: %s 配置错误" % (item.ID, item.TimeCycle))
			
			#现在连锁礼包可触发，允许使用类型5 or timeCycleData.TriggerType == 5
			if timeCycleData.NeedCycle:
				raise Exception("ChainPackID %s 不支持循环已经触发后计时" % (item.ID))
		
		setCount = set(item.PackList)
		if len(setCount) != len(item.PackList):
			raise Exception("ChainPack的PackList有重复的PackID %s" % (item.ID))
		
		for packID in item.PackList:
			packCfg = Utils.getTableRowDataByPrimaryKey("Pack", packID)
			if packCfg is None:
				raise Exception("ChainPack的PackID:%s %s 不存在" % (item.ID, packID))
			
			if packCfg.PackType != 11:
				raise Exception("ChainPack的PackID:%s %s %s不是链式礼包(11)" % (item.ID, packID, packCfg.PackType))
	
	DailyPackTableData = Utils.getTableData("DailyPack")
	for item in DailyPackTableData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		packCfg = Utils.getTableRowDataByPrimaryKey("Pack", item.PackID)
		if packCfg.PackType != 7:
			raise Exception("DailyPack的PackID:%s %s 不是每日礼包" % (item.ID, item.PackID))
		
		packCfg = Utils.getTableRowDataByPrimaryKey("Pack", item.GroupID)
		if packCfg.PackType != 7:
			raise Exception("DailyPack的GroupID:%s %s 不是每日礼包" % (item.ID, item.GroupID))
	
	SoldierPackTableData = Utils.getTableData("SoldierPack")
	for item in SoldierPackTableData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		for packCfgID in item.GemPack:
			packCfg = Utils.getTableRowDataByPrimaryKey("Pack", packCfgID)
			if packCfg.PackType != 9:
				raise Exception("SoldierPack的GemPack:%s %s 士兵补偿礼包" % (item.ID, packCfgID))
		
		for packCfgID in item.Pack:
			packCfg = Utils.getTableRowDataByPrimaryKey("Pack", packCfgID)
			if packCfg.PackType != 9:
				raise Exception("SoldierPack的GemPack:%s %s 士兵补偿礼包" % (item.ID, packCfgID))


def deal_recommend_pack_data():
	RecommendPackTableData = Utils.getTableData("RecommendPack")
	for item in RecommendPackTableData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		if len(item.PackIDs) == 0:
			if item.TriggerType == 4: #创建礼包后
				continue
			raise Exception("RecommendPack ID: %s PackIDs不能为空" % item.ID)


def deal_actv_score_data():
	ActvScoreTableData = Utils.getTableData("ActvScore")
	ActvScoreMultiTableData = Utils.getTableData("ActvScoreMulti")
	for item in ActvScoreTableData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		ServerTaskIDs = []
		taskIds = item.TaskID
		TaskTypes = []
		for taskId in taskIds:
			taskData = Utils.getTableRowDataByPrimaryKey("ActvScoreTask", taskId)
			if taskData.TaskType > 0:
				ServerTaskIDs.append(taskData.ID)
				if taskData.TaskType not in TaskTypes:
					TaskTypes.append(taskData.TaskType)
		
		item.setAttrNameFieldDef("TaskTypes", DOMAIN_ALL, List(Int()), "任务类型")
		item.TaskTypes = TaskTypes
		
		item.setAttrNameFieldDef("ServerTaskIDs", DOMAIN_ALL, List(Int()), "服务器任务ID")
		item.ServerTaskIDs = ServerTaskIDs
	
	ContentIndexIds = Utils.getTableRowDataByPrimaryKey("ActvScoreGroup", "ContentIndexIds").ContentIndexIds
	TotalTaskCounts = {}
	for item in ActvScoreMultiTableData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		ContentID = item.ContentID
		if ContentID not in TotalTaskCounts:
			TotalTaskCounts[ContentID] = 0
		TotalTaskCounts[ContentID] += len(ContentIndexIds[item.ScoreGroup]["Vals"])
		ServerTaskIDs = []
		taskIds = item.TaskID
		TaskTypes = []
		for taskId in taskIds:
			taskData = Utils.getTableRowDataByPrimaryKey("ActvScoreTask", taskId)
			if taskData.TaskType > 0:
				ServerTaskIDs.append(taskData.ID)
				if taskData.TaskType not in TaskTypes:
					TaskTypes.append(taskData.TaskType)
		
		item.setAttrNameFieldDef("TaskTypes", DOMAIN_ALL, List(Int()), "任务类型")
		item.TaskTypes = TaskTypes
		
		item.setAttrNameFieldDef("ServerTaskIDs", DOMAIN_ALL, List(Int()), "服务器任务ID")
		item.ServerTaskIDs = ServerTaskIDs
	
	# 增加新行数据
	row = ActvScoreMultiTableData.addNewRow("TotalTaskCounts", DOMAIN_ALL, Dict(Int(), Int()), "活动总任务数量")
	setattr(row, "TotalTaskCounts", TotalTaskCounts)
	
	# 工会相关任务
	ActvScoreGuildTableData = Utils.getTableData("ActvScoreGuild")
	for item in ActvScoreGuildTableData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		for taskID in item.PersonalTaskID:
			taskData = Utils.getTableRowDataByPrimaryKey("ActvScoreTask", taskID)
			if taskData.TaskType == 0:
				raise Exception("ActvScoreGuild ID: %s TaskID: %s 任务类型错误" % (item.ID, taskID))
			
			taskTypeData = Utils.getTableRowDataByPrimaryKey("TaskType", taskData.TaskType)
			if taskTypeData.TaskTarget != 0:
				raise Exception("ActvScoreGuild ID: %s TaskID: %s 不是个人任务" % (item.ID, taskID))
		
		for taskID in item.GuildTaskID:
			taskData = Utils.getTableRowDataByPrimaryKey("ActvScoreTask", taskID)
			if taskData.TaskType == 0:
				raise Exception("ActvScoreGuild ID: %s TaskID: %s 任务类型错误" % (item.ID, taskID))
			
			taskTypeData = Utils.getTableRowDataByPrimaryKey("TaskType", taskData.TaskType)
			if taskTypeData.TaskTarget != 1:
				raise Exception("ActvScoreGuild ID: %s TaskID: %s 不是公会任务" % (item.ID, taskID))
	
	# 任务类型
	ActvScoreTaskData = Utils.getTableData("ActvScoreTask")
	for item in ActvScoreTaskData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		taskType = item.TaskType
		if taskType == 0:
			continue
		taskTypeData = Utils.getTableRowDataByPrimaryKey("TaskType", taskType)
		if not taskTypeData:
			raise Exception("TaskScoreTask ID: %s TaskType: %s 任务类型不存在" % (item.ID, taskType))
		paramCount = 1
		if item.Parameter1 > 0:
			paramCount += 1
		# ActvScoreTask 新增 Parameter2 列后，双参数任务（如 TaskType 656）也要计入。
		# ParamCount 由 TaskType.EventTxt 的占位符个数派生（{0}{1}{2} → 3），
		# 只算 Count+Parameter1 会永远差 1 个，导致这类任务导表必然报"参数个数不对"。
		# 存量行 Parameter2 为空(=0)，不进此分支，行为与之前完全一致。
		if item.Parameter2 > 0:
			paramCount += 1
		if taskTypeData.ParamCount != paramCount:
			raise Exception("TaskScoreTask ID: %s TaskType: %s 参数个数不对" % (item.ID, taskType))


def deal_item_obtain_data():
	ItemTableData = Utils.getTableData("Item")
	allObtainItemIDs = set({})
	obtainType2ItemIDs = {}
	
	for item in ItemTableData.table:
		if item.getPrimaryKey() != "ID":
			continue
		# 假道具不做检查
		if item.Type == 99:
			continue
		
		ObtainID = item.ObtainID
		if len(ObtainID) == 0:
			continue
		
		allObtainItemIDs.add(item.ID)
		for obtainID in ObtainID:
			if obtainID not in obtainType2ItemIDs:
				obtainType2ItemIDs[obtainID] = set({})
			obtainType2ItemIDs[obtainID].add(item.ID)
	
	invalidItemIDs = {}
	for obtainID in obtainType2ItemIDs:
		itemObtainCfg = Utils.getTableRowDataByPrimaryKey("ItemObtain", obtainID)
		if itemObtainCfg is None:
			raise Exception("ItemObtain配置错误 %s, itemIDs: %s" % (obtainID, obtainType2ItemIDs[obtainID]))
		ObtainType = itemObtainCfg.ObtainType
		rewardItemIDs = set({})
		if ObtainType == 1:
			itemID = itemObtainCfg.Value[0]
			itemCfg = Utils.getTableRowDataByPrimaryKey("Item", itemID)
			if itemCfg.UseEffect != 2:
				raise Exception("obtainID: %s 道具获取配置错误" % obtainID)
			rewardItemIDs = get_reward_item_ids(itemCfg.UseParameter[0])
		elif ObtainType == 2:
			shopItemID = itemObtainCfg.Value[0]
			shopItemCfg = Utils.getTableRowDataByPrimaryKey("ShopItemCfg", shopItemID)
			rewardItemIDs.add(shopItemCfg.ItemID)
		elif ObtainType == 3:
			if len(itemObtainCfg.Value) == 0:
				raise Exception("obtainID: %s 道具获取配置Value字段未配置" % obtainID)
			
			for giftID in itemObtainCfg.Value:
				packCfg = Utils.getTableRowDataByPrimaryKey("Pack", giftID)
				if packCfg is None:
					raise Exception("obtainID: %s 道具获取配置Value字段配置的礼包ID %s 不存在" % (obtainID, giftID))
				if packCfg.PackType == 7:
					DailyPackData = Utils.getTableData("DailyPack")
					for dailyPackItemData in DailyPackData.table:
						if dailyPackItemData.getPrimaryKey() != "ID":
							continue
						
						rewardItemIDs.update(get_reward_item_ids(dailyPackItemData.RewardID))
					
					DailyPackHeroData = Utils.getTableData("DailyPackHero")
					for dailyPackHeroItemData in DailyPackHeroData.table:
						if dailyPackHeroItemData.getPrimaryKey() != "ID":
							continue
						
						rewardItemIDs.add(dailyPackHeroItemData.PiecesID)
				elif packCfg.PackType == 6:
					GrowthFundData = Utils.getTableData("GrowthFund")
					for growthFoundItemData in GrowthFundData.table:
						if growthFoundItemData.getPrimaryKey() != "ID":
							continue
						
						rewardItemIDs.update(get_reward_item_ids(growthFoundItemData.RewardID))
				else:
					rewardItemIDs.update(get_reward_item_ids(packCfg.Content))
		
		elif ObtainType == 4:
			shopGroupID = itemObtainCfg.Value[0]
			shopGroupCfg = Utils.getTableRowDataByPrimaryKey("ShopGroupCfg", shopGroupID)
			for content in shopGroupCfg.Content:
				shopIds = Utils.getTableRowDataByPrimaryKey("ShopItemCfg", "ShopTypeInfos").ShopTypeInfos[content][
					"IDs"]
				for shopId in shopIds:
					shopItemCfgData = Utils.getTableRowDataByPrimaryKey("ShopItemCfg", shopId)
					rewardItemIDs.add(shopItemCfgData.ItemID)
		elif ObtainType == 8:  # 首充三档礼包跨日发放(PackFirstTier等)— 跳过 packCfg.Content 差集校验,允许 Item 在 Pack 的 Day2/Day3 任务奖励中发放而非 Day1 直发
			if len(itemObtainCfg.Value) == 0:
				raise Exception("obtainID: %s 道具获取配置Value字段未配置" % obtainID)
			for giftID in itemObtainCfg.Value:
				packCfg = Utils.getTableRowDataByPrimaryKey("Pack", giftID)
				if packCfg is None:
					raise Exception("obtainID: %s 道具获取配置Value字段配置的礼包ID %s 不存在" % (obtainID, giftID))
			# 故意不填充 rewardItemIDs:下方 line 971 if len(rewardItemIDs) > 0 短路,跳过差集校验
		elif ObtainType == 10:  # 活动窗内礼包页(通用) — Value 填礼包ID列表,客户端用竖排列表渲染(区别于 ObtainType=7 的横向翻页面板)
			if len(itemObtainCfg.Value) == 0:
				raise Exception("obtainID: %s 道具获取配置Value字段未配置" % obtainID)
			for giftID in itemObtainCfg.Value:
				packCfg = Utils.getTableRowDataByPrimaryKey("Pack", giftID)
				if packCfg is None:
					raise Exception("obtainID: %s 道具获取配置Value字段配置的礼包ID %s 不存在" % (obtainID, giftID))
				rewardItemIDs.update(get_reward_item_ids(packCfg.Content))
		elif ObtainType == 5:  # 玩法跳转
			jumpType = itemObtainCfg.JumpType
			if jumpType == 16 or jumpType == 20 or jumpType == 21:  # 采集、vip、科研
				if len(itemObtainCfg.Value) == 0:
					raise Exception("obtainID: %s 道具获取配置Value字段未配置" % obtainID)
				
				param = itemObtainCfg.Value[0]
				if jumpType == 16:  # 采集
					gatheringCfg = Utils.getTableRowDataByPrimaryKey("Gathering", param)
					if gatheringCfg is None:
						raise Exception("obtainID: %s 道具获取配置Value[0] %s 未能查找到相关Gathering配置" % obtainID,
						                param)
				
				elif jumpType == 20:  # vip
					if param != 0:
						vipCfg = Utils.getTableRowDataByPrimaryKey("Vip", param)
						if vipCfg is None:
							raise Exception("obtainID: %s 道具获取配置Value[0] %s 未能查找到相关Vip配置" % obtainID,
							                param)
		
		# elif jumpType == 21:  # 科研不判断 科技使用的是配置表中字段 不是ID
		#     researchCfg = Utils.getTableRowDataByPrimaryKey("Research", param)
		#     if researchCfg is None:
		#         raise Exception("obtainID: %s 道具获取配置Value[0] %s 未能查找到相关Research配置" % obtainID, param)
		
		if len(rewardItemIDs) > 0:
			subItemIDs = obtainType2ItemIDs[obtainID] - rewardItemIDs
			if len(subItemIDs) > 0:
				# 英雄碎片转换英雄的道具不做检查
				removeSubItemIDs = set({})
				for subItemID in subItemIDs:
					if 51001 <= subItemID <= 51999:  # 英雄碎片转换英雄
						heroID = 50000 + subItemID % 1000
						if heroID in rewardItemIDs:
							removeSubItemIDs.add(subItemID)
				
				for subItemID in removeSubItemIDs:
					subItemIDs.remove(subItemID)
			
			if len(subItemIDs) > 0:
				invalidItemIDs[obtainID] = set(subItemIDs)
	
	if len(invalidItemIDs) > 0:
		raise Exception("ItemObtain配置获取错误 %s" % (invalidItemIDs))


def deal_hero_skill_data():
	SKILL_USE_SCENE_BATTLE = 1  # 战斗
	SKILL_USE_SCENE_ACTIVE = 2  # 主动技能
	SKILL_USE_TROOP = 3  # 部队
	SKILL_USE_PLAYER = 4  # 玩家
	SKILL_USE_BATTLE_WONDER = 5  # 奇观
	SKILL_USE_BATTLE_CITY = 6  # 城市
	SKILL_USE_INTELLIGENCE_MONSTER = 7  # 情报
	SKILL_USE_RALLY_MEMBER = 9  # 集结成员
	
	BATTLE_SKILL_USE_TYPES = set({SKILL_USE_SCENE_BATTLE, SKILL_USE_BATTLE_WONDER, SKILL_USE_BATTLE_CITY})
	
	HeroSkillTableData = Utils.getTableData("HeroSkill")
	INVALID_PROPERTY_IDS = set({2000, 2001})
	ITEM_BOOT_PROPERTY_IDS = set({2033, 2034, 2035})
	
	FatalStrikePropType = 2101
	
	ImmuneDamagePropType = 2102
	
	FATAL_STRIKE_DAMAGE = 9000000000000000000
	
	FatalStrikeSkills = set({})
	RallyMemberSkills = set({})
	SkillCds = set({})
	
	Ratio = 0
	PropNum = 1
	EffectsValue = 2
	Duration = 3
	OppoValue = 4
	SkillMultiple = 5
	NeedSoldier = 6
	PropNum2 = 7
	PropNum3 = 8
	ItemCostRate = 9
	ItemCostNum = 10
	OtherPropNum = 11
	OtherPropNum2 = 12
	OtherPropNum3 = 13
	SkillUseNum = 14
	
	SkillCD = -1  # 自定义
	
	Index2AttrName = {
		Ratio: "Ratio",
		PropNum: "PropNum",
		EffectsValue: "EffectsValue",
		Duration: "Duration",
		OppoValue: "OppoValue",
		SkillCD: "SkillCD",
		SkillMultiple: "PropNumMultiple",
		NeedSoldier: "NeedSoldier",
		PropNum2: "PropNum2",
		PropNum3: "PropNum3",
		ItemCostRate: "ItemCostRate",
		ItemCostNum: "ItemCostNum",
		OtherPropNum: "OtherPropNum",
		OtherPropNum2: "OtherPropNum2",
		OtherPropNum3: "OtherPropNum3",
		SkillUseNum: "SkillUseNum",
	}
	
	SpecialTypeTime = 1
	Index2SpecialType = {
		Duration: SpecialTypeTime,  # 处理时间
		SkillCD: SpecialTypeTime,  # 技能CD
	}
	
	SkillUpSpecialTypes = {}
	GroupID2IDs = {}
	SkillId2TriggerScene = Utils.getTableRowDataByPrimaryKey("HeroSkill", "SkillId2TriggerScene").SkillId2TriggerScene
	SkillId2TriggerOppo = Utils.getTableRowDataByPrimaryKey("HeroSkill", "SkillId2TriggerOppo").SkillId2TriggerOppo
	MaxSkillLevels = Utils.getTableRowDataByPrimaryKey("HeroSkill", "MaxSkillLevels").MaxSkillLevels
	OriginSkillId2TriggerScene = {}
	ALL_PROP_KEYS = ["PropType", "PropType2", "PropType3", "OtherPropType", "OtherPropType2", "OtherPropType3"]
	ALL_PROP_NUMS = ["PropNum", "PropNum2", "PropNum3", "OtherPropNum", "OtherPropNum2", "OtherPropNum3"]
	
	PROP_KEYS = ["PropType", "PropType2", "PropType3"]
	NEED_HERO_STAR_UNLOCK_SKILLS = set({})
	PROP_KEY_OTHERS = ["OtherPropType", "OtherPropType2", "OtherPropType3"]
	for item in HeroSkillTableData.table:
		if item.getPrimaryKey() != "Id":
			continue
		
		isItemBoot = False
		triggeerScene = SkillId2TriggerScene[item.SkillId]
		
		if len(item.StarAddProp) > 0:
			NEED_HERO_STAR_UNLOCK_SKILLS.add(item.SkillId)
		
		for i in range(len(ALL_PROP_KEYS)):
			propTypeKey = ALL_PROP_KEYS[i]
			propNumKey = ALL_PROP_NUMS[i]
			
			isOtherProp = propTypeKey in PROP_KEY_OTHERS
			propType = getattr(item, propTypeKey)
			if propType:
				buffCfg = Utils.getTableRowDataByPrimaryKey("BuffTemplate", propType)
				attrID = buffCfg.TableAttrID
				if not isItemBoot:
					isItemBoot = attrID in ITEM_BOOT_PROPERTY_IDS
				
				if attrID == FatalStrikePropType and getattr(item, propNumKey) == -1:
					setattr(item, propNumKey, FATAL_STRIKE_DAMAGE)
					if isOtherProp:
						item.OtherAffixInfos[propType] = FATAL_STRIKE_DAMAGE
					else:
						item.AffixInfos[propType] = FATAL_STRIKE_DAMAGE
					FatalStrikeSkills.add(item.SkillId)
				
				if attrID == ImmuneDamagePropType and getattr(item, propNumKey) == -1:
					setattr(item, propNumKey, FATAL_STRIKE_DAMAGE)
					if isOtherProp:
						item.OtherAffixInfos[propType] = FATAL_STRIKE_DAMAGE
					else:
						item.AffixInfos[propType] = FATAL_STRIKE_DAMAGE
				
				if attrID in INVALID_PROPERTY_IDS:
					if triggeerScene in BATTLE_SKILL_USE_TYPES:
						OriginSkillId2TriggerScene[item.SkillId] = triggeerScene
						SkillId2TriggerScene[item.SkillId] = SKILL_USE_TROOP
						triggeerScene = SKILL_USE_TROOP
		
		if triggeerScene == SKILL_USE_RALLY_MEMBER:
			# 英雄走 220320（属性生效），船只走 220321 / 220322（同舟共济攻击 / 防御贡献），运行时两条通道各读各的词条
			isShipSkill = Utils.getTableRowDataByPrimaryKey("ShipSkill", item.SkillId) is not None
			expectPropType = 220321 if isShipSkill else 220320
			if item.PropType != expectPropType:
				raise Exception("技能ID %s 配置了集结成员触发场景 PropType必须是%s" % (item.SkillId, expectPropType))
			if item.PropType2 and (not isShipSkill or item.PropType2 != 220322):
				raise Exception("技能ID %s 配置了集结成员触发场景 PropType2只能是220322（船只同舟共济防御贡献）" % (item.SkillId))
			RallyMemberSkills.add(item.SkillId)
		
		if item.SkillId not in GroupID2IDs:
			GroupID2IDs[item.SkillId] = []
		GroupID2IDs[item.SkillId].append(item.Id)
		
		skillInfoCfg = Utils.getTableRowDataByPrimaryKey("HeroSkillInfo", item.SkillId)
		
		if not skillInfoCfg.NeedAutoUse:
			skillInfoCfg.NeedAutoUse = item.UseItem > 0
		
		if skillInfoCfg.NeedAutoUse:
			if triggeerScene != SKILL_USE_SCENE_ACTIVE:
				raise Exception("技能ID %s 配置了消耗了物品 自动使用 触发场景必须是主动技能" % (item.SkillId))
		
		if skillInfoCfg.OtherSkill:
			maxLevel = MaxSkillLevels.get(item.SkillId)
			otherSkillCount = len(skillInfoCfg.OtherSkill)
			for i in range(0, otherSkillCount, 2):
				otherSkillLevel = MaxSkillLevels.get(skillInfoCfg.OtherSkill[i])
				if otherSkillLevel != maxLevel:
					raise Exception(
						"技能ID %s 的OtherSkill %s 等级 %s 必须等于本技能最大等级 %s" % (
							item.SkillId, skillInfoCfg.OtherSkill[i], otherSkillLevel, maxLevel))
		
		DescServoNum = skillInfoCfg.DescServoNum
		DescParams = []
		DescSpecialTypes = {}
		triggerOppo = SkillId2TriggerOppo[item.SkillId]
		i = 0
		for no in DescServoNum:
			if no not in Index2AttrName:
				raise Exception("技能ID %s 的DescServoNum %s 不在范围内" % (item.SkillId, no))
			
			if no == OppoValue:
				if triggerOppo == SKILL_USE_SCENE_ACTIVE:
					no = SkillCD
			
			if no == SkillMultiple:
				val = skillInfoCfg.PropNumMultiple
			else:
				val = getattr(item, Index2AttrName[no])
				if not val:
					raise Exception("技能ID %s 的DescServoNum %s 为空" % (item.SkillId, no))
			
			specialType = Index2SpecialType.get(no)
			if specialType:
				DescSpecialTypes[i] = specialType
			
			if isItemBoot and (no == PropNum or no == PropNum2):
				valStr = "%.02f" % round(val / 10000, 2)
				valStr = deal_float_val(valStr)
			else:
				valStr = get_skill_desc_str_val(item, val, no, triggerOppo)
			DescParams.append(valStr)
			
			i += 1
		
		item.setAttrNameFieldDef("DescParams", DOMAIN_CLIENT, List(Str(), ), "技能描述参数")
		item.DescParams = DescParams
		
		item.setAttrNameFieldDef("DescSpecialTypes", DOMAIN_CLIENT, Dict(Int(), Int()), "技能描述参数特殊类型")
		item.DescSpecialTypes = DescSpecialTypes
		
		DescUpServoNum = skillInfoCfg.DescUpServoNum
		DescUpParams = []
		DescUpSpecialTypes = {}
		ii = 0
		for no in DescUpServoNum:
			if no not in Index2AttrName:
				raise Exception("技能ID %s 的DescUpServoNum %s 不在范围内" % (item.SkillId, no))
			
			if no == OppoValue:
				if triggerOppo == SKILL_USE_SCENE_ACTIVE:
					no = SkillCD
			
			if no == SkillMultiple:
				val = skillInfoCfg.PropNumMultiple
			else:
				val = getattr(item, Index2AttrName[no])
				if not val:
					raise Exception("技能ID %s 的DescUpServoNum %s 为空" % (item.SkillId, no))
			
			specialType = Index2SpecialType.get(no)
			if specialType:
				DescUpSpecialTypes[ii] = specialType
			
			if isItemBoot and (no == PropNum or no == PropNum2):
				valStr = "%.02f" % round(val / 10000, 2)
				valStr = deal_float_val(valStr)
			else:
				valStr = get_skill_desc_str_val(item, val, no, triggerOppo)
			DescUpParams.append(valStr)
			
			ii += 1
		
		item.setAttrNameFieldDef("DescUpParams", DOMAIN_CLIENT, List(Str(), ), "技能升级描述参数")
		item.DescUpParams = DescUpParams
		
		item.setAttrNameFieldDef("DescUpSpecialTypes", DOMAIN_CLIENT, Dict(Int(), Int()), "技能升级描述参数特殊类型")
		item.DescUpSpecialTypes = DescUpSpecialTypes
		
		if item.SkillCD > 0:
			SkillCds.add(item.SkillId)
		
		for i in range(len(ALL_PROP_KEYS)):
			propTypeKey = ALL_PROP_KEYS[i]
			propNumKey = ALL_PROP_NUMS[i]
			delattr(item, propTypeKey)
			delattr(item, propNumKey)
	
	for skillID in SkillUpSpecialTypes:
		skillInfoCfg = Utils.getTableRowDataByPrimaryKey("HeroSkillInfo", skillID)
		skillInfoCfg.setAttrNameFieldDef("SkillUpSpecialTypes", DOMAIN_CLIENT, Int(), "技能升级描述参数特殊类型")
		skillInfoCfg.SkillUpSpecialTypes = SkillUpSpecialTypes[skillID]
	
	for skillID in SkillId2TriggerScene:
		skillInfoCfg = Utils.getTableRowDataByPrimaryKey("HeroSkillInfo", skillID)
		skillInfoCfg.setAttrNameFieldDef("OriginTriggerScene", DOMAIN_ALL, Int(), "原触发场景")
		skillInfoCfg.OriginTriggerScene = OriginSkillId2TriggerScene.get(skillID, SkillId2TriggerScene[skillID])
	
	# invalidSkillID = set({})
	UnionSkillList = Utils.getTableRowDataByPrimaryKey("ConstCfg", "UnionSkillList").UnionSkillList
	for skillID in SkillCds:
		skillInfoCfg = Utils.getTableRowDataByPrimaryKey("HeroSkillInfo", skillID)
		skillInfoCfg.OriginTriggerScene = OriginSkillId2TriggerScene.get(skillID, SkillId2TriggerScene[skillID])
		# if not skillInfoCfg.IsSweetheartBoost and not skillInfoCfg.IsAllowColddown:
		# 	invalidSkillID.add(skillID)
		skillInfoCfg.IsAllowColddown = (not skillInfoCfg.IsSweetheartBoost) and (skillID not in UnionSkillList)
	
	# if len(invalidSkillID) > 0:
	# 	raise Exception("技能IDs %s 必须要填技能冷却恢复" % invalidSkillID)
	
	# 增加新行数据
	HeroSkillInfoTableData = Utils.getTableData("HeroSkillInfo")
	row = HeroSkillInfoTableData.addNewRow("FatalStrikeSkills", DOMAIN_ALL, List(Int()), "致命一击技能IDs")
	setattr(row, "FatalStrikeSkills", list(FatalStrikeSkills))
	
	# 增加新行数据
	row = HeroSkillInfoTableData.addNewRow("RallyMemberSkills", DOMAIN_ALL, List(Int()), "集结生效技能IDs")
	setattr(row, "RallyMemberSkills", list(RallyMemberSkills))
	
	# 增加新行数据
	row = HeroSkillInfoTableData.addNewRow("NeedUnlockStarSkills", DOMAIN_ALL, List(Int()),
	                                       "需要检查英雄星级解锁的技能IDs")
	setattr(row, "NeedUnlockStarSkills", list(NEED_HERO_STAR_UNLOCK_SKILLS))


def deal_mecha_skill_data():
	"""机甲技能后处理，参考 deal_hero_skill_data，机甲无部分英雄技能参数则忽略对应处理。INVALID_PROPERTY_IDS 为 6007、6008"""
	SKILL_USE_SCENE_BATTLE = 1  # 战斗
	SKILL_USE_SCENE_ACTIVE = 2  # 主动技能
	SKILL_USE_TROOP = 3  # 部队
	SKILL_USE_PLAYER = 4  # 玩家
	SKILL_USE_BATTLE_WONDER = 5  # 奇观
	SKILL_USE_BATTLE_CITY = 6  # 城市
	
	BATTLE_SKILL_USE_TYPES = set({SKILL_USE_SCENE_BATTLE, SKILL_USE_BATTLE_WONDER, SKILL_USE_BATTLE_CITY})
	
	MechaskillTableData = Utils.getTableData("MechaSkill")
	if MechaskillTableData is None:
		return
	
	INVALID_PROPERTY_IDS = set({6007, 6008})
	ITEM_BOOT_PROPERTY_IDS = set({2033, 2034, 2035})
	
	SkillCds = set({})
	GroupID2IDs = {}
	SkillId2TriggerScene = Utils.getTableRowDataByPrimaryKey("MechaSkill", "SkillId2TriggerScene").SkillId2TriggerScene
	SkillId2TriggerOppo = Utils.getTableRowDataByPrimaryKey("MechaSkill", "SkillId2TriggerOppo").SkillId2TriggerOppo
	OriginSkillId2TriggerScene = {}
	# 机甲 PropType/PropNum 与英雄主槽一致（共 3 槽），无 OtherProp*
	ALL_PROP_KEYS = ["PropType", "PropType2", "PropType3"]
	ALL_PROP_NUMS = ["PropNum", "PropNum2", "PropNum3"]
	# 与英雄技能保持一致
	Ratio = 0
	PropNum = 1
	EffectsValue = 2
	Duration = 3
	OppoValue = 4
	SkillMultiple = 5
	NeedSoldier = 6
	PropNum2 = 7
	PropNum3 = 8
	ItemCostRate = 9
	ItemCostNum = 10
	OtherPropNum = 11
	OtherPropNum2 = 12
	OtherPropNum3 = 13
	SkillUseNum = 14
	
	SkillCD = -1  # 自定义
	
	Index2AttrName = {
		Ratio: "Ratio",
		PropNum: "PropNum",
		EffectsValue: "EffectsValue",
		Duration: "Duration",
		OppoValue: "OppoValue",
		SkillCD: "SkillCD",
		SkillMultiple: "PropNumMultiple",
		NeedSoldier: "NeedSoldier",
		PropNum2: "PropNum2",
		PropNum3: "PropNum3",
		ItemCostRate: "ItemCostRate",
		ItemCostNum: "ItemCostNum",
		OtherPropNum: "OtherPropNum",
		OtherPropNum2: "OtherPropNum2",
		OtherPropNum3: "OtherPropNum3",
		SkillUseNum: "SkillUseNum",
	}
	
	SpecialTypeTime = 1
	Index2SpecialType = {
		Duration: SpecialTypeTime,  # 处理时间
		SkillCD: SpecialTypeTime,  # 技能CD
	}

	SpecialPropIds = set({6004, 6005, 6011})  # 6011=海妖对海妖伤害(MechaDamageVsMechaPctAdd)，万分比需显示为百分比

	# 海妖对海妖(6011)展示值需乘默认承伤系数（X3NEW-1135）：原始 PropNum 是战斗结算用值，
	# 描述展示要换算成 原始值 × MechaVsMechaSufferRatio，避免玩家看到的数字比实际加伤偏大。
	MechaVsMechaAttrId = 6011
	MechaVsMechaSufferRatio = Utils.getTableRowDataByPrimaryKey("ConstCfg", "MechaVsMechaSufferRatio").MechaVsMechaSufferRatio

	for item in MechaskillTableData.table:
		if item.getPrimaryKey() != "Id":
			continue
		
		isItemBoot = False
		triggeerScene = SkillId2TriggerScene[item.SkillId]
		
		for i in range(len(ALL_PROP_KEYS)):
			propTypeKey = ALL_PROP_KEYS[i]
			propNumKey = ALL_PROP_NUMS[i]
			propType = getattr(item, propTypeKey, None)
			if propType:
				buffCfg = Utils.getTableRowDataByPrimaryKey("BuffTemplate", propType)
				attrID = buffCfg.TableAttrID
				if not isItemBoot:
					isItemBoot = attrID in ITEM_BOOT_PROPERTY_IDS
				if attrID in INVALID_PROPERTY_IDS:
					if triggeerScene in BATTLE_SKILL_USE_TYPES:
						OriginSkillId2TriggerScene[item.SkillId] = triggeerScene
						SkillId2TriggerScene[item.SkillId] = SKILL_USE_TROOP
						triggeerScene = SKILL_USE_TROOP
		
		if item.SkillId not in GroupID2IDs:
			GroupID2IDs[item.SkillId] = []
		GroupID2IDs[item.SkillId].append(item.Id)
		
		skillInfoCfg = Utils.getTableRowDataByPrimaryKey("MechaSkillInfo", item.SkillId)
		DescServoNum = skillInfoCfg.DescServoNum
		DescParams = []
		DescSpecialTypes = {}
		triggerOppo = SkillId2TriggerOppo[item.SkillId]
		i = 0
		for no in DescServoNum:
			if no not in Index2AttrName:
				raise Exception("技能ID %s 的DescServoNum %s 不在范围内" % (item.SkillId, no))
			
			if no == OppoValue:
				if triggerOppo == SKILL_USE_SCENE_ACTIVE:
					no = SkillCD
			
			if no == SkillMultiple:
				val = skillInfoCfg.PropNumMultiple
			else:
				val = getattr(item, Index2AttrName[no])
				if not val:
					raise Exception("技能ID %s 的DescServoNum %s 为空" % (item.SkillId, no))
			
			specialType = Index2SpecialType.get(no)
			if specialType:
				DescSpecialTypes[i] = specialType
			
			isProp = no == PropNum or no == PropNum2 or no == PropNum3
			if isProp:
				# PropNum/PropNum2/PropNum3 为数值；BuffTemplate 主键在同槽位的 PropType*（与 get_skill_desc_str_val 一致）
				if no == PropNum:
					propTypeId = item.PropType
				elif no == PropNum2:
					propTypeId = item.PropType2
				else:
					propTypeId = item.PropType3
				buffCfg = Utils.getTableRowDataByPrimaryKey("BuffTemplate", propTypeId)
				if buffCfg is None:
					raise Exception("机甲技能 Id=%s SkillId=%s 描述槽位 PropNum/PropNum2/PropNum3 对应 PropType=%s 在 BuffTemplate 中不存在" % (item.Id, item.SkillId, propTypeId))
				attrID = buffCfg.TableAttrID
				if isItemBoot:
					valStr = "%.02f" % round(val / 10000, 2)
					valStr = deal_float_val(valStr)
				elif attrID in SpecialPropIds:
					dispVal = val * MechaVsMechaSufferRatio / 10000 if attrID == MechaVsMechaAttrId else val
					valStr = "%.02f" % round(100.0 * dispVal / 10000, 2)
					valStr = deal_float_val(valStr) + "%"
				else:
					valStr = get_skill_desc_str_val(item, val, no, triggerOppo)
			else:
				valStr = get_skill_desc_str_val(item, val, no, triggerOppo)
			DescParams.append(valStr)
			
			i += 1
		
		item.setAttrNameFieldDef("DescParams", DOMAIN_CLIENT, List(Str(), ), "技能描述参数")
		item.DescParams = DescParams
		
		item.setAttrNameFieldDef("DescSpecialTypes", DOMAIN_CLIENT, Dict(Int(), Int()), "技能描述参数特殊类型")
		item.DescSpecialTypes = DescSpecialTypes
		
		DescUpServoNum = skillInfoCfg.DescUpServoNum
		DescUpParams = []
		DescUpSpecialTypes = {}
		ii = 0
		for no in DescUpServoNum:
			if no not in Index2AttrName:
				raise Exception("技能ID %s 的DescUpServoNum %s 不在范围内" % (item.SkillId, no))
			
			if no == OppoValue:
				if triggerOppo == SKILL_USE_SCENE_ACTIVE:
					no = SkillCD
			
			if no == SkillMultiple:
				val = skillInfoCfg.PropNumMultiple
			else:
				val = getattr(item, Index2AttrName[no])
				if not val:
					raise Exception("技能ID %s 的DescUpServoNum %s 为空" % (item.SkillId, no))
			
			specialType = Index2SpecialType.get(no)
			if specialType:
				DescUpSpecialTypes[ii] = specialType
			
			isProp = no == PropNum or no == PropNum2 or no == PropNum3
			if isProp:
				if no == PropNum:
					propTypeId = item.PropType
				elif no == PropNum2:
					propTypeId = item.PropType2
				else:
					propTypeId = item.PropType3
				buffCfg = Utils.getTableRowDataByPrimaryKey("BuffTemplate", propTypeId)
				if buffCfg is None:
					raise Exception("机甲技能 Id=%s SkillId=%s 升级描述槽位对应 PropType=%s 在 BuffTemplate 中不存在" % (item.Id, item.SkillId, propTypeId))
				attrID = buffCfg.TableAttrID
				if isItemBoot:
					valStr = "%.02f" % round(val / 10000, 2)
					valStr = deal_float_val(valStr)
				elif attrID in SpecialPropIds:
					dispVal = val * MechaVsMechaSufferRatio / 10000 if attrID == MechaVsMechaAttrId else val
					valStr = "%.02f" % round(100.0 * dispVal / 10000, 2)
					valStr = deal_float_val(valStr) + "%"
				else:
					valStr = get_skill_desc_str_val(item, val, no, triggerOppo)
			else:
				valStr = get_skill_desc_str_val(item, val, no, triggerOppo)
			DescUpParams.append(valStr)
			
			ii += 1
		
		item.setAttrNameFieldDef("DescUpParams", DOMAIN_CLIENT, List(Str(), ), "技能升级描述参数")
		item.DescUpParams = DescUpParams
		
		item.setAttrNameFieldDef("DescUpSpecialTypes", DOMAIN_CLIENT, Dict(Int(), Int()), "技能升级描述参数特殊类型")
		item.DescUpSpecialTypes = DescUpSpecialTypes
		
		for i in range(len(ALL_PROP_KEYS)):
			propTypeKey = ALL_PROP_KEYS[i]
			propNumKey = ALL_PROP_NUMS[i]
			if hasattr(item, propTypeKey):
				delattr(item, propTypeKey)
			if hasattr(item, propNumKey):
				delattr(item, propNumKey)
	
	for skillID in SkillId2TriggerScene:
		skillInfoCfg = Utils.getTableRowDataByPrimaryKey("MechaSkillInfo", skillID)
		skillInfoCfg.setAttrNameFieldDef("OriginTriggerScene", DOMAIN_ALL, Int(), "原触发场景")
		skillInfoCfg.OriginTriggerScene = OriginSkillId2TriggerScene.get(skillID, SkillId2TriggerScene[skillID])

PropDoubles = {}


def get_skill_desc_str_val(item, val, no, triggerOppo):
	if no == 0 or no == 9:
		valStr = "%.02f" % round(100.0 * val / 10000, 2)
		valStr = deal_float_val(valStr) + "%"
	elif no == 1 or no == 7 or no == 8 or no == 11 or no == 12 or no == 13:
		global PropDoubles
		if no == 1:
			propType = getattr(item, "PropType")
		elif no == 7:
			propType = getattr(item, "PropType2")
		elif no == 8:
			propType = getattr(item, "PropType3")
		elif no == 11:
			propType = getattr(item, "OtherPropType")
		elif no == 12:
			propType = getattr(item, "OtherPropType2")
		elif no == 13:
			propType = getattr(item, "OtherPropType3")
		
		if propType not in PropDoubles:
			buffCfg = Utils.getTableRowDataByPrimaryKey("BuffTemplate", propType)
			if buffCfg.AffixCalcType == 2 or buffCfg.AffixCalcType == 4:
				PropDoubles[propType] = True
			else:
				tableAttrID = buffCfg.TableAttrID
				propertyCfg = Utils.getTableRowDataByPrimaryKey("Property", tableAttrID)
				if propertyCfg.ValType == 2:
					PropDoubles[propType] = True
				else:
					PropDoubles[propType] = False
		
		double = PropDoubles[propType]
		if double:
			valStr = "%.02f" % round(100.0 * val / 10000, 2)
			valStr = deal_float_val(valStr) + "%"
		else:
			valStr = str(val)
	elif no == 2:
		valStr = str(val[0])
	elif no == 4:
		if triggerOppo == 4:
			valStr = "%.02f" % round(100.0 * val / 10000, 2)
			valStr = deal_float_val(valStr) + "%"
		else:
			valStr = str(val)
	elif no == -1:
		valStr = str(val)
	elif no == 5:
		valStr = "%.02f" % round(val / 10000, 2)
		valStr = deal_float_val(valStr)
	elif no == 3 or no == 6 or no == 14 or no == 10:
		valStr = str(val)
	return valStr


def deal_float_val(valStr):
	valStr = valStr.rstrip("0")
	if valStr.endswith("."):
		valStr = valStr[:-1]
	return valStr


def deal_function_unlock_data():
	FunctionUnlockTableData = Utils.getTableData("FunctionUnlock")
	import RowObjTransform
	dependFuncUnlockconfigs = RowObjTransform.getDependConfigs()["FunctionUnlock"]
	serverUsedFunctionTypes = set({})
	needRecordUnlockTime = []
	IDTable = {}
	enum_name_table = {}
	
	for item in FunctionUnlockTableData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		enumName = item.EnumName
		IDTable[enumName] = item.ID
		enum_name_table[enumName] = item.EnumNotes
		
		id = item.ID
		if id in dependFuncUnlockconfigs or item.TimeLimit > 0:
			item.SeverLimit = True
		
		if item.SeverLimit:
			serverUsedFunctionTypes.add(item.ID)
		
		if item.TimeLimit > 0:
			timeCycleData = Utils.getTableRowDataByPrimaryKey("TimeCycle", item.TimeLimit)
			if not timeCycleData:
				raise Exception("FunctionUnlock ID: %s TimeLimitID: %s 配置错误" % (item.ID, item.TimeLimit))
			if timeCycleData.TriggerType == 5:
				needRecordUnlockTime.append(item.ID)
		
		delattr(item, "EnumName")
		delattr(item, "EnumNotes")
	
	# 增加新行数据
	row = FunctionUnlockTableData.addNewRow("NeedRecordUnlockTime", DOMAIN_ALL, List(Int()), "记录解锁时间")
	setattr(row, "NeedRecordUnlockTime", needRecordUnlockTime)
	
	# 增加新行数据
	row = FunctionUnlockTableData.addNewRow("ServerUsedIDs", DOMAIN_ALL, List(Int()), "服务器使用的功能ID")
	setattr(row, "ServerUsedIDs", list(serverUsedFunctionTypes))
	
	# 生成代码
	GenNumericCode.gen_function_type(IDTable, enum_name_table, serverUsedFunctionTypes)


# 缚饰开放期框架活动组(ActvGroup)，与代码常量 ActivityConst.ACTIVITY_SIREN_TRAPPING_GROUP_ID 一致
SIREN_TRAPPING_GROUP_ID = 171


def deal_actv_online_data():
	SingleServerActivityTypeTimeCycleIds = Utils.getTableRowDataByPrimaryKey("ActvOnline",
	                                                                         "SingleServerActivityTypeTimeCycleIds").SingleServerActivityTypeTimeCycleIds
	for timeCycleId in SingleServerActivityTypeTimeCycleIds:
		timeCycleData = Utils.getTableRowDataByPrimaryKey("TimeCycle", timeCycleId)
		if not timeCycleData:
			raise Exception("ActvOnline配置错误：TimeCycleID不存在 timeCycleId :%s activityIds: %s" % (
				timeCycleId, SingleServerActivityTypeTimeCycleIds[timeCycleId]))
		if timeCycleData.TriggerType != 1 and timeCycleData.TriggerType != 2  and timeCycleData.TriggerType != 6:
			raise Exception("ActvOnline配置错误：必须是绝对时间或者服务器开启时间 timeCycleId :%s activityIds: %s" % (
				timeCycleId, SingleServerActivityTypeTimeCycleIds[timeCycleId]))
	
	CrossServerActivityTypeTimeCycleIds = Utils.getTableRowDataByPrimaryKey("ActvOnline",
	                                                                        "CrossServerActivityTypeTimeCycleIds").CrossServerActivityTypeTimeCycleIds
	# 跨服活动的 timeCycle 允许两种触发方式：1=绝对时间；7=固定周循环（锚定运营定死的纪元周一，供跨服周循环活动用）。
	# 其余类型（开服/注册/海域时间）依赖 ServerInfoMgr，CenterServer 禁用了该模块算不出锚点，配了运行时不会触发。
	CROSS_SERVER_ALLOWED_TRIGGER_TYPES = (1, 7)
	for timeCycleId in CrossServerActivityTypeTimeCycleIds:
		timeCycleData = Utils.getTableRowDataByPrimaryKey("TimeCycle", timeCycleId)
		if not timeCycleData:
			raise Exception("ActvOnline配置错误：TimeCycleID不存在 timeCycleId :%s activityIds: %s" % (
				timeCycleId, CrossServerActivityTypeTimeCycleIds[timeCycleId]))
		if timeCycleData.TriggerType not in CROSS_SERVER_ALLOWED_TRIGGER_TYPES:
			raise Exception("ActvOnline配置错误：跨服活动必须是绝对时间(1)或固定周循环(7) timeCycleId :%s activityIds: %s" % (
				timeCycleId, CrossServerActivityTypeTimeCycleIds[timeCycleId]))
	
	PlayerActivityIds = Utils.getTableRowDataByPrimaryKey("ActvOnline",
	                                                      "PlayerActivityIds").PlayerActivityIds
	PlayerActivityIdsSet = set(PlayerActivityIds)
	ActvOnlineTableData = Utils.getTableData("ActvOnline")
	
	ACTV_TYPE_KVK_REVIVE_SOLDIER = 23  # KVK复活士兵
	ACTV_TYPE_KVK_CROSS_PREPARE = 24  # 跨服准备阶段
	ACTV_TYPE_KVK_SEASON = 30  # KVK赛季活动
	ACTV_TYPE_WONDER_SCORE = 59  # 奇观积分赛
	ACTV_TYPE_BUILDING_QUEUE = 61  # 建筑队列
	ACTV_TYPE_WEEKLY_CARD = 70  # 活动周卡（与 61 同为后台/iGame 开活动，无 TimeCycle）
	ACTV_TYPE_WC_GUESS = 71  # 世界杯竞猜（靠比赛日程触发，无 TimeCycle）
	ACTV_TYPE_VOYAGE = 28  # 大富翁/航海（成就礼包版等可无 TimeCycle，靠成就触发/主活动 ActvGroupSchedule 调度）
	ACTV_TYPE_COIN_PUSHER = 65  # 推币机
	ACTV_TYPE_SLG_METEOR_WAR = 68  # 陨星之争（SLG版，跨服版 TimeController 留空由服务器调度）
	# ↓ 节日活动支持 TimeController=0（靠 iGame 部署 submit 控时，不挂日历 TC），2026-06-22 深海节加
	ACTV_TYPE_TASK = 5  # 累充/任务
	ACTV_TYPE_MULTI_STAGE_RANK = 7  # 最佳酒馆/多阶段积分
	ACTV_TYPE_LUCKY_WHEEL = 10  # 转盘
	ACTV_TYPE_EXCHANGE = 13  # 兑换商店
	ACTV_TYPE_BATTLE_PASS_SCORE = 22  # 积分BP
	ACTV_TYPE_WISHING_POOL = 50  # 许愿池
	ACTV_TYPE_VISIT_PACK = 56  # 拜访礼包
	ACTV_TYPE_RESIGN = 14  # 补签/签到（世界杯签到，TimeController=0，2026-06-23 世界杯加）
	ACTV_TYPE_CRAFTING = 15  # 开箱/制作（世界杯开箱，TimeController=0，2026-06-23 世界杯加）
	ACTV_TYPE_DECORATION_LADDER = 63  # 装饰阶梯礼包（链式礼包/ChainPack驱动，TimeController=0，2026-06-23 深海节加）
	ACTV_TYPE_BATTLE_PASS = 11  # 战斗通行证（BP-新手主线等，TimeController=0）
	ACTV_TYPE_LOGIN_PURCHASE = 27  # 付费登录/英雄养成手册（双版本102702走后台iGame触发，TimeController=0，2026-07-02 养成手册加）
	ACTV_TYPE_PIONEER_CITY = 81  # 拓荒者之城（靠抽奖券+彩虹星驱动，无 TimeCycle，2026-07-06 拓荒者之城加）
	ACTV_TYPE_BP_FUND = 82  # BP集结奖励(基金)，攒纪念钻头升级，全服集结外挂，TimeController=0（2026-07-10 加）
	ACTV_TYPE_CIRCUS_GACHA = 83  # 马戏节扭蛋机（扭蛋币驱动，TimeController=0，2026-07-17 加）
	ACTV_TYPE_FLASH_SALE = 84  # 马戏节限时抢购（场次由 ScheduleOffsets 驱动，TimeController=0，2026-07-24 加）
	ACTV_TYPE_MARBLE = 86  # 庆典弹弹乐/弹珠GACHA（弹珠驱动，TimeController=0 由运营排期，2026-08-06 加，2026-08-17 登记簿占号 86）
	ACTV_TYPE_HERO_CHAMPION_ROAD = 55  # 武道冠军之路（迁移下线用IsOn=1+TC=0保配置防实例被清，2026-07-23 X3NEW-792加）
	ACTV_TYPE_DIG_KEYS = 85  # 挖孔/异星探索（开窗走 iGame 逐服部署，TimeController=0，2026-08-06 加）
	ACTV_TYPE_WINE_CUP = 92  # 猜酒杯（N杯排列猜色+挂机，开窗走 iGame 逐服部署，TimeController=0，2026-09-17 加）
	ACTV_TYPE_GIFT_SHELF = 87  # 活动直购礼包位（纯礼包壳，TimeController=0 由 iGame 提单排期，靠 ActivityBoundPacks 下发礼包，2026-09-01 加，⚠️登记簿占号待确认）
	ACTV_TYPE_PREORDER_PACK = 88  # 节日预购礼包（链式礼包/ChainPack mode 9 驱动、活动中心有页面，TimeController=0 由 iGame 部署，2026-10-08 万圣加，⚠️登记簿占号待确认）
	ACTV_TYPE_FISHING_GAME = 501  # 钓鱼小游戏：已网页登记，由 iGame/Ark 创建实例窗口。
	ACTV_TYPE_GUILD_REGATTA = 93  # 公会远航赛（跨服联盟活动，同 BP 集结基金走 iGame 部署 TimeController=0；开始时间提前预告期，2026-10-08 加）
	SKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE = set({ACTV_TYPE_KVK_REVIVE_SOLDIER, ACTV_TYPE_KVK_CROSS_PREPARE, ACTV_TYPE_WONDER_SCORE, ACTV_TYPE_BUILDING_QUEUE, ACTV_TYPE_WEEKLY_CARD, ACTV_TYPE_WC_GUESS, ACTV_TYPE_VOYAGE, ACTV_TYPE_COIN_PUSHER, ACTV_TYPE_SLG_METEOR_WAR, ACTV_TYPE_TASK, ACTV_TYPE_MULTI_STAGE_RANK, ACTV_TYPE_LUCKY_WHEEL, ACTV_TYPE_EXCHANGE, ACTV_TYPE_BATTLE_PASS_SCORE, ACTV_TYPE_WISHING_POOL, ACTV_TYPE_VISIT_PACK, ACTV_TYPE_RESIGN, ACTV_TYPE_CRAFTING, ACTV_TYPE_DECORATION_LADDER, ACTV_TYPE_BATTLE_PASS, ACTV_TYPE_LOGIN_PURCHASE, ACTV_TYPE_PIONEER_CITY, ACTV_TYPE_BP_FUND, ACTV_TYPE_CIRCUS_GACHA, ACTV_TYPE_FLASH_SALE, ACTV_TYPE_MARBLE, ACTV_TYPE_HERO_CHAMPION_ROAD, ACTV_TYPE_GIFT_SHELF, ACTV_TYPE_DIG_KEYS, ACTV_TYPE_PREORDER_PACK, ACTV_TYPE_WINE_CUP})
	SKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE.add(ACTV_TYPE_FISHING_GAME)
	SKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE.add(ACTV_TYPE_GUILD_REGATTA)
	SKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE.add(ACTV_TYPE_UNION_RECHARGE_BARGAIN)
<<<<<<< HEAD
	SKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE.add(ACTV_TYPE_SLOT_MACHINE)
	SKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE.add(ACTV_TYPE_SLOT_MACHINE_DAILY)
=======
	SKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE.add(ACTV_TYPE_SERVER_RECHARGE_BARGAIN)
>>>>>>> 3cc61def0df120be16d53b48fe50c54344d50e94
	SKIP_TIMECYCLE_CHECK_ACTIVITY_IDS = set({101831, 101833, 101834, 101835, 101836, 102995, 102996, 102997, 102998, 103012, 103013, 103014, 103015, 103016, 103017, 103902, 103903, 105701, 105702, 105703, 106030, 106031, 109003})  # 节日活动由 iGame 部署，TC=0。
	# 105701~105703 幸存的士兵（老服名单那三行）：金海时代改为 TC=0 且不挂任何排程，只为承接现网留下的旧个人记录
	#   （旧记录的结束 / 补发靠服务端 ActivityMeta.IsLegacySoldierRecord 放行）。下个版本与该白名单一起删（AIDocs/jinhai-era/17 §2.4）。
	# 101833-101836 周年庆巡游拼图（ActvType=18）：走 iGame 部署、TC=0。
	# 102995/102996 周年庆每日礼包（ActvType=29）：不走礼包触发 TC，改由 iGame 部署。
	# 103902 周年庆每日充值任务（ActvType=39）：走 iGame 部署、TC=0。
	# 103903 周年庆每日充值任务-周年累充W1-W2（ActvType=39）：同上走 iGame 部署、TC=0。
	# 103012/103013/103014 万圣每日礼包（ActvType=29）：103012 段1、103013 段2 占位、103014 段3（弹珠段），走 iGame 部署、TC=0。
	#   （103904/103905 有 ActvGroupSchedule 绑定行 ⇒ 走 ScheduleActvIDSSet 豁免，不用列这里）
	#        39 不在 SKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE 里，是因为历史上该类型只有 103901 一个实例、
	#        且它是赛季托管（ActvKvkSeason 6 行指向它 → 进 kvkSeasonActivityCfgId 豁免），从没走过 iGame。
	#        本行按 ID 豁免、影响面最小；若以后还有 type=39 走 iGame，改为把 ACTV_TYPE_KVK_TASK 加进上面的类型白名单。
	# 103015 / 103016 / 103017 黑五每日礼包 P1 / P2 / P3（ActvType=29）：走 iGame 部署、TC=0。
	# 106031 26黑五「深渊加冕」海妖挖孔跨服积分榜（ActvType=6，打捞铲计分）：走 iGame 部署、TC=0，段2 11-20~26。
	# 106030 26万圣「星际争霸」跨服充值榜（ActvType=6）：走 iGame 部署、TC=0，跟猜酒杯段同窗。
	# 109003 AC战场-边境夺宝（ActvType=90，X3NEW-515）：2026-09-15 由 TC=7201 改 TC=0，交策划走 iGame/Ark 部署选服手开。
	#        同样按 ID 豁免——AC 当前只此一个活动（变体邀请赛/联赛按 D9 决议不迁）；若以后 type=90 还有别的活动也走 iGame，
	#        再把 ACTV_TYPE_AC 加进上面的类型白名单。TimeCycle 7201 行保留未删，改回 TC=7201 即恢复自动排期。
	GIFT_TRIGGER_ACTIVITY_TYPES = {
		29,  # 进度礼包
	}
	
	PlayerUseCfgIds = Utils.getTableRowDataByPrimaryKey("TimeCycle", "PlayerUseCfgIds").PlayerUseCfgIds
	PlayerUseCfgIdsSet = set(PlayerUseCfgIds)
	
	mergedServers = Utils.getTableRowDataByPrimaryKey("Server", "MergedServers").MergedServers
	mergedServersSet = set(mergedServers)
	includeInvalidServerIds = {}
	unlockTriggerActivityIds = set({})
	
	ScheduleActvIDS = Utils.getTableRowDataByPrimaryKey("ActvGroupSchedule", "ActvIDS").ActvIDS
	ScheduleActvIDSSet = set(ScheduleActvIDS)
	
	ScheduleContentIndexIds = Utils.getTableRowDataByPrimaryKey("ActvGroupSchedule", "ContentIndexIds").ContentIndexIds
	
	kvkSeasonActivityCfgId = set({})
	
	multiActvScoreStageInfos = Utils.getTableRowDataByPrimaryKey("ActvScoreMulti",
	                                                             "MultiActvScoreStageInfos").MultiActvScoreStageInfos
	
	for item in ActvOnlineTableData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		if not item.IsOn:
			continue
		
		actvType = item.ActvType
		if actvType != ACTV_TYPE_KVK_SEASON:
			continue
		contentID = item.ContentID
		ContentIndexIds = Utils.getTableRowDataByPrimaryKey("ActvKvkSeason", "ContentIndexIds").ContentIndexIds
		for cfgId in ContentIndexIds[contentID]["Vals"]:
			kvkSeasonItem = Utils.getTableRowDataByPrimaryKey("ActvKvkSeason", cfgId)
			kvkSeasonActivityCfgId.add(kvkSeasonItem.ActvID)
	
	for item in ActvOnlineTableData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		if not item.IsOn:
			continue
		
		# RankID 为数组：[0]=主榜（跨服性须与活动一致），[1:]=本服副榜（必须为非跨服榜）
		mainRankId = item.RankID[0] if len(item.RankID) > 0 else 0
		if mainRankId > 0:
			rankCfgData = Utils.getTableRowDataByPrimaryKey("RankCfg", mainRankId)
			if check_activity_is_cross(item) != check_rank_is_cross(rankCfgData):
				raise Exception("ActvOnline配置错误：活动ID:%s RankID:%s 跨服类型不匹配" % (item.ID, mainRankId))

			for extraRankId in item.RankID[1:]:
				extraRankCfgData = Utils.getTableRowDataByPrimaryKey("RankCfg", extraRankId)
				if check_rank_is_cross(extraRankCfgData):
					raise Exception("ActvOnline配置错误：活动ID:%s 副榜RankID:%s 必须为本服榜" % (item.ID, extraRankId))

			if item.ActvType in {ACTV_TYPE_MULTI_STAGE_RANK, ACTV_TYPE_KVK_CROSS_PREPARE}:
				multiActvScoreStageInfo = multiActvScoreStageInfos[item.ContentID]
				for stageId in multiActvScoreStageInfo["Sid2IDs"].values():
					stageInfo = Utils.getTableRowDataByPrimaryKey("ActvScoreMulti", stageId)
					stageMainRankId = stageInfo.RankID[0] if len(stageInfo.RankID) > 0 else 0
					if stageMainRankId > 0:
						stageRankCfgData = Utils.getTableRowDataByPrimaryKey("RankCfg", stageMainRankId)
						if check_activity_is_cross(item) != check_rank_is_cross(stageRankCfgData):
							raise Exception(
								"ActvOnline配置错误：活动ID:%s multi RankID:%s 跨服类型不匹配" % (item.ID, stageMainRankId))
					for stageExtraRankId in stageInfo.RankID[1:]:
						stageExtraRankCfgData = Utils.getTableRowDataByPrimaryKey("RankCfg", stageExtraRankId)
						if check_rank_is_cross(stageExtraRankCfgData):
							raise Exception(
								"ActvOnline配置错误：活动ID:%s multi 副榜RankID:%s 必须为本服榜" % (item.ID, stageExtraRankId))
		
		if len(item.OpenServerList) > 0 or len(item.CloseServerList) > 0:
			serverIds = item.OpenServerList + item.CloseServerList
			for serverId in serverIds:
				if serverId in mergedServersSet:
					if item.ID not in includeInvalidServerIds:
						includeInvalidServerIds[item.ID] = []
					includeInvalidServerIds[item.ID].append(serverId)
		
		timeCycle = item.TimeController
		
		giftTrigger = item.ActvType in GIFT_TRIGGER_ACTIVITY_TYPES
		if giftTrigger and timeCycle != 0:
			timeCycleData = Utils.getTableRowDataByPrimaryKey("TimeCycle", timeCycle)
			if not timeCycleData:
				raise Exception(
					"ActvOnline配置错误：活动ID:%s 时间控制器ID:%s 未能查找到相关TimeCycle配置" % (item.ID, timeCycle))
			if timeCycleData.TriggerType != 5:
				raise Exception(
					"ActvOnline配置错误：活动ID:%s 时间控制器ID:%s 必须是 触发后开始计时" % (item.ID, timeCycle))
		
		if timeCycle != 0:
			# if item.ID in kvkSeasonActivityCfgId:
			# 	raise Exception("ActvOnline配置错误：活动ID:%s 时间控制器ID:%s KVK赛季活动 必须是0" % (item.ID, timeCycle))
			
			timeCycleData = Utils.getTableRowDataByPrimaryKey("TimeCycle", timeCycle)
			if not timeCycleData:
				raise Exception(
					"ActvOnline配置错误：活动ID:%s 时间控制器ID:%s 未能查找到相关TimeCycle配置" % (item.ID, timeCycle))
			if Utils.CheckTimeCycleDurationIsInvalid(timeCycleData.DurationType, timeCycleData.Duration):
				raise Exception(
					"ActvOnline配置错误：活动ID:%s 时间控制器ID:%s 持续时间配置错误，持续时间需要少1s" % (item.ID,
					                                                                                    timeCycle))
			
			if timeCycleData.TriggerType == 5:
				if item.ID not in PlayerActivityIdsSet:
					raise Exception(
						"ActvOnline配置错误：活动ID:%s 时间控制器ID:%s 必须是玩家数据主体" % (item.ID, timeCycle))
				
				if giftTrigger and item.ID not in unlockTriggerActivityIds:
					unlockTriggerActivityIds.add(item.ID)
				
				if timeCycleData.NeedCycle:
					raise Exception(
						"ActvOnline配置错误：活动ID:%s 时间控制器ID:%s TriggerType暂时不支持循环" % (item.ID, timeCycle))
				
				if item.TriggerType == 0:
					raise Exception(
						"ActvOnline配置错误：活动ID:%s 时间控制器ID:%s TriggerType不能是0" % (item.ID, timeCycle))
			
			if item.ActvType == 14:
				duration = int(timeCycleData.Duration)
				LoginContentIndexIds = Utils.getTableRowDataByPrimaryKey("ActvLogin", "ContentIndexIds").ContentIndexIds
				signDays = len(LoginContentIndexIds[item.ContentID]["Vals"])
				if duration < signDays * 24 * 3600 * 1000 - 1000:
					raise Exception(
						"ActvOnline配置错误：活动ID:%s 时间控制器ID:%s 持续时间不能小于签到天数 %s" % (item.ID,
						                                                                              timeCycle,
						                                                                              signDays))
		
		else:
			if item.ActvType not in SKIP_TIMECYCLE_CHECK_ACTIVITY_TYPE and item.ID not in SKIP_TIMECYCLE_CHECK_ACTIVITY_IDS and item.ID not in kvkSeasonActivityCfgId and item.ID not in ScheduleActvIDSSet:
				raise Exception("ActvOnline配置错误：活动ID:%s 时间控制器ID:%s 不能是0" % (item.ID, timeCycle))
		
		if item.ID in PlayerActivityIdsSet:
			if timeCycle not in PlayerUseCfgIdsSet:
				raise Exception("ActvOnline配置错误：活动ID:%s 时间控制器ID:%s 数据主体不是玩家" % (item.ID, timeCycle))
		else:
			if timeCycle in PlayerUseCfgIdsSet:
				raise Exception(
					"ActvOnline配置错误：活动ID:%s 时间控制器ID:%s 数据主体不能是玩家" % (item.ID, timeCycle))
		
		if item.ActvType == 11 or item.ChainPackID > 0:
			itemID = item.ID
			packData = Utils.getTableRowDataByPrimaryKey("Pack", itemID)
			if packData:
				raise Exception("ActvOnline配置活动编号：ID:%s 与礼包ID重复" % itemID)

	# X3NEW-3430：缚饰开放期框架组内所有子活动的 TimeCycle 窗口必须一致。服务端签到 107021 按组内框架实例的
	# 合并窗口(min~max)创建且已存在不重对时；运行时窗口一致性闸只挂在 ark/GM 部署入口，配置驱动的创建链路
	# (TimeCycle 到点 / 海域开放 / 热更补发)不过闸，窗口错开会让签到覆盖到无框架的空隙期，只能在导表期拦。
	sirenTrappingWindows = {}
	for item in ActvOnlineTableData.table:
		if item.getPrimaryKey() != "ID" or not item.IsOn or item.GroupId != SIREN_TRAPPING_GROUP_ID or item.TimeController == 0:
			continue
		tc = Utils.getTableRowDataByPrimaryKey("TimeCycle", item.TimeController)
		sirenTrappingWindows[item.ID] = (item.TimeController, (tc.TriggerType, tc.StartTime, tc.DurationType, tc.Duration,
		                                                       tc.CycleType, tc.ReOpenTime, tc.EndTimeType, tc.EndTime))
	if len(set(window for _, window in sirenTrappingWindows.values())) > 1:
		raise Exception("ActvOnline配置错误：缚饰框架组 GroupId:%s 内子活动的时间控制器窗口必须一致(起止/时长/循环)：%s" % (
			SIREN_TRAPPING_GROUP_ID, ", ".join("活动%s->TimeCycle%s" % (aid, tcId) for aid, (tcId, _) in sorted(sirenTrappingWindows.items()))))

	for activityID in ScheduleContentIndexIds:
		if activityID in PlayerActivityIdsSet:
			raise Exception("ActvGroupSchedule 配置错误：活动ID:%s 必须是服务器活动类型" % activityID)
	
	if len(unlockTriggerActivityIds) > 0:
		for activityID in unlockTriggerActivityIds:
			PlayerActivityIds.remove(activityID)

	# 回归系子活动剥离: ConstConfig.LostActGroup 集合内 ActvGroup 下挂的所有子活动
	# (通过 ActvOnline.GroupId 反查) 从 PlayerActivityIds 及其相关反查索引移除,
	# 避免登录批量兜底或事件驱动(等级/任务/累充)绕过 ReturnPlayerMeta 判定直接激活。
	lostActGroupList = Utils.getTableRowDataByPrimaryKey("ConstCfg", "LostActGroup").LostActGroup
	lostActGroupSet = set(lostActGroupList) if lostActGroupList else set()
	if lostActGroupSet:
		# 复用 actvonline_def.py:417-429 已生成的 GroupId2PlayerActivityIds 聚合字段,直接反查,
		# 免二次全表扫描 ActvOnline; unlockTriggerActivityIds 已从 PlayerActivityIds 移除的 cfgId 在
		# currentPlayerIdsSet 里自然不存在,交集操作天然跳过,不会二次 remove 报错。
		groupId2PlayerActivityIds = Utils.getTableRowDataByPrimaryKey(
			"ActvOnline", "GroupId2PlayerActivityIds").GroupId2PlayerActivityIds
		# 导表期校验: LostActGroup 里每个 GroupId 都必须在 ActvGroup 表存在,且必须至少挂一个子活动;
		# 防止策划误填被其他功能占用的 GroupId(如误写 137 会连锁把海妖猎场 106002-004 从 PlayerActivityIds 剥离)。
		knownActvGroupIds = set()
		for grpItem in Utils.getTableData("ActvGroup").table:
			if grpItem.getPrimaryKey() == "ID":
				knownActvGroupIds.add(grpItem.ID)
		for gid in lostActGroupSet:
			if gid not in knownActvGroupIds:
				raise Exception("ConstConfig.LostActGroup 里的 GroupId=%s 在 ActvGroup 表里不存在" % gid)
			if gid not in groupId2PlayerActivityIds or not groupId2PlayerActivityIds[gid]["Vals"]:
				raise Exception("ConstConfig.LostActGroup 里的 GroupId=%s 下无任何 IsOn=1 子活动" % gid)

		currentPlayerIdsSet = set(PlayerActivityIds)
		toRemove = set()
		for gid in lostActGroupSet:
			for aid in groupId2PlayerActivityIds[gid]["Vals"]:
				if aid in currentPlayerIdsSet:
					toRemove.add(aid)

		if toRemove:
			# 从 PlayerActivityIds(list)剔除: 用 slice assignment 保持原对象引用,
			# 避免重新绑定导致 RowObject.__items 里持有的旧 list 未更新。
			PlayerActivityIds[:] = [aid for aid in PlayerActivityIds if aid not in toRemove]

			# 从事件驱动的反查索引里也剔除,否则玩家升级/完成任务/累充时会绕过回归判定直接激活。
			# actvonline_def.py:509-528 在 IsOn=1 且非跨服/公会/海域/单服/GiftTrigger 的分支里,
			# 同时写入 PlayerActivityIds + PlayerLevel2ActivityIds + FunctionIdInderActivityIds
			# + TaskID2ActivityIds + PlayerPay2ActivityIds,剔除必须同步这 5 张索引。
			playerLevel2ActivityIds = Utils.getTableRowDataByPrimaryKey(
				"ActvOnline", "PlayerLevel2ActivityIds").PlayerLevel2ActivityIds
			for level in list(playerLevel2ActivityIds.keys()):
				vals = playerLevel2ActivityIds[level]["Vals"]
				vals[:] = [aid for aid in vals if aid not in toRemove]
				if not vals:
					del playerLevel2ActivityIds[level]

			functionIdInderActivityIds = Utils.getTableRowDataByPrimaryKey(
				"ActvOnline", "FunctionIdInderActivityIds").FunctionIdInderActivityIds
			for funcId in list(functionIdInderActivityIds.keys()):
				vals = functionIdInderActivityIds[funcId]["Vals"]
				vals[:] = [aid for aid in vals if aid not in toRemove]
				if not vals:
					del functionIdInderActivityIds[funcId]

			taskID2ActivityIds = Utils.getTableRowDataByPrimaryKey(
				"ActvOnline", "TaskID2ActivityIds").TaskID2ActivityIds
			for taskId in list(taskID2ActivityIds.keys()):
				vals = taskID2ActivityIds[taskId]["Vals"]
				vals[:] = [aid for aid in vals if aid not in toRemove]
				if not vals:
					del taskID2ActivityIds[taskId]

			# PlayerPay2ActivityIds 是 List[{"RechargeAmount": long, "ActivityIds": [int]}] 形态,
			# 需遍历各 entry 的 ActivityIds 列表剔除;若某 entry 剔空则连带移除整条。
			playerPay2ActivityIds = Utils.getTableRowDataByPrimaryKey(
				"ActvOnline", "PlayerPay2ActivityIds").PlayerPay2ActivityIds
			for payEntry in playerPay2ActivityIds:
				vals = payEntry["ActivityIds"]
				vals[:] = [aid for aid in vals if aid not in toRemove]
			playerPay2ActivityIds[:] = [entry for entry in playerPay2ActivityIds if entry["ActivityIds"]]

	if includeInvalidServerIds:
		raise Exception("ActvOnline配置错误：包含已经被合并的服务器 %s" % includeInvalidServerIds)


def deal_actv_kvk_season_data():
	ContentIndexIds = Utils.getTableRowDataByPrimaryKey("ActvKvkSeason", "ContentIndexIds").ContentIndexIds
	KvkWonderActivityCfgIds = {}
	for seasonCfgID in ContentIndexIds:
		for kvkSeasonID in ContentIndexIds[seasonCfgID]["Vals"]:
			kvkSeasonCfg = Utils.getTableRowDataByPrimaryKey("ActvKvkSeason", kvkSeasonID)
			activityCfg = Utils.getTableRowDataByPrimaryKey("ActvOnline", kvkSeasonCfg.ActvID)
			if activityCfg is None:
				raise Exception("ActvKvkSeason配置错误：赛季ID:%s %s配置不存在" % (seasonCfgID, kvkSeasonID))
			if activityCfg.ActvType == 36:
				if seasonCfgID in KvkWonderActivityCfgIds:
					raise Exception("ActvKvkSeason配置错误：赛季ID:%s 已经存在丰碑ID:%s" % (seasonCfgID, kvkSeasonID))
				KvkWonderActivityCfgIds[seasonCfgID] = kvkSeasonCfg.ActvID
	
	# KvkTemplateTableData = Utils.getTableData("KvkTemplate")
	# for item in KvkTemplateTableData.table:
	# 	if item.getPrimaryKey() != "ID":
	# 		continue
	# 	seasonCfgID = item.ID
	# 	SeasonPack = item.SeasonPack
	# 	for packID in SeasonPack:
	# 		packData = Utils.getTableRowDataByPrimaryKey("Pack", packID)
	# 		if packData is None:
	# 			raise Exception(
	# 				"ActvKvkSeason配置错误：赛季ID:%s PackID:%s 未能查找到相关Pack配置" % (seasonCfgID, packID))
	# 		if packData.KvkSeason != seasonCfgID:
	# 			raise Exception(
	# 				"ActvKvkSeason配置错误：赛季ID:%s PackID:%s KvkSeason必须是{%s}" % (seasonCfgID, packID,
	# 				                                                                   seasonCfgID))
	
	# 增加新行数据
	ActvKvkSeasonTableData = Utils.getTableData("ActvKvkSeason")
	row = ActvKvkSeasonTableData.addNewRow("KvkWonderActivityCfgIds", DOMAIN_ALL, Dict(Int(), Int()), "KVK丰碑活动IDs")
	setattr(row, "KvkWonderActivityCfgIds", KvkWonderActivityCfgIds)


def deal_dateevent_data():
	DateEventTableData = Utils.getTableData("DateEvent")
	if DateEventTableData is None:
		return
	
	PlayerUseCfgIds = Utils.getTableRowDataByPrimaryKey("TimeCycle", "PlayerUseCfgIds").PlayerUseCfgIds
	PlayerUseCfgIdsSet = set(PlayerUseCfgIds)
	needRecordUnlockIds = []
	for item in DateEventTableData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		timeCycleData = Utils.getTableRowDataByPrimaryKey("TimeCycle", item.TimeCycle)
		if not timeCycleData:
			raise Exception(
				"DateEvent配置错误：活动ID:%s 时间控制器ID:%s 未能查找到相关TimeCycle配置" % (item.ID, item.TimeCycle))
		if timeCycleData.NeedCycle:
			raise Exception("DateEvent配置错误：活动ID:%s 时间控制器ID:%s 不支持循环" % (item.ID, item.TimeCycle))
		
		if timeCycleData.TriggerType == 5:
			needRecordUnlockIds.append(item.ID)
			if item.TimeCycle not in PlayerUseCfgIds:
				raise Exception(
					"DateEvent配置错误：活动ID:%s 时间控制器ID:%s 数据主体不是玩家" % (item.ID, item.TimeCycle))
		else:
			if timeCycleData.TriggerType == 4 or timeCycleData.TriggerType == 3:
				raise Exception(
					"DateEvent配置错误：活动ID:%s 时间控制器ID:%s TriggerType 不能是海域开放或者注册时间" % (
						item.ID, item.TimeCycle))
			if item.TimeCycle in PlayerUseCfgIdsSet:
				raise Exception(
					"DateEvent配置错误：活动ID:%s 时间控制器ID:%s 数据主体不能是玩家" % (item.ID, item.TimeCycle))
		
		if item.ID in needRecordUnlockIds:
			continue
		
		for serverId in item.ServerTimeCycles:
			timeCycleId = item.ServerTimeCycles[serverId]
			timeCycleData = Utils.getTableRowDataByPrimaryKey("TimeCycle", timeCycleId)
			if not timeCycleData:
				raise Exception(
					"DateEvent配置错误：活动ID:%s 时间控制器ID:%s 未能查找到相关TimeCycle配置" % (item.ID, timeCycleId))
			if timeCycleData.NeedCycle:
				raise Exception("DateEvent配置错误：活动ID:%s 时间控制器ID:%s 不支持循环" % (item.ID, timeCycleId))
			if timeCycleData.TriggerType == 5:
				needRecordUnlockIds.append(item.ID)
				if timeCycleId not in PlayerUseCfgIds:
					raise Exception(
						"DateEvent配置错误：活动ID:%s 时间控制器ID:%s 数据主体不是玩家" % (item.ID, timeCycleId))
				break
			else:
				if timeCycleData.TriggerType == 4 or timeCycleData.TriggerType == 3:
					raise Exception(
						"DateEvent配置错误：活动ID:%s 时间控制器ID:%s TriggerType 不能是海域开放或者注册时间" % (
							item.ID, timeCycleId))
				if timeCycleId in PlayerUseCfgIdsSet:
					raise Exception(
						"DateEvent配置错误：活动ID:%s 时间控制器ID:%s 数据主体不能是玩家" % (item.ID, timeCycleId))
	
	# 增加新行数据
	row = DateEventTableData.addNewRow("NeedRecordUnlockTime", DOMAIN_ALL, List(Int()), "记录解锁时间")
	setattr(row, "NeedRecordUnlockTime", needRecordUnlockIds)


def deal_union_data():
	totalResearchScore = 0
	UnionResearchCfgData = Utils.getTableData("UnionResearchCfg")
	if UnionResearchCfgData is None:
		return
	
	for item in UnionResearchCfgData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		totalResearchScore += item.ResearchScore
	
	UnionShipLevelData = Utils.getTableData("UnionShipLevel")
	if UnionShipLevelData is None:
		return
	
	for item in UnionShipLevelData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		if item.UpgradeCondition > totalResearchScore:
			raise Exception("ID: %s 联盟船只升级条件大于联盟研究总分数: %s" % (item.ID, totalResearchScore))


def deal_actv_invasion_data():
	ActvInvasionData = Utils.getTableData("ActvInvasion")
	for item in ActvInvasionData.table:
		if item.getPrimaryKey() != "ID":
			continue
		scoreGroup = item.ScoreGroup
		KillSoldierLevel2Score = {}
		for scoreTaskId in scoreGroup:
			scoreTask = Utils.getTableRowDataByPrimaryKey("ActvScoreTask", scoreTaskId)
			if scoreTask.TaskType != 411:
				raise Exception(
					"ID: %s ActvInvasion的ScoreGroup:%s %s 必须是击杀任务" % (item.ID, scoreTaskId, scoreTask.TaskType))
			
			level = scoreTask.Parameter1
			KillSoldierLevel2Score[level] = scoreTask.Score
		
		item.setAttrNameFieldDef("KillSoldierLevel2Score", DOMAIN_ALL, Dict(Int(), Int()), "士兵等级对应积分")
		item.KillSoldierLevel2Score = KillSoldierLevel2Score


def deal_actv_kvk_data():
	ActvKvkData = Utils.getTableData("ActvKvk")
	if ActvKvkData is None:
		return
	for item in ActvKvkData.table:
		if item.getPrimaryKey() != "ID":
			continue
		scoreGroup = item.ScoreGroup
		KillSoldierLevel2Score = {}
		for scoreTaskId in scoreGroup:
			scoreTask = Utils.getTableRowDataByPrimaryKey("ActvScoreTask", scoreTaskId)
			if scoreTask.TaskType == 411:
				level = scoreTask.Parameter1
				KillSoldierLevel2Score[level] = scoreTask.Score
		
		item.setAttrNameFieldDef("KillSoldierLevel2Score", DOMAIN_ALL, Dict(Int(), Int()), "士兵等级对应积分")
		item.KillSoldierLevel2Score = KillSoldierLevel2Score


def deal_actv_battle_pass_data():
	BattlePassData = Utils.getTableData("BattlePass")
	for item in BattlePassData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		group = item.Group
		if group == 0:
			continue
		
		ContentIndexIds = Utils.getTableRowDataByPrimaryKey("BattlePassReward",
		                                                    "ContentIndexIds").ContentIndexIds
		lastContentIndexId = ContentIndexIds[group]["Vals"][-1]
		lastRewardData = Utils.getTableRowDataByPrimaryKey("BattlePassReward", lastContentIndexId)
		
		item.setAttrNameFieldDef("Count", DOMAIN_ALL, Int(), "任务计数")
		item.Count = lastRewardData.Count
		
		pack = item.Pack
		PackData = Utils.getTableRowDataByPrimaryKey("Pack", pack)
		if PackData is None:
			raise Exception("ID: %s BattlePass的PackID:%s %s 未能查找到相关Pack配置" % (item.ID, pack, PackData))
		if PackData.PackType != 13:
			raise Exception("ID: %s BattlePass的PackID:%s %s 不是活动礼包(13)" % (item.ID, pack, PackData.PackType))


def deal_arena_data():
	ArenaBuffData = Utils.getTableData("ArenaBuff")
	for item in ArenaBuffData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		BuffTemplateData = Utils.getTableRowDataByPrimaryKey("BuffTemplate", item.Buff)
		attrID = BuffTemplateData.TableAttrID
		if attrID <= 1999 or attrID >= 3000:
			raise Exception("ID: %s BuffID: %s 不是战斗属性" % (item.ID, item.Buff))


def deal_ship_equip_task_data():
	ShipEquipMainTaskTableData = Utils.getTableData("ShipEquipMainTask")
	if ShipEquipMainTaskTableData is None:
		return
	
	ShipEquipMainTaskChapterTask = Utils.getTableData("ShipEquipMainTaskChapterTask")
	if ShipEquipMainTaskChapterTask is None:
		return
	
	MaxChapterId = Utils.getTableRowDataByPrimaryKey("ShipEquipMainTask", "MaxChapterId").MaxChapterId
	
	MaxChapterId2 = Utils.getTableRowDataByPrimaryKey("ShipEquipMainTaskChapterTask", "MaxChapterId").MaxChapterId
	
	if MaxChapterId != MaxChapterId2:
		raise Exception("ShipEquipMainTask和ShipEquipMainTaskChapterTask的MaxChapterId不一致")


def deal_ship_equip_data():
	ShipEquipTableData = Utils.getTableData("ShipEquip")
	if ShipEquipTableData is None:
		return
	for item in ShipEquipTableData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		equipqualityData = Utils.getTableRowDataByPrimaryKey("ShipEquipQuality", item.EquipQuality)
		termCount = equipqualityData.TermCount
		
		randomCount = termCount - len(item.ShipTermID) + len(item.TermGroupID)
		if randomCount < 0:
			raise Exception(
				"ID: %s 装备词条数量: %s 小于装备品质词条数量: %s" % (item.ID, len(item.ShipTermID), termCount))
		
		if randomCount > 0 and len(item.TermGroupID) == 0:
			raise Exception("ID: %s 没有配置随机词条数据" % item.ID)
		
		if len(item.ShipTermID) > 0:
			for i in range(0, len(item.ShipTermID)):
				termId = item.ShipTermID[i]
				termBaseId = item.TermBaseNumID[i]
				shipTermData = Utils.getTableRowDataByPrimaryKey("ShipTerm", termId)
				shipTermBaseData = Utils.getTableRowDataByPrimaryKey("ShipTermBaseNum", termBaseId)
				if shipTermBaseData != None:
					for randomList in shipTermBaseData.RandomList:
						if randomList["Vals"][0] != 1:
							raise Exception(
								"ShipEquip ID: %s 词条ID: %s 词条基础数值: %s 不能是随机词条" % (
									item.ID, termId, termBaseId))
					
					if len(shipTermData.AffixIds) != len(shipTermBaseData.RandomList):
						raise Exception(
							"ShipEquip ID: %s 词条ID: %s 词条基础数值: %s ShipTerm: %s 不等于ShipTermBaseNum 数量: %s" % (
								item.ID, termId, termBaseId, len(shipTermData.AffixIds),
								len(shipTermBaseData.RandomList)))
	
	ShipTermGroupTableData = Utils.getTableData("ShipTermGroup")
	
	for item in ShipTermGroupTableData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		termId = item.ShipTermID
		termBaseId = item.TermBaseNumID
		shipTermData = Utils.getTableRowDataByPrimaryKey("ShipTerm", termId)
		shipTermBaseData = Utils.getTableRowDataByPrimaryKey("ShipTermBaseNum", termBaseId)
		
		if shipTermBaseData != None:
			if len(shipTermData.AffixIds) != len(shipTermBaseData.RandomList):
				raise Exception(
					"ShipTermGroup ID: %s 词条ID: %s 词条基础数值: %s ShipTerm: %s 不等于ShipTermBaseNum 数量: %s" % (
						item.ID, termId, termBaseId, len(shipTermData.AffixIds), len(shipTermBaseData.RandomList)))
	
	deal_ship_equip_Affix_data()


def deal_ship_equip_Affix_data():
	shipEquipData = Utils.getTableData("ShipTerm")
	for item in shipEquipData.table:
		if item.getPrimaryKey() != "ID":
			continue
		affixIds = item.AffixIds
		for affixId in affixIds:
			if affixId == 0:
				continue
			buffData = Utils.getTableRowDataByPrimaryKey("BuffTemplate", affixId)
			if buffData is None:
				raise Exception("cfg:ShipTerm ID: %s 词条ID: %s  不存在" % (item.ID, affixId))
			if buffData.AffixCalcType == 4:
				raise Exception("cfg:ShipTerm ID: %s 词条ID: %s  不能是累乘百分比" % (item.ID, affixId))
	
	shipEquipSuitData = Utils.getTableData("ShipEquipSuit")
	for item in shipEquipSuitData.table:
		if item.getPrimaryKey() != "ID":
			continue
		affixIds = item.AffixInfos
		for affixId in affixIds:
			buffData = Utils.getTableRowDataByPrimaryKey("BuffTemplate", affixId)
			if buffData is None:
				raise Exception("cfg:ShipEquipSuit ID: %s 词条ID: %s 不存在" % (item.ID, affixId))
			if buffData.AffixCalcType == 4:
				raise Exception("cfg:ShipEquipSuit ID: %s 词条ID: %s  不能是累乘百分比" % (item.ID, affixId))


def deal_hero_data():
	HeroData = Utils.getTableData("Hero")
	HeroGroupIDs = Utils.getTableRowDataByPrimaryKey("Hero", "HeroGroupIDs").HeroGroupIDs
	Skill2HeroSkinID = Utils.getTableRowDataByPrimaryKey("HeroSkin", "Skill2HeroSkinID").Skill2HeroSkinID
	MarchHeros = {}
	NeedCheckAutoUseSkillHeros = {}
	TalentTrailI2HeroGroup = {}  # 天赋试炼对应英雄组
	for item in HeroData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		heroTalents = item.HeroTalent
		if len(heroTalents) > 0:
			for talentID in heroTalents:
				talentData = Utils.getTableRowDataByPrimaryKey("HeroTalent", talentID)
				if talentData is None:
					raise Exception("ID: %s 天赋ID: %s 不存在" % (item.ID, talentID))
				
				if talentData.TrialMonster > 0:
					oldHeroGroup = TalentTrailI2HeroGroup.get(talentID, 0)
					if oldHeroGroup != 0 and oldHeroGroup != item.HeroGroup:
						raise Exception(
							"天赋试炼ID: %s 对应多个英雄组 %s 和 %s" % (talentID, oldHeroGroup, item.HeroGroup))
					TalentTrailI2HeroGroup[talentID] = item.HeroGroup
				
				if talentData.MarchType != 0:
					heroGroup = item.HeroGroup
					marchHeroID = talentData.MarchID[0]
					if marchHeroID not in MarchHeros:
						MarchHeros[marchHeroID] = {"Vals": []}
					
					if heroGroup not in MarchHeros:
						MarchHeros[heroGroup] = {"Vals": []}
					
					if heroGroup not in MarchHeros[marchHeroID]["Vals"]:
						MarchHeros[marchHeroID]["Vals"].append(heroGroup)
					
					if marchHeroID not in MarchHeros[heroGroup]["Vals"]:
						MarchHeros[heroGroup]["Vals"].append(marchHeroID)
		
		AllSkills = []
		heroSkinItem = Utils.getTableRowDataByPrimaryKey("HeroSkin", item.HeroGroup)
		if heroSkinItem is not None:
			for skinSkillID in heroSkinItem.SkillList:
				if skinSkillID not in AllSkills:
					AllSkills.append(skinSkillID)
		if item.HeroGroup in HeroGroupIDs:
			for heroID in HeroGroupIDs[item.HeroGroup]["Vals"]:
				heroItem = Utils.getTableRowDataByPrimaryKey("Hero", heroID)
				if heroItem is None:
					raise Exception("HeroGroup %d hero %d not exist" % (item.HeroGroup, heroID))
				if heroItem.HeroPromotion > item.HeroPromotion:
					continue
				heroSkinItem = Utils.getTableRowDataByPrimaryKey("HeroSkin", heroItem.ID)
				if heroSkinItem is not None:
					for skinSkillID in heroSkinItem.SkillList:
						if skinSkillID not in AllSkills:
							AllSkills.append(skinSkillID)
		
		needCheckAutoUseSkill = False
		for skill in AllSkills:
			skillData = Utils.getTableRowDataByPrimaryKey("HeroSkillInfo", skill)
			if skillData.OtherSkill:
				for i in range(0, len(skillData.OtherSkill), 2):
					talentSkill = skillData.OtherSkill[i]
					if talentSkill > 0:
						Skill2HeroSkinID[talentSkill] = item.ID
			
			if not needCheckAutoUseSkill and skillData.NeedAutoUse and item.HeroGroup not in NeedCheckAutoUseSkillHeros:
				NeedCheckAutoUseSkillHeros[item.HeroGroup] = True
				continue
	
	# 增加新行数据
	row = HeroData.addNewRow("MarchHeroIds", DOMAIN_ALL, Dict(Int(), ListInnerMessage(Int())), "配合英雄")
	setattr(row, "MarchHeroIds", MarchHeros)
	
	# 增加新行数据
	row = HeroData.addNewRow("NeedCheckAutoUseSkillHeros", DOMAIN_ALL, Dict(Int(), Bool()),
	                         "是否需要检测自动释放技能的英雄组")
	setattr(row, "NeedCheckAutoUseSkillHeros", NeedCheckAutoUseSkillHeros)
	
	# 增加新行数据
	row = HeroData.addNewRow("TalentTrailI2HeroGroup", DOMAIN_ALL, Dict(Int(), Int()), "天赋试炼对应英雄组")
	setattr(row, "TalentTrailI2HeroGroup", TalentTrailI2HeroGroup)


def deal_actv_luckywheel_and_craftong_data():
	ActvLuckyWheelData = Utils.getTableData("ActvLuckyWheel")
	
	for item in ActvLuckyWheelData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		if item.ServerRank > 0:
			rankCfgData = Utils.getTableRowDataByPrimaryKey("RankCfg", item.ServerRank)
			if check_rank_is_cross(rankCfgData):
				raise Exception("ID: %s ActvLuckyWheel的ServerRank:%s 是跨服类型 不匹配" % (item.ID, item.ServerRank))
	
	ActvCraftingData = Utils.getTableData("ActvCrafting")
	
	for item in ActvCraftingData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		if item.ServerRank > 0:
			rankCfgData = Utils.getTableRowDataByPrimaryKey("RankCfg", item.ServerRank)
			if check_rank_is_cross(rankCfgData):
				raise Exception("ID: %s ActvCrafting的ServerRank:%s 是跨服类型 不匹配" % (item.ID, item.ServerRank))


def deal_actv_intelligence_data():
	ActvIntelData = Utils.getTableData("ActvIntelligence")
	IntelTaskGroup = {}
	
	for item in ActvIntelData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		if item.TaskType == 400:  # 400是情报任务
			intelTaskData = Utils.getTableRowDataByPrimaryKey("IntelligenceTask", item.Parameter1)
			if intelTaskData is None:
				raise Exception("ID: %s 情报任务ID: %s 不存在" % (item.ID, item.Parameter1))
			
			if intelTaskData.TaskGroup != 1000:  # 活动情报任务组限定为1000
				raise Exception("ID: %s 情报任务ID: %s 的TaskGroup不是1000" % (item.ID, item.Parameter1))
			
			if item.ContentID not in IntelTaskGroup:
				IntelTaskGroup[item.ContentID] = []
			
			IntelTaskGroup[item.ContentID].append((item.ID, item.Parameter1))
	
	for k, v in IntelTaskGroup.items():
		sorted(v, key=lambda x: x[0])
		for i in range(1, len(v)):
			prevTaskID = v[i - 1][1]
			curTaskID = v[i][1]
			if curTaskID != prevTaskID + 1:
				raise Exception("ContentID: %s 情报任务ID prev: %s cur: %s 不连续" % (k, prevTaskID, curTaskID))


def deal_intelligence_task_data():
	IntelligenceTaskData = Utils.getTableData("IntelligenceTask")
	PirateTasks = []
	ActvTasks = []
	
	for item in IntelligenceTaskData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		if item.Type == 1:  # 击杀海盗
			if item.TaskGroup != 0:
				raise Exception("ID: %s TaskGroup: %s Type: %s 不匹配" % (item.ID, item.TaskGroup, item.Type))
			mainMonster = Utils.getTableRowDataByPrimaryKey("MainMonster", item.Value)
			if mainMonster is None:
				raise Exception("ID: %s Value: %s 不存在" % (item.ID, item.Value))
			
			PirateTasks.append((item.ID, item.Value))
		
		elif item.Type == 2:  # 击杀野怪
			unitConfigMonster = Utils.getTableRowDataByPrimaryKey("UnitConfigMonster", item.Value)
			if unitConfigMonster is None:
				raise Exception("ID: %s Value: %s 不存在" % (item.ID, item.Value))
		
		elif item.Type == 3:  # 拾取物资
			intelligenceBox = Utils.getTableRowDataByPrimaryKey("IntelligenceBox", item.Value)
			if intelligenceBox is None:
				raise Exception("ID: %s Value: %s 不存在" % (item.ID, item.Value))
		
		elif item.Type == 4:  # 活动情报任务
			if item.TaskGroup != 1000:
				raise Exception("ID: %s TaskGroup: %s Type: %s 不匹配" % (item.ID, item.TaskGroup, item.Type))
			timeMonster = Utils.getTableRowDataByPrimaryKey("TimeMonster", item.Value)
			if timeMonster is None:
				raise Exception("ID: %s Value: %s 不存在" % (item.ID, item.Value))
			
			ActvTasks.append((item.ID, item.Value))
	
	sorted(PirateTasks, key=lambda x: x[0])
	for i in range(1, len(PirateTasks)):
		prevMainMonster = PirateTasks[i - 1][1]
		curMainMonster = PirateTasks[i][1]
		if curMainMonster != prevMainMonster + 1:
			raise Exception("海盗任务ID prev: %s cur: %s 不连续" % (prevMainMonster, curMainMonster))
	
	sorted(ActvTasks, key=lambda x: x[0])
	for i in range(1, len(ActvTasks)):
		prevTaskID = ActvTasks[i - 1][0]
		curTaskID = ActvTasks[i][0]
		if curTaskID == prevTaskID + 1:
			prevTimeMonster = ActvTasks[i - 1][1]
			curTimeMonster = ActvTasks[i][1]
			if curTimeMonster != prevTimeMonster + 1:
				raise Exception("活动任务ID prev: %s cur: %s 的对应Value prev: %s cur: %s 不连续" % (
					prevTaskID, curTaskID, prevTimeMonster, curTimeMonster))


def deal_hero_equip_data():
	HeroEquipData = Utils.getTableData("HeroEquip")
	GroupMaxLevels = Utils.getTableRowDataByPrimaryKey("HeroEquipLevel", "GroupMaxLevels").GroupMaxLevels
	AttrGroupMaxLevels = Utils.getTableRowDataByPrimaryKey("HeroEquipAttribute", "GroupMaxLevels").GroupMaxLevels
	
	Group2EffectType = {}
	SpecialAttrIds = {1100, 1101}
	SpecialAttrGroupIds = {}
	HeroEquipAttributeGroup = Utils.getTableData("HeroEquipAttributeGroup")
	for item in HeroEquipAttributeGroup.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		attrGroup = item.ID
		level = AttrGroupMaxLevels[attrGroup]
		newId = attrGroup * 1000 + level
		attrData = Utils.getTableRowDataByPrimaryKey("HeroEquipAttribute", newId)
		
		paramCount = item.ParamCount
		
		SpecialBuffId = 0
		effectType = attrData.EffectType
		if attrGroup not in Group2EffectType:
			Group2EffectType[attrGroup] = effectType
		
		if effectType == 1:
			if paramCount != 1:
				raise Exception("HeroEquipAttributeGroup ID: %s AttributeEffect参数个数必须为1" % item.ID)
			buffCfg = Utils.getTableRowDataByPrimaryKey("BuffTemplate", attrData.EffectTemplate)
			if buffCfg.TableAttrID in SpecialAttrIds:
				SpecialAttrGroupIds[attrGroup] = attrData.EffectTemplate
				SpecialBuffId = attrData.EffectTemplate
		
		if effectType == 2 or effectType == 3 or effectType == 4:
			if paramCount != 3:
				raise Exception("HeroEquipAttributeGroup ID: %s AttributeEffect参数个数必须为3" % item.ID)
		
		if effectType == 5:
			if attrData.EffectTemplate not in [1, 2, 3]:
				raise Exception("HeroEquipAttributeGroup ID: %s 兵种转换效果类型必须是1,2,3" % item.ID)
			SpecialAttrGroupIds[attrGroup] = attrData.EffectTemplate
			SpecialBuffId = attrData.EffectTemplate
		
		delattr(item, "ParamCount")
		
		item.setAttrNameFieldDef("SpecialBuffId", DOMAIN_ALL, Int(), "特殊属性BuffID")
		item.SpecialBuffId = SpecialBuffId
	
	for item in HeroEquipData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		levelGroup = item.LevelData
		if levelGroup == 0:
			raise Exception("ID: %s 没有配置等级数据" % item.ID)
		
		attrGroups = item.AttributeData
		if len(attrGroups) == 0:
			raise Exception("ID: %s 没有配置属性数据" % item.ID)
		
		maxLevel = GroupMaxLevels[levelGroup]
		IsSpecialEquip = False
		for attrGroup in attrGroups:
			if attrGroup in SpecialAttrGroupIds:
				IsSpecialEquip = True
			
			level = AttrGroupMaxLevels[attrGroup]
			if level != maxLevel:
				raise Exception("HeroEquip: ID: %s 属性最大等级组: %s 等级: %s 不等于升级消耗最大等级: %s" % (
					item.ID, attrGroup, level, maxLevel))
			
			effectType = Group2EffectType[attrGroup]
			if effectType == 5 and item.Part != 3:
				raise Exception("HeroEquip: ID: %s %s 兵种转换效果类型 必须是项链" % (item.ID, attrGroup))
		
		item.setAttrNameFieldDef("IsSpecialEquip", DOMAIN_ALL, Bool(), "是否特殊装备")
		item.IsSpecialEquip = IsSpecialEquip


def deal_chain_pack_data():
	ChainPackData = Utils.getTableData("ChainPack")
	for item in ChainPackData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		RechargeAmount = 0
		for packId in item.PackList:
			packData = Utils.getTableRowDataByPrimaryKey("Pack", packId)
			packPrice = packData.Price
			if not packPrice:
				continue
			if packData.RechargeAmount < RechargeAmount:
				raise Exception("ChainPack ID: %s PackID: %s 累计充值额度: %s 小于上一个充值金额: %s" % (
					item.ID, packId, packData.RechargeAmount, RechargeAmount))
			else:
				RechargeAmount = packData.RechargeAmount


def deal_furniture_decorate_skin_data():
	FurnitureDecorateSkinData = Utils.getTableData("FurnitureDecorateSkin")
	TaskIds = set()
	for item in FurnitureDecorateSkinData.table:
		if item.getPrimaryKey() != "ID":
			continue
		if item.GetType == 3:
			shopItemCfgId = item.Value[0]
			shopItemCfg = Utils.getTableRowDataByPrimaryKey("ShopItemCfg", shopItemCfgId)
			if shopItemCfg.UnlockType == 1:
				item.UnlockTask = shopItemCfg.UnlockValue
		
		if item.UnlockTask != 0:
			TaskIds.add(item.UnlockTask)
	
	# 增加新行数据
	row = FurnitureDecorateSkinData.addNewRow("TaskIds", DOMAIN_ALL, List(Int()), "解锁任务ID")
	setattr(row, "TaskIds", list(TaskIds))


def deal_piggy_bank_data():
	PiggyBankData = Utils.getTableData("PiggyBank")
	if PiggyBankData is None:
		return
	
	for item in PiggyBankData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		packId = item.PackID
		packData = Utils.getTableRowDataByPrimaryKey("Pack", packId)
		if packData is None:
			raise Exception("PiggyBank ID: %s PackID: %s 不存在" % (item.ID, packId))
		
		GradeGroupInfo = Utils.getTableRowDataByPrimaryKey("Grade", "GroupInfo").GroupInfo
		BuildingMaxLevels = Utils.getTableRowDataByPrimaryKey("Building", "MaxLevels").MaxLevels
		playerMaxLevel = BuildingMaxLevels[1426001]
		for groupId, info in GradeGroupInfo.items():
			if groupId != item.GroupId:
				continue
			if playerMaxLevel != info["MaxGrade"]:
				raise Exception("玩家最大等级: %s 不等于Grade的最大等级: %s" % (playerMaxLevel, info["MaxGrade"]))
			if info["MinGrade"] != packData.PlayerLv:
				raise Exception("PiggyBank ID: %s PackID: %s PlayerLv: %s 不等于Grade的最小等级: %s" % (item.ID, packId,
				                                                                                        packData.PlayerLv,
				                                                                                        info[
					                                                                                        "MinGrade"]))


def deal_power_up_data():
	GroupIds = Utils.getTableRowDataByPrimaryKey("PowerNum", "GroupIds").GroupIds
	PowerUpMainData = Utils.getTableData("PowerUpMain")
	for item in PowerUpMainData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		if not item.IsHideGrade:
			if item.ID not in GroupIds:
				raise Exception("PowerUpMain ID: %s GroupId: %s 不在GroupIds中" % (item.ID, item.GroupId))
	
	MaxID = Utils.getTableRowDataByPrimaryKey("PowerProgress", "MaxID").MaxID
	MaxProgressId = Utils.getTableRowDataByPrimaryKey("PowerNum", "MaxProgressId").MaxProgressId
	if MaxID != MaxProgressId:
		raise Exception("PowerProgress的MaxID: %s 不等于PowerNum的MaxProgressId: %s" % (MaxID, MaxProgressId))


def GetDialogueRewardID(DialogueID):
	DialogueRewardID = 0
	dialogueItemData = Utils.getTableRowDataByPrimaryKey("Dialogue", DialogueID)
	if dialogueItemData.DialogueReward != 0:
		DialogueRewardID = dialogueItemData.DialogueReward
	elif dialogueItemData.OptionsNextType1 != 0:
		DialogueRewardID = GetDialogueRewardID(dialogueItemData.OptionsValue1)
	if DialogueRewardID == 0 and dialogueItemData.OptionsNextType2 != 0:
		DialogueRewardID = GetDialogueRewardID(dialogueItemData.OptionsValue2)
	elif dialogueItemData.NextID != 0:
		DialogueRewardID = GetDialogueRewardID(dialogueItemData.NextID)
	return DialogueRewardID


def deal_guide_dialogue_reward():
	GuideActionData = Utils.getTableData("GuideAction")
	DialogueRewardIDs = {}
	for item in GuideActionData.table:
		if item.getPrimaryKey() != "ID":
			continue
		DialogueRewardID = 0
		if item.DialogueID != 0:
			DialogueRewardID = GetDialogueRewardID(item.DialogueID)
		item.setAttrNameFieldDef("DialogueRewardID", DOMAIN_ALL, Int(), "对话ID")
		item.DialogueRewardID = DialogueRewardID
		
		if item.DialogueRewardID != 0:
			DialogueRewardIDs[item.ID] = item.DialogueRewardID
	
	# 增加新行数据
	row = GuideActionData.addNewRow("DialogueRewardIDs", DOMAIN_ALL, Dict(Int(), Int()), "对话奖励ID")
	setattr(row, "DialogueRewardIDs", DialogueRewardIDs)


def deal_rank_data():
	RankCfgData = Utils.getTableData("RankCfg")
	RankTypeMaxRewardNum = Utils.getTableRowDataByPrimaryKey("RankRewardSlotCfg",
	                                                         "RankTypeMaxRewardNum").RankTypeMaxRewardNum
	
	GroupMaxRewardNum = Utils.getTableRowDataByPrimaryKey("SpecialRewardSettlement",
	                                                      "GroupMaxRewardNum").GroupMaxRewardNum
	
	for item in RankCfgData.table:
		if item.getPrimaryKey() != "ID":
			continue
		
		isArenaRank = item.RankType == 7  # 7是竞技场排名
		MaxRankSize = item.MaxRankSize
		maxRewardCount = RankTypeMaxRewardNum.get(item.ID, 0)
		if MaxRankSize < maxRewardCount:
			raise Exception("RankCfg ID: %s MaxRankSize: %s 小于 RankTypeMaxRewardNum: %s" % (
				item.ID, MaxRankSize, maxRewardCount))
		
		if item.NeedSendMailReward and not isArenaRank:
			if maxRewardCount == 0:
				raise Exception("RankCfg ID: %s 配置了NeedSendMailReward,没有在RankRewardSlotCfg配置奖励" % item.ID)
		
		if item.DailyRewardGroup > 0:
			maxRewardCount = GroupMaxRewardNum.get(item.DailyRewardGroup, 0)
			if MaxRankSize < maxRewardCount:
				raise Exception("RankCfg ID: %s MaxRankSize: %s 小于 SpecialRewardSettlement: %s" % (
					item.ID, MaxRankSize, maxRewardCount))
		
		if item.WeekRewardGroup > 0:
			maxRewardCount = GroupMaxRewardNum.get(item.WeekRewardGroup, 0)
			if MaxRankSize < maxRewardCount:
				raise Exception("RankCfg ID: %s MaxRankSize: %s 小于 SpecialRewardSettlement: %s" % (
					item.ID, MaxRankSize, maxRewardCount))


AllRewardItemIDs = set()  # 加一下特殊的过滤ID
RewardID2ItemIDs = {}
