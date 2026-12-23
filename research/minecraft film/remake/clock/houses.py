"""The plains-village houses that lie ready in the game: size, entrance, its side, and the joint blocks ("jigsaw")
that place template leaves standing and the block each should become. Read from the game file of 26.4.1."""
HOUSES = {
'small_house_1' : ((7, 7, 7), (0, 0, 3), 'west_up', [(0, 0, 3, 'oak_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]'), (3, 0, 3, 'oak_planks')]) ,
'small_house_2' : ((7, 7, 7), (0, 0, 3), 'west_up', [(0, 0, 3, 'oak_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]'), (3, 0, 3, 'oak_planks')]) ,
'small_house_3' : ((7, 7, 7), (0, 0, 3), 'west_up', [(0, 0, 3, 'oak_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]'), (3, 0, 3, 'oak_planks')]) ,
'small_house_4' : ((7, 7, 7), (0, 0, 3), 'west_up', [(0, 0, 3, 'oak_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]'), (3, 0, 3, 'oak_planks')]) ,
'small_house_5' : ((9, 11, 9), (0, 1, 4), 'west_up', [(0, 0, 1, 'dirt'), (1, 0, 7, 'dirt'), (8, 0, 3, 'dirt'), (0, 1, 4, 'cobblestone_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]'), (3, 1, 2, 'oak_planks'), (3, 1, 5, 'oak_planks')]) ,
'medium_house_1' : ((13, 8, 11), (0, 1, 4), 'west_up', [(10, 0, 0, 'dirt'), (0, 1, 4, 'structure_void'), (4, 1, 7, 'oak_planks'), (6, 1, 6, 'oak_planks')]) ,
'big_house_1' : ((7, 11, 11), (0, 1, 5), 'west_up', [(3, 0, 3, 'cobblestone'), (3, 0, 8, 'cobblestone'), (0, 1, 5, 'structure_void'), (3, 4, 2, 'oak_planks'), (3, 4, 8, 'oak_planks')]) ,
'library_1' : ((11, 10, 17), (0, 0, 8), 'west_up', [(0, 0, 8, 'cobblestone_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]')]) ,
'temple_3' : ((11, 7, 7), (0, 0, 3), 'west_up', [(0, 0, 3, 'cobblestone_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]')]) ,
'butcher_shop_1' : ((11, 8, 12), (0, 0, 3), 'west_up', [(0, 0, 3, 'oak_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]'), (6, 0, 9, 'dirt')]) ,
'weaponsmith_1' : ((9, 8, 11), (0, 0, 3), 'west_up', [(0, 0, 3, 'cobblestone_stairs[facing=east,half=bottom,shape=straight,waterlogged=false]')]) ,
'stable_1' : ((9, 7, 16), (0, 1, 8), 'west_up', [(0, 0, 11, 'grass_block'), (0, 0, 15, 'grass_block'), (2, 0, 2, 'grass_block'), (4, 0, 10, 'grass_block'), (6, 0, 1, 'grass_block'), (7, 0, 7, 'grass_block'), (7, 0, 14, 'grass_block'), (0, 1, 8, 'structure_void')]) ,
'small_farm_1' : ((7, 6, 9), (0, 0, 4), 'west_up', [(0, 0, 4, 'oak_log')]) ,
}

FOUNTAIN = [(0, 0, 6, 'dirt_path'), (1, 0, 2, 'dirt_path'), (2, 0, 1, 'dirt_path'), (2, 0, 7, 'dirt_path'), (7, 0, 2, 'dirt_path'), (7, 0, 7, 'dirt_path'), (0, 1, 4, 'structure_void'), (4, 1, 0, 'structure_void'), (4, 1, 8, 'structure_void'), (8, 1, 4, 'structure_void')]     # size [9, 4, 9]
