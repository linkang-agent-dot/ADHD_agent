# -*- coding: utf-8 -*-
from defs import *
import Utils

MONEY_TYPE = 1
UNION_RES_TYPE = 2
RES_TYPE = 3
RARE_RES_TYPE = 4
DISCOUNT_ITEM_TYPE = 6
PRODUCT_TYPE = 10  # 生产道具
CHEST_TYPE = 11
SHIP_EQUIP_TYPE = 17

SKILL_CD = 23  # 技能CD道具类型

ITEM_USE_EFFECT_AFFIX = 1  # 数值效果
ITEM_USE_EFFECT_REWARD = 2  # 奖励效果
ITEM_USE_EFFECT_HERO = 3  # 英雄效果
ITEM_USE_EFFECT_FRAME = 4  # 头像框效果
ITEM_USE_EFFECT_SOLDIER = 5  # 士兵效果
ITEM_USE_EFFECT_SHIP_SKIN = 9  # 船只皮肤效果
ITEM_USE_EFFECT_RECALL = 10  # 召回效果
ITEM_USE_EFFECT_MEMORY = 11  # 回忆效果
ITEM_USE_EFFECT_FURNITURE = 12  # 家具效果
ITEM_USE_EFFECT_SHIP_EQUIP = 13  # 船只装备效果
ITEM_USE_EFFECT_SKIN = 14  # 皮肤效果
ITEM_USE_MEMORIAL_CARD = 15  # 纪念卡
ITEM_USE_EFFECT_HERO_EQUIP = 16  # 英雄装备
ITEM_USE_EFFECT_FURNITURE_SKIN = 17  # 家具皮肤(换模型)
ITEM_USE_EFFECT_TITLE = 18  # 获取头衔
ITEM_USE_EFFECT_FURNITURE_SURFACE_SKIN = 19  # 家具皮肤（地板 墙体）
ITEM_USE_EFFECT_SELECT_BOX = 20  # 选择箱子
ITEM_USE_EFFECT_LIMIT_BUFF = 21  # 限时buff
ITEM_USE_EFFECT_HERO_SKIN = 22  # 英雄皮肤
ITEM_USE_EFFECT_ITEM_OBTAIN = 23  # 使用跳转
ITEM_USE_EFFECT_ITEM_EMOJI = 24  # 获得表情
ITEM_USE_EFFECT_CURE_HERO = 25  # 治疗英雄
ITEM_USE_EFFECT_SKILL_CD = 26  # 技能CD
ITEM_USE_EFFECT_DISCOUNT = 27  # 折扣
ITEM_USE_EFFECT_GVG_AFFIX = 28  # GVG数值效果

ITEM_USE_TYPE_AUTO = 1  # 自动使用

INVALID_EXPIRE_ITEM_TYPES = {MONEY_TYPE, UNION_RES_TYPE, RES_TYPE, PRODUCT_TYPE}

import os

SHEET_NAME = os.path.basename(__file__).replace("_def.py", "")
from datetime import datetime, timezone

current_utc_time = datetime.now(timezone.utc)
formatted_time = current_utc_time.strftime("%Y-%m-%d %H:%M:%S")
utc_timestamp = Utils.convertToUtcTimestamp(formatted_time) * 1000


