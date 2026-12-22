# -*- coding: utf-8 -*-
from defs import *

import os

SHEET_NAME = os.path.basename(__file__).replace("_def.py", "")


def _split_ints(s, field, itemID):
	try:
		return [int(x) for x in s.split("|") if x != ""]
	except ValueError:
		raise Exception("ActvFlashSale %d %s invalid int list: %s" % (itemID, field, s))


@converter
def user_convert_func(item):
	offsets = _split_ints(item.ScheduleOffsets, "ScheduleOffsets", item.Id)
	durations = _split_ints(item.Durations, "Durations", item.Id)
	if not offsets or len(offsets) != len(durations):
		raise Exception("ActvFlashSale %d ScheduleOffsets/Durations must be non-empty and same length" % item.Id)
	for i in range(len(offsets)):
		if durations[i] <= 0:
			raise Exception("ActvFlashSale %d Durations[%d] must be > 0" % (item.Id, i))
		if offsets[i] < 0 or offsets[i] + durations[i] > 86400:
			raise Exception("ActvFlashSale %d window %d exceeds one day (offset %d + duration %d)" % (
				item.Id, i, offsets[i], durations[i]))
		if i > 0 and offsets[i] < offsets[i - 1] + durations[i - 1]:
			raise Exception("ActvFlashSale %d windows overlap at index %d" % (item.Id, i))

	if item.PersonalLimitPerWindow <= 0:
		raise Exception("ActvFlashSale %d PersonalLimitPerWindow must be > 0" % item.Id)

	# 2026-08-04 用户拍板「分享/助力/抽奖整条链砍掉，只做核心货架+售卖」
	#   ⇒ 下列 5 个字段（AssistThresholds / AssistRewardIds / RafflePoolGroup
	#     / RaffleTicketItemId / SkinBoxItemId）全部改为**可空**，原来的"必填"校验放开。
	#   为什么原来是必填：它们是 X2 玩法的硬约束（助力三档必须与奖励等长、奖池必 fork），
	#   在玩法存在时是对的；玩法砍掉后配置清空，必填校验会让导表直接 exit1（实测就是这么被拦住的）。
	#   ⚠️ **PackGroup 仍是必填**——那是货架本体，与抽奖无关，别一起放开。
	#   要恢复社交/抽奖玩法：把下面三段 if 的校验体改回 raise 即可（校验逻辑原样保留在注释里）。
	thresholds = _split_ints(item.AssistThresholds, "AssistThresholds", item.Id)
	assistRewards = _split_ints(item.AssistRewardIds, "AssistRewardIds", item.Id)
	if thresholds or assistRewards:
		# 只在"配了"的情况下才校验一致性（保留原规则：非空且等长、严格递增）
		if len(thresholds) != len(assistRewards):
			raise Exception("ActvFlashSale %d AssistThresholds/AssistRewardIds must be same length" % item.Id)
		for i in range(1, len(thresholds)):
			if thresholds[i] <= thresholds[i - 1]:
				raise Exception("ActvFlashSale %d AssistThresholds must be strictly ascending" % item.Id)
	# 助力档奖励逐个登记 Reward 依赖（字符串列 row3 无法挂引用，def 里补）
	# ⚠️ 这条 register 必须跟着"配了才校验"——否则空列表时不登记依赖，正是我们要的效果
	for rewardID in assistRewards:
		register_depend_config_and_val("Reward", rewardID, SHEET_NAME)

	if item.PackGroup <= 0:
		raise Exception("ActvFlashSale %d PackGroup must be configured" % item.Id)

	# X3NEW-3733 阶段奖（本期累计购买份数达档领奖）：两列同空=不开；配了则等长、门槛>0 且严格递增、奖励>0。
	# 档位数上限 31：服务端已领状态是 int32 位掩码（stageRewardClaimed 第 k 位 = 第 k 档已领）。
	# Reward 依赖由 row3 的 Reward 引用逐元素校验，这里不重复 register。
	stageThresholds = list(item.StageThresholds or [])
	stageRewards = list(item.StageRewardIds or [])
	if stageThresholds or stageRewards:
		if len(stageThresholds) != len(stageRewards):
			raise Exception("ActvFlashSale %d StageThresholds/StageRewardIds must be same length" % item.Id)
		if len(stageThresholds) > 31:
			raise Exception("ActvFlashSale %d StageThresholds at most 31 tiers" % item.Id)
		for i in range(len(stageThresholds)):
			if stageThresholds[i] <= 0 or stageRewards[i] <= 0:
				raise Exception("ActvFlashSale %d Stage tier %d threshold/reward must be > 0" % (item.Id, i))
			if i > 0 and stageThresholds[i] <= stageThresholds[i - 1]:
				raise Exception("ActvFlashSale %d StageThresholds must be strictly ascending" % item.Id)

	return item
