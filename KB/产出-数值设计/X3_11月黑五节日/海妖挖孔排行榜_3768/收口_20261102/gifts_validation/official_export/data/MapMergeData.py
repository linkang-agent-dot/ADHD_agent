
tableData = {
	'CfgCount': 3,
	'Configs': {
		101:{'ID': 101, 'Area': [1, 8], 'Gap': [64, ], 'MergeSeaArea': 73, 'FirstAreaID': 1},
		102:{'ID': 102, 'Area': [2, 4], 'Gap': [32, ], 'MergeSeaArea': 38, 'FirstAreaID': 2},
		103:{'ID': 103, 'Area': [1, 2, 4, 8], 'Gap': [16, 32, 64], 'MergeSeaArea': 127, 'FirstAreaID': 1},
	},
	'MergeSeaArea2SeaArea': {73: '73,1,8', 38: '38,2,4', 127: '127,73,38'},
	'MergeSeaArea2SeaAreaList': {73: {'Vals': [1, 8]}, 38: {'Vals': [2, 4]}, 127: {'Vals': [73, 38]}},
	'Gap2OriginSeaAreaID': {64: 1, 32: 2, 16: 1},
	'Stage2SeaArea2MapMergeID': {1: 101, 2: 102},
	'AllMapMergeID': 103,
	'SeaArea2FirstSeaArea': {73: 1, 38: 2, 127: 1},
}