@converter
def user_convert_func(item):
	if item.Type == 0:
		raise Exception("item %s Type 不能为0" % item.ID)
	
	if item.ID < 0 or item.ID >= 10000000:
		raise Exception("item %s ID 超出范围10000000" % item.ID)
	
	if item.Type == SHIP_EQUIP_TYPE:
		item.UseEffect = ITEM_USE_EFFECT_SHIP_EQUIP
	
	if item.IsCount:
		register_tasktype_be_depended_data(440, item.ID)
	
	UseEffect = item.UseEffect
	UseParameter = item.UseParameter
	longParameter = []
	UseParameterCount = len(UseParameter)
	HeroID = 0
	ShipEquipID = 0
	if UseEffect == ITEM_USE_EFFECT_AFFIX or UseEffect == ITEM_USE_EFFECT_GVG_AFFIX:
		if UseParameterCount % 2 != 0 or UseParameterCount == 0:
			raise Exception("%s UseParameter 数量必须是2的倍数" % item.ID)
		for i in range(0, UseParameterCount, 2):
			affixID = UseParameter[i]
			ParamVal = UseParameter[i + 1]
			register_depend_config_and_val("BuffTemplate", affixID, SHEET_NAME)
	elif UseEffect == ITEM_USE_EFFECT_REWARD:
		if UseParameterCount != 1:
			raise Exception("%s UseParameter 数量不能为0" % item.ID)
		register_depend_config_and_val("Reward", UseParameter[0], SHEET_NAME)
	elif UseEffect == ITEM_USE_EFFECT_HERO:
		if UseParameterCount != 1:
			raise Exception("%s UseParameter 数量必须为1" % item.ID)
		HeroID = UseParameter[0]
		register_depend_config_and_val("Hero", HeroID, SHEET_NAME)
	elif UseEffect == ITEM_USE_EFFECT_FRAME:
		if UseParameterCount != 2:
			raise Exception("%s UseParameter 数量必须为2" % item.ID)
		FrameID = UseParameter[0]
		register_depend_config_and_val("PersonalizeAvatarFrameCfg", FrameID, SHEET_NAME)
	elif UseEffect == ITEM_USE_EFFECT_SOLDIER:
		if UseParameterCount != 1:
			raise Exception("%s UseParameter 数量必须为1" % item.ID)
		SoldierID = UseParameter[0]
		register_depend_config_and_val("Soldier", SoldierID, SHEET_NAME)
		pass
	elif UseEffect == ITEM_USE_EFFECT_SHIP_SKIN:
		# 第 3 个参数可选（2026-11 钓鱼日榜灰鲸 15191）：已拥有该永久船皮时，每件重复折算的钻石数（服务端 StorageMeta.Item EffectTypeShipSkin）
		if UseParameterCount not in (2, 3):
			raise Exception("%s UseParameter 数量必须为2或3" % item.ID)
		if UseParameterCount == 3 and UseParameter[2] < 0:
			raise Exception("%s UseParameter 第3个(重复补钻数)不能为负" % item.ID)
		SkinID = UseParameter[0]
		register_depend_config_and_val("ShipSkin", SkinID, SHEET_NAME)
	elif UseEffect == ITEM_USE_EFFECT_MEMORY:
		if UseParameterCount != 1:
			raise Exception("%s UseParameter 数量必须为1" % item.ID)
		MemoryID = UseParameter[0]
		register_depend_config_and_val("Memory", MemoryID, SHEET_NAME)
	elif UseEffect == ITEM_USE_EFFECT_FURNITURE:
		if UseParameterCount != 1:
			raise Exception("%s UseParameter 数量必须为1" % item.ID)
		FurnitureID = UseParameter[0]
		register_depend_config_and_val("FurnitureDecorate", FurnitureID, SHEET_NAME)
	elif UseEffect == ITEM_USE_EFFECT_SHIP_EQUIP:
		if UseParameterCount != 1:
			raise Exception("%s UseParameter 数量必须为1" % item.ID)
		ShipEquipID = UseParameter[0]
		if ShipEquipID == 0:
			raise Exception("%s UseParameter 不能为0" % item.ID)
		register_depend_config_and_val("ShipEquip", ShipEquipID, SHEET_NAME)
	elif UseEffect == ITEM_USE_EFFECT_SKIN:
		if UseParameterCount != 3:
			raise Exception("%s UseParameter 数量必须为3" % item.ID)
		SkinID = UseParameter[0]
		register_depend_config_and_val("Skin", SkinID, SHEET_NAME)
		longParameter.extend(UseParameter)
	elif UseEffect == ITEM_USE_MEMORIAL_CARD:
		for MemorialCardId in UseParameter:
			register_depend_config_and_val("MemorialCard", MemorialCardId, SHEET_NAME)
	elif UseEffect == ITEM_USE_EFFECT_HERO_EQUIP:
		if UseParameterCount != 1:
			raise Exception("%s UseParameter 数量必须为1" % item.ID)
		HeroEquipID = UseParameter[0]
		if HeroEquipID == 0:
			raise Exception("%s UseParameter 不能为0" % item.ID)
		register_depend_config_and_val("HeroEquip", HeroEquipID, SHEET_NAME)
	elif UseEffect == ITEM_USE_EFFECT_FURNITURE_SKIN:
		if UseParameterCount != 1:
			raise Exception("%s UseParameter 数量必须为1" % item.ID)
		SkinID = UseParameter[0]
		if SkinID == 0:
			raise Exception("%s UseParameter 不能为0" % item.ID)
		register_depend_config_and_val("FurnitureDecorateSkin", SkinID, SHEET_NAME)
	elif UseEffect == ITEM_USE_EFFECT_FURNITURE_SURFACE_SKIN:
		if UseParameterCount != 1:
			raise Exception("%s UseParameter 数量必须为1" % item.ID)
		SkinID = UseParameter[0]
		if SkinID == 0:
			raise Exception("%s UseParameter 不能为0" % item.ID)
		register_depend_config_and_val("FurnitureSkin", SkinID, SHEET_NAME)
	
	elif UseEffect == ITEM_USE_EFFECT_TITLE:
		if UseParameterCount != 2:
			raise Exception("%s UseParameter 数量必须为2" % item.ID)
		TitleId = UseParameter[0]
		register_depend_config_and_val("PlayerTitle", TitleId, SHEET_NAME)
	elif UseEffect == ITEM_USE_EFFECT_SELECT_BOX:
		if UseParameterCount != 1:
			raise Exception("%s UseParameter 数量必须为1" % item.ID)
		if item.UseType == 1:
			raise Exception("%s 选择类型的不能配置为自动使用" % item.ID)
	elif UseEffect == ITEM_USE_EFFECT_LIMIT_BUFF:
		if UseParameterCount != 3:
			raise Exception("%s UseParameter 数量必须为3" % item.ID)
		BuffID = UseParameter[0]
		if UseParameter[2] <= 0:
			raise Exception("%s UseParameter[2] 不能小于0" % item.ID)
		register_depend_config_and_val("BuffTemplate", BuffID, SHEET_NAME)
	elif UseEffect == ITEM_USE_EFFECT_HERO_SKIN:
		if UseParameterCount != 2:
			raise Exception("%s UseParameter 数量必须为2" % item.ID)
		SkinID = UseParameter[0]
		register_depend_config_and_val("HeroSkin", SkinID, SHEET_NAME)
	elif UseEffect == ITEM_USE_EFFECT_ITEM_OBTAIN:
		if UseParameterCount != 1:
			raise Exception("%s UseParameter 数量必须为1" % item.ID)
		register_depend_config_and_val("ItemObtain", UseParameter[0], SHEET_NAME)
		if item.UseType == ITEM_USE_TYPE_AUTO:
			raise Exception("%s ItemObtain类型的不能配置为自动使用" % item.ID)
	elif UseEffect == ITEM_USE_EFFECT_ITEM_EMOJI:
		if UseParameterCount != 1:
			raise Exception("%s UseParameter 数量必须为1" % item.ID)
		EmoticonsCfgID = UseParameter[0]
		register_depend_config_and_val("Emoticons", EmoticonsCfgID, SHEET_NAME)
	elif UseEffect == ITEM_USE_EFFECT_SKILL_CD:
		if UseParameterCount != 1:
			raise Exception("%s UseParameter 数量必须为1" % item.ID)
		if item.Type != SKILL_CD:
			raise Exception("%s UseEffect=%s 时 Type 必须=%s" % (item.ID, ITEM_USE_EFFECT_SKILL_CD, SKILL_CD))
	elif UseEffect == ITEM_USE_EFFECT_DISCOUNT:
		if UseParameterCount != 1:
			raise Exception("%s UseParameter 数量必须为1" % item.ID)
		if UseParameter[0] <= 0 or UseParameter[0] >= 100:
			raise Exception("%s UseParameter 折扣值必须在1~99之间" % item.ID)
		if item.Type != DISCOUNT_ITEM_TYPE:
			raise Exception("%s UseEffect=%s 时 Type 必须=%s" % (item.ID, ITEM_USE_EFFECT_DISCOUNT, DISCOUNT_ITEM_TYPE))
	
	if item.Type == SKILL_CD:
		if item.UseEffect != ITEM_USE_EFFECT_SKILL_CD:
			raise Exception("item %s Type 为技能恢复冷却时 UseEffect 必须= %s" % (item.ID, ITEM_USE_EFFECT_SKILL_CD))
	
	item.setAttrNameFieldDef("HeroCfgID", DOMAIN_ALL, Int(), "对应英雄配置ID")
	item.HeroCfgID = HeroID
	
	item.setAttrNameFieldDef("ShipEquipCfgID", DOMAIN_ALL, Int(), "对应船只装备配置ID")
	item.ShipEquipCfgID = ShipEquipID
	
	item.setAttrNameFieldDef("UseParameterLong", DOMAIN_ALL, List(Long()), "long类型的UseParameter")
	item.UseParameterLong = longParameter
	
	IsExpireItem = False
	item.setAttrNameFieldDef("AbsoluteExpireTime", DOMAIN_ALL, Long(), "绝对过期时间")
	item.AbsoluteExpireTime = 0
	if item.ItemLife != 0 or item.ItemLife2:
		if item.ItemLife != 0 and item.ItemLife2:
			raise Exception("item %s 配置了ItemLife且配置ItemLife2 只支持一个" % item.ID)
		
		if item.ItemLife2:
			# 开始时间
			expireTime = Utils.convertToUtcTimestamp(item.ItemLife2)
			item.AbsoluteExpireTime = expireTime * 1000
			
			if item.AbsoluteExpireTime < utc_timestamp:
				raise Exception("ItemID: %s 物品已经过期，请及时处理" % item.ID)
		
		IsExpireItem = True
	delattr(item, "ItemLife2")
	
	if IsExpireItem:
		if item.Type in INVALID_EXPIRE_ITEM_TYPES:
			raise Exception("item %s 类型 %s 不能配置为限时道具" % (item.ID, item.Type))
	
	item.setAttrNameFieldDef("IsExpireItem", DOMAIN_ALL, Bool(), "是否为限时道具")
	item.IsExpireItem = IsExpireItem
	
	return item


@convertTable
def table_convert_func(otable):
	# 皮肤道具(UseEffect=22)的 DK_Icon 不得与任何"获得英雄"道具(UseEffect=3)同图:
	# 奖励格子里两者会渲染成完全相同的图标, 玩家无法区分英雄和皮肤
	# (2026-09-01 实例: 53034/53035 曾直接复用 50034 的英雄头像 DK_Img_C_H_34)
	HeroItemDKIcons = {}
	for item in otable.table:
		if item.UseEffect == ITEM_USE_EFFECT_HERO and getattr(item, "DKIcon", ""):
			HeroItemDKIcons.setdefault(item.DKIcon, item.ID)
	for item in otable.table:
		if item.UseEffect == ITEM_USE_EFFECT_HERO_SKIN:
			dkIcon = getattr(item, "DKIcon", "")
			if dkIcon in HeroItemDKIcons:
				raise Exception("item %s 皮肤道具 DK_Icon(%s) 与英雄道具 %s 同图, 请改用皮肤专属头像(如 %s_SkinXX)"
				                % (item.ID, dkIcon, HeroItemDKIcons[dkIcon], dkIcon))
	
	MoneyItemIDs = []
	ResItemIDs = []
	RareResItemIDs = []
	ChestItemIDs = []
	ShipSkinIDs = {}
	DonateItemInfos = {}
	ObtainHeroToItemIDMap = {}
	CitySkinIDs = {}
	MemorialCardIDIDs = {}
	ObtainFurnitureIDToItemIDMap = {}
	ObtainFurnitureSkinToItemIDMap = {}
	EmojiToItemIDMap = {}
	for item in otable.table:
		if item.Type == MONEY_TYPE:
			MoneyItemIDs.append(item.ID)
		elif item.Type == RES_TYPE:
			ResItemIDs.append(item.ID)
		elif item.Type == RARE_RES_TYPE:
			RareResItemIDs.append(item.ID)
		elif item.Type == CHEST_TYPE:
			ChestItemIDs.append(item.ID)
		
		if item.UseEffect == ITEM_USE_EFFECT_HERO:
			UseParameterCount = len(item.UseParameter)
			if UseParameterCount == 1:
				ObtainHeroToItemIDMap[item.UseParameter[0]] = item.ID
		
		if item.UseEffect == ITEM_USE_EFFECT_FURNITURE:
			UseParameterCount = len(item.UseParameter)
			if UseParameterCount == 1:
				ObtainFurnitureIDToItemIDMap[item.UseParameter[0]] = item.ID
		
		if item.UseEffect == ITEM_USE_EFFECT_FURNITURE_SURFACE_SKIN:
			UseParameterCount = len(item.UseParameter)
			if UseParameterCount == 1:
				ObtainFurnitureSkinToItemIDMap[item.UseParameter[0]] = item.ID
		
		if item.UseEffect == ITEM_USE_EFFECT_ITEM_EMOJI:
			UseParameterCount = len(item.UseParameter)
			if UseParameterCount == 1:
				EmojiToItemIDMap[item.UseParameter[0]] = item.ID
		
		if item.GuildDonateCoin > 0 or item.GuildDonateAward2 > 0 or item.GuildDonateBeer > 0 or item.GuildDonateMP > 0:
			if item.Type == 4 and (
					item.GuildDonateCoin == 0 or item.GuildDonateAward2 == 0 or item.GuildDonateBeer == 0):
				raise Exception("item %s 公会捐献配置错误" % item)
			DonateItemInfos[item.ID] = {}
			DonateItemInfos[item.ID]["GuildDonateCoin"] = item.GuildDonateCoin
			DonateItemInfos[item.ID]["GuildDonateAward"] = item.GuildDonateAward2
			DonateItemInfos[item.ID]["GuildDonateBeer"] = item.GuildDonateBeer
			DonateItemInfos[item.ID]["GuildDonateMP"] = item.GuildDonateMP
		
		delattr(item, "GuildDonateCoin")
		delattr(item, "GuildDonateAward2")
		delattr(item, "GuildDonateBeer")
		delattr(item, "GuildDonateMP")
		
		if item.UseEffect == ITEM_USE_EFFECT_SHIP_SKIN:
			UseParameterCount = len(item.UseParameter)
			if UseParameterCount == 2:
				SkinID = item.UseParameter[0]
				if SkinID not in ShipSkinIDs:
					ShipSkinIDs[SkinID] = {}
					ShipSkinIDs[SkinID]["Vals"] = []
				ShipSkinIDs[SkinID]["Vals"].append(item.ID)
		
		if item.UseEffect == ITEM_USE_EFFECT_SKIN:
			UseParameterCount = len(item.UseParameter)
			if UseParameterCount == 3:
				citySkinID = item.UseParameter[0]
				if citySkinID not in CitySkinIDs:
					CitySkinIDs[citySkinID] = {}
					CitySkinIDs[citySkinID]["Vals"] = []
				CitySkinIDs[citySkinID]["Vals"].append(item.ID)
	
	for key in ShipSkinIDs.keys():
		newVals = sorted(ShipSkinIDs[key]["Vals"])
		ShipSkinIDs[key]["Vals"] = newVals
	
	for key in CitySkinIDs.keys():
		newVals = sorted(CitySkinIDs[key]["Vals"])
		CitySkinIDs[key]["Vals"] = newVals
	
	# 增加新行数据
	row = otable.addNewRow("MoneyItemIDs", DOMAIN_ALL, List(Int()), "货币列表")
	setattr(row, "MoneyItemIDs", MoneyItemIDs)
	
	row = otable.addNewRow("ResItemIDs", DOMAIN_ALL, List(Int()), "资源列表")
	setattr(row, "ResItemIDs", ResItemIDs)
	
	row = otable.addNewRow("RareResItemIDs", DOMAIN_ALL, List(Int()), "稀有资源列表")
	setattr(row, "RareResItemIDs", RareResItemIDs)
	
	row = otable.addNewRow("ChestItemIDs", DOMAIN_ALL, List(Int()), "宝箱列表")
	setattr(row, "ChestItemIDs", ChestItemIDs)
	
	row = otable.addNewRow("ShipSkinIDs", DOMAIN_ALL, Dict(Int(), ListInnerMessage(Int())), "船只皮肤IDs")
	setattr(row, "ShipSkinIDs", ShipSkinIDs)
	
	row = otable.addNewRow("ObtainHeroToItemIDMap", DOMAIN_ALL, Dict(Int(), Int()), "获得英雄对应道具ID")
	setattr(row, "ObtainHeroToItemIDMap", ObtainHeroToItemIDMap)
	
	row = otable.addNewRow("ObtainFurnitureIDToItemIDMap", DOMAIN_ALL, Dict(Int(), Int()), "获得家具对应道具ID")
	setattr(row, "ObtainFurnitureIDToItemIDMap", ObtainFurnitureIDToItemIDMap)
	
	row = otable.addNewRow("ObtainFurnitureSkinToItemIDMap", DOMAIN_ALL, Dict(Int(), Int()), "获得家具皮肤对应道具ID")
	setattr(row, "ObtainFurnitureSkinToItemIDMap", ObtainFurnitureSkinToItemIDMap)
	
	row = otable.addNewRow("DonateItemInfos", DOMAIN_ALL, Dict(Int(), CustomMessageType("CDonateItemInfo",
	                                                                                    [[DOMAIN_ALL, "GuildDonateCoin",
	                                                                                      Int(), "GuildDonateCoin"],
	                                                                                     [DOMAIN_ALL,
	                                                                                      "GuildDonateAward", Int(),
	                                                                                      "GuildDonateAward"],
	                                                                                     [DOMAIN_ALL, "GuildDonateBeer",
	                                                                                      Int(), "GuildDonateBeer"],
	                                                                                     [DOMAIN_ALL, "GuildDonateMP",
	                                                                                      Int(), "GuildDonateMP"]])),
	                       "公会捐献配置")
	setattr(row, "DonateItemInfos", DonateItemInfos)
	
	row = otable.addNewRow("CitySkinIDs", DOMAIN_ALL, Dict(Int(), ListInnerMessage(Int())), "主城皮肤IDs")
	setattr(row, "CitySkinIDs", CitySkinIDs)
	
	row = otable.addNewRow("EmojiToItemIDMap", DOMAIN_ALL, Dict(Int(), Int()), "表情对应道具ID")
	setattr(row, "EmojiToItemIDMap", EmojiToItemIDMap)
	
	return otable
