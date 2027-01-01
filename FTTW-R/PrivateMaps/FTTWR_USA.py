# Fallout USA map for Fallout: The Wasteland - Resurrection
# 104x60 land mask scaled edge to edge from the supplied cropped USA reference.
# Huge is the full 104x60 design; smaller sizes scale this same footprint down.
# Southern Florida keys and Caribbean islands are omitted.

from CvPythonExtensions import *
import CvMapGeneratorUtil
from CvMapGeneratorUtil import TerrainGenerator
from CvMapGeneratorUtil import FeatureGenerator
from CvMapGeneratorUtil import BonusBalancer

BASE_WIDTH = 104
BASE_HEIGHT = 60
SOUTHERN_WATER_ROWS = 0
VAULT_MIN_SPACING = 4
WESTERN_START_MAX_X = 50
# Route centers stay at least two tiles apart, leaving one empty tile between
# separate roads/railways so Civ4's diagonal route art cannot join them.
ROUTE_MIN_CENTER_DISTANCE = 2
ROUTE_MAX_LOCAL_SHIFT = 3

LAND_MASK = (
    "......###.#################################################################################.####........",
    "........#.################################################################################.#####.......#",
    "........#.################################################################################.#####.......#",
    "......#############################################################################################.#..#",
    "........################################################################################..##############",
    "......#################################################################################################.",
    "......#################################################################################################.",
    "......###############################################################################################...",
    "......#########################################################################################..###....",
    "......#########################################################################################..###....",
    "....#.#########################################################################################.###.....",
    ".....#########################################################################################...##.....",
    ".....#######################################################################################............",
    ".....#######################################################################################............",
    "....#######################################################################################.............",
    "....#######################################################################################.............",
    "....########################################################################################............",
    "....########################################################################################............",
    "...#########################################################################################............",
    "...#######################################################################################..............",
    "...#######################################################################################..............",
    "...#######################################################################################..............",
    "...####################################################################################.................",
    "...####################################################################################.................",
    "...####################################################################################.................",
    "#######################################################################################.................",
    "....###############################.##################################################..................",
    "....##################################################################################..................",
    "....##################################################################################..................",
    "....##################################################################################..................",
    "....##################################################################################..................",
    ".....#################################################################################..................",
    ".....#################################################################################..................",
    ".....#################################################################################..................",
    ".....#################################################################################..................",
    "........##############################################################################..................",
    "........##############################################################################..................",
    ".........###########################################################################....................",
    "..........#########################################################################.....................",
    "..........#########################################################################.....................",
    "..........########################################################################......................",
    "..........#######################################################################.......................",
    "..........#####################################################################.........................",
    "..........#####################################################################.........................",
    "..........####################################################################..........................",
    "............##...#############################################################..........................",
    "............##...#############################################################..........................",
    "............##...#############################################################..........................",
    "............##...#############################################################..........................",
    ".............###..#############################################################.........................",
    "..............##..############################################........#...#####.........................",
    "..............##..############################################........#...#####.........................",
    "..............###.###################################...#.######...........######.......................",
    ".............####..#################################.......................######.......................",
    ".............####..#################################.......................######.......................",
    "..............####...############################............................#####......................",
    "................##....##########################.............................#####......................",
    ".................##....########################...............................####......................",
    ".................##....########################...............................####......................",
    ".................##...#########################................................###......................",
)

# Vault-Tec marker locations traced from the supplied Vault map and mapped to
# this 104x60 design grid. The game map cannot legibly represent dense city
# clusters, so placement enforces a minimum four-tile separation.
VAULT_SITES = (
    (39, 1), (6, 5), (13, 6), (40, 7), (54, 8), (21, 9),
    (6, 9), (53, 10), (5, 11), (25, 11), (52, 13), (41, 14),
    (5, 14), (91, 14), (84, 15), (36, 15), (16, 15), (22, 16),
    (47, 16), (58, 17), (82, 18), (87, 18), (86, 18), (65, 19),
    (86, 19), (87, 19), (89, 19), (85, 19), (86, 19), (84, 20),
    (87, 20), (60, 20), (59, 20), (35, 20), (59, 21), (10, 21),
    (52, 21), (33, 21), (47, 22), (82, 22), (3, 22), (23, 23),
    (77, 23), (73, 23), (46, 23), (69, 25), (81, 25), (58, 25),
    (46, 26), (81, 26), (49, 26), (66, 26), (10, 26), (48, 26),
    (33, 27), (73, 27), (70, 27), (79, 28), (78, 28), (53, 28),
    (76, 28), (77, 28), (73, 28), (71, 28), (78, 28), (77, 29),
    (77, 29), (33, 29), (72, 29), (77, 29), (65, 30), (70, 30),
    (17, 30), (71, 30), (78, 31), (77, 31), (17, 32), (18, 32),
    (14, 32), (17, 32), (10, 32), (18, 33), (16, 33), (18, 33),
    (63, 34), (13, 34), (66, 34), (75, 34), (47, 34), (22, 35),
    (46, 35), (11, 36), (72, 36), (32, 36), (53, 37), (12, 37),
    (66, 37), (12, 38), (13, 38), (72, 39), (65, 39), (15, 40),
    (21, 40), (14, 40), (64, 42), (47, 42), (42, 43), (71, 43),
    (57, 43), (32, 43), (15, 44), (56, 45), (57, 46), (48, 48),
    (49, 48), (45, 48), (49, 48), (48, 49), (44, 49), (45, 52)
)

# Strike markers traced from the supplied nuclear impact/fallout map. Wind
# direction is assigned by broad regional prevailing-wind bands below.
BOMB_SITES = (
    (9, 4), (24, 7), (26, 8), (29, 8), (8, 8), (40, 9),
    (42, 9), (32, 10), (43, 11), (56, 12), (85, 14), (17, 14),
    (92, 16), (63, 16), (37, 16), (70, 16), (88, 20), (83, 20),
    (9, 21), (72, 22), (66, 22), (38, 22), (21, 22), (2, 22),
    (64, 23), (79, 24), (37, 24), (84, 26), (34, 26), (51, 27),
    (4, 29), (5, 33), (61, 37), (72, 38), (19, 38), (47, 42),
    (51, 42), (29, 43), (59, 45), (35, 46), (81, 50), (43, 54),
    (82, 55), (46, 56)
)

# City ruins are marked on the same 104x60 source grid. Large urban centers
# receive a wider urban-wasteland footprint; smaller centers remain compact.
CITY_SITES = (
    ("Vancouver", 10, 1, 1), ("Seattle", 9, 4, 2), ("Portland", 7, 8, 1),
    ("San Francisco", 4, 30, 2), ("Los Angeles", 9, 39, 2),
    ("San Diego", 12, 43, 1), ("Las Vegas", 15, 30, 1),
    ("Phoenix", 22, 39, 1), ("Salt Lake City", 22, 29, 1),
    ("Denver", 40, 29, 1), ("Albuquerque", 39, 41, 1),
    ("Dallas", 58, 42, 2), ("Houston", 63, 51, 2),
    ("Kansas City", 57, 32, 1), ("Omaha", 57, 26, 1),
    ("Minneapolis", 68, 20, 1), ("Chicago", 70, 26, 2),
    ("St Louis", 69, 33, 1), ("New Orleans", 70, 48, 1),
    ("Atlanta", 78, 42, 1), ("Miami", 80, 58, 1),
    ("Washington DC", 81, 35, 2), ("Philadelphia", 83, 31, 1),
    ("New York", 84, 27, 2), ("Boston", 87, 21, 1),
    ("Detroit", 76, 25, 1), ("Cleveland", 79, 28, 1),
    ("Pittsburgh", 81, 31, 1), ("Toronto", 84, 20, 1)
)

# Resource POIs are anchored to the same 104x60 reference grid. Their art is
# deliberately reused from the existing ruins and bonus assets. The eastern
# urban hubs and military/research sites carry progressively richer pre-war
# and late-game strategic resource clusters.
FACILITY_SITES = (
    ("Hanford Reservation", 14, 10),
    ("Nellis Air Force Base", 19, 30),
    ("Cheyenne Mountain NORAD", 43, 36),
    ("Los Alamos Laboratory", 39, 40),
    ("Fort Hood", 60, 45),
    ("Wright-Patterson Air Force Base", 76, 28),
    ("Hanscom Air Force Base", 86, 24),
    ("Oak Ridge Laboratory", 75, 40),
    ("The Pentagon", 82, 35)
)

URBAN_RESOURCE_POIS = (
    ("Los Angeles", 9, 39, (("BONUS_JUNK", 3), ("BONUS_SCRAP_METAL", 2),
                             ("BONUS_BUILDING_MATERIALS", 1),
                             ("BONUS_PRE_WAR_CLOTHING", 1),
                             ("BONUS_NUKA_COLA", 1))),
    ("Las Vegas", 15, 30, (("BONUS_JUNK", 2), ("BONUS_SCRAP_METAL", 2),
                            ("BONUS_BUILDING_MATERIALS", 1),
                            ("BONUS_PRE_WAR_GOODS", 1),
                            ("BONUS_PRE_WAR_BOOZE", 1),
                            ("BONUS_ADVANCED_MUNITIONS", 1))),
    ("Denver", 40, 29, (("BONUS_JUNK", 2), ("BONUS_SCRAP_METAL", 2),
                         ("BONUS_BUILDING_MATERIALS", 2),
                         ("BONUS_PRE_WAR_TECH", 1),
                         ("BONUS_FUSION_CELLS", 1))),
    ("Dallas-Fort Worth", 58, 42, (("BONUS_JUNK", 2), ("BONUS_SCRAP_METAL", 2),
                                   ("BONUS_BUILDING_MATERIALS", 1),
                                   ("BONUS_PRE_WAR_TECH", 1),
                                   ("BONUS_FUSION_CELLS", 1))),
    ("Pittsburgh", 81, 31, (("BONUS_JUNK", 2), ("BONUS_SCRAP_METAL", 3),
                             ("BONUS_BUILDING_MATERIALS", 2),
                             ("BONUS_PRE_WAR_TECH", 1),
                             ("BONUS_PRE_WAR_GOODS", 1),
                             ("BONUS_FUSION_CELLS", 1))),
    ("Detroit", 76, 25, (("BONUS_JUNK", 2), ("BONUS_SCRAP_METAL", 3),
                          ("BONUS_BUILDING_MATERIALS", 1),
                          ("BONUS_PRE_WAR_TECH", 1),
                          ("BONUS_FUSION_CELLS", 1))),
    ("Chicago", 70, 26, (("BONUS_JUNK", 3), ("BONUS_SCRAP_METAL", 2),
                          ("BONUS_BUILDING_MATERIALS", 2),
                          ("BONUS_PRE_WAR_TECH", 2),
                          ("BONUS_PRE_WAR_GOODS", 1),
                          ("BONUS_NUKA_COLA", 1),
                          ("BONUS_FUSION_CELLS", 1),
                          ("BONUS_ADVANCED_MUNITIONS", 1))),
    ("Washington DC", 81, 35, (("BONUS_JUNK", 2), ("BONUS_SCRAP_METAL", 2),
                               ("BONUS_BUILDING_MATERIALS", 2),
                               ("BONUS_PRE_WAR_TECH", 3),
                               ("BONUS_PRE_WAR_GOODS", 1),
                               ("BONUS_FUSION_CELLS", 2),
                               ("BONUS_ADVANCED_MUNITIONS", 2))),
    ("New York", 84, 27, (("BONUS_JUNK", 3), ("BONUS_SCRAP_METAL", 2),
                           ("BONUS_BUILDING_MATERIALS", 2),
                           ("BONUS_PRE_WAR_TECH", 3),
                           ("BONUS_PRE_WAR_CLOTHING", 1),
                           ("BONUS_PRE_WAR_GOODS", 1),
                           ("BONUS_NUKA_COLA", 1),
                           ("BONUS_FUSION_CELLS", 2),
                           ("BONUS_ADVANCED_MUNITIONS", 2))),
    ("Boston", 87, 21, (("BONUS_JUNK", 2), ("BONUS_SCRAP_METAL", 1),
                        ("BONUS_BUILDING_MATERIALS", 1),
                        ("BONUS_PRE_WAR_TECH", 2),
                        ("BONUS_PRE_WAR_BOOZE", 1),
                        ("BONUS_PRE_WAR_GOODS", 1),
                        ("BONUS_FUSION_CELLS", 2),
                        ("BONUS_ADVANCED_MUNITIONS", 1)))
)

FACILITY_RESOURCE_POIS = (
    ("Hanford Reservation", 14, 10, (("BONUS_MUNITIONS", 2),
                                      ("BONUS_ADVANCED_MUNITIONS", 1),
                                      ("BONUS_PRE_WAR_TECH", 1),
                                      ("BONUS_FUSION_CELLS", 1))),
    ("Nellis Air Force Base", 19, 30, (("BONUS_MUNITIONS", 2),
                                        ("BONUS_ADVANCED_MUNITIONS", 1),
                                        ("BONUS_PRE_WAR_TECH", 1))),
    ("Cheyenne Mountain NORAD", 43, 36, (("BONUS_MUNITIONS", 2),
                                         ("BONUS_ADVANCED_MUNITIONS", 2),
                                         ("BONUS_PRE_WAR_TECH", 2),
                                         ("BONUS_FUSION_CELLS", 2))),
    ("Los Alamos Laboratory", 39, 40, (("BONUS_ADVANCED_MUNITIONS", 1),
                                       ("BONUS_PRE_WAR_TECH", 2),
                                       ("BONUS_FUSION_CELLS", 2))),
    ("Fort Hood", 60, 45, (("BONUS_MUNITIONS", 2),
                            ("BONUS_ADVANCED_MUNITIONS", 1),
                            ("BONUS_PRE_WAR_TECH", 1),
                            ("BONUS_FUSION_CELLS", 1))),
    ("Wright-Patterson Air Force Base", 76, 28, (("BONUS_MUNITIONS", 2),
                                                  ("BONUS_ADVANCED_MUNITIONS", 2),
                                                  ("BONUS_PRE_WAR_TECH", 2),
                                                  ("BONUS_FUSION_CELLS", 2))),
    ("Hanscom Air Force Base", 86, 24, (("BONUS_MUNITIONS", 2),
                                         ("BONUS_ADVANCED_MUNITIONS", 2),
                                         ("BONUS_PRE_WAR_TECH", 2),
                                         ("BONUS_FUSION_CELLS", 2))),
    ("Oak Ridge Laboratory", 75, 40, (("BONUS_ADVANCED_MUNITIONS", 1),
                                      ("BONUS_PRE_WAR_TECH", 2),
                                      ("BONUS_FUSION_CELLS", 2))),
    ("The Pentagon", 82, 35, (("BONUS_MUNITIONS", 2),
                              ("BONUS_ADVANCED_MUNITIONS", 2),
                              ("BONUS_PRE_WAR_TECH", 2),
                              ("BONUS_FUSION_CELLS", 2)))
)

FOOD_RESOURCE_POIS = (
    ("Central Valley", 8, 34, (("BONUS_BRAHMIN", 2), ("BONUS_GECKO", 2),
                               ("BONUS_BIG_HORNER", 1))),
    ("Great Basin", 22, 28, (("BONUS_GECKO", 2), ("BONUS_IGUANA", 2),
                             ("BONUS_BRAHMIN", 1))),
    ("Colorado Front Range", 41, 37, (("BONUS_BRAHMIN", 2), ("BONUS_GECKO", 2),
                                       ("BONUS_BIG_HORNER", 1))),
    ("Great Plains", 54, 30, (("BONUS_BRAHMIN", 3), ("BONUS_BIG_HORNER", 2),
                              ("BONUS_GECKO", 1))),
    ("Texas Hill Country", 60, 48, (("BONUS_BRAHMIN", 2), ("BONUS_IGUANA", 2),
                                    ("BONUS_GECKO", 1))),
    ("Appalachian Valley", 74, 41, (("BONUS_BRAHMIN", 2), ("BONUS_GECKO", 2),
                                    ("BONUS_BIG_HORNER", 1))),
    ("Florida Everglades", 80, 53, (("BONUS_IGUANA", 2), ("BONUS_GECKO", 2),
                                    ("BONUS_BRAHMIN", 1)))
)

# Gold placement follows documented mining districts across the continental
# U.S. through the 1950s. Alaska is outside this map's land mask. Counts favor
# the largest producing regions; searches allow room to find eligible hills.
GOLD_RESOURCE_POIS = (
    ("Grass Valley-Nevada City, California", 8, 22, (("BONUS_GOLD", 2),)),
    ("Mother Lode, California", 8, 28, (("BONUS_GOLD", 3),)),
    ("Bodie-Mono County, California", 13, 29, (("BONUS_GOLD", 1),)),
    ("Comstock-Virginia City, Nevada", 13, 25, (("BONUS_GOLD", 1),)),
    ("Tonopah-Goldfield, Nevada", 18, 32, (("BONUS_GOLD", 1),)),
    ("Lead-Black Hills, South Dakota", 54, 24, (("BONUS_GOLD", 3),)),
    ("Bingham, Utah", 22, 29, (("BONUS_GOLD", 2),)),
    ("Tintic, Utah", 25, 34, (("BONUS_GOLD", 1),)),
    ("Cripple Creek, Colorado", 40, 34, (("BONUS_GOLD", 2),)),
    ("Leadville, Colorado", 37, 29, (("BONUS_GOLD", 1),)),
    ("Bisbee-Warren, Arizona", 28, 47, (("BONUS_GOLD", 2),)),
    ("Oatman, Arizona", 16, 37, (("BONUS_GOLD", 1),)),
    ("Boise Basin, Idaho", 19, 20, (("BONUS_GOLD", 2),)),
    ("Butte, Montana", 28, 13, (("BONUS_GOLD", 1),)),
    ("Virginia City-Alder Gulch, Montana", 34, 19, (("BONUS_GOLD", 1),)),
    ("Republic, Washington", 20, 7, (("BONUS_GOLD", 1),)),
    ("Wenatchee, Washington", 17, 10, (("BONUS_GOLD", 1),)),
    ("Baker County-Sumpter, Oregon", 15, 13, (("BONUS_GOLD", 1),)),
    ("Ortiz district, New Mexico", 40, 39, (("BONUS_GOLD", 1),)),
    ("Dahlonega, Georgia", 77, 39, (("BONUS_GOLD", 1),)),
    ("Carolina gold belt", 82, 34, (("BONUS_GOLD", 1),))
)

# Source-grid landforms and inland waters. Lakes replace only interior land
# tiles; the accepted outer footprint is unchanged.
MOUNTAIN_RANGES = (
    ((10, 5), (10, 13), (8, 21), (8, 29)),       # Cascades
    ((13, 25), (15, 33), (17, 41)),              # Sierra Nevada
    ((34, 15), (38, 23), (39, 32), (41, 42), (41, 50)), # Rockies
    ((53, 22), (55, 26)),                        # Black Hills
    ((62, 34), (65, 37), (68, 39)),              # Ozarks
    ((83, 20), (82, 29), (79, 38), (77, 46)),   # Appalachians
    ((77, 38), (79, 41))                          # Great Smoky Mountains
)

ARID_ZONES = (
    ((11, 23), (23, 22), (31, 28), (26, 35), (17, 36), (10, 31)),
    ((8, 32), (18, 31), (22, 38), (17, 44), (10, 42), (7, 37)),
    ((17, 36), (28, 37), (29, 46), (22, 51), (16, 47)),
    ((28, 39), (43, 38), (49, 47), (46, 55), (31, 53), (26, 46))
)

INTERIOR_WATER = (
    ((64, 14), (71, 13), (74, 16), (72, 19), (67, 18), (64, 16)), # Superior
    ((71, 18), (73, 18), (74, 24), (72, 27), (70, 24)),            # Michigan
    ((74, 17), (78, 18), (79, 22), (77, 24), (74, 22)),            # Huron
    ((77, 24), (81, 24), (82, 26), (78, 27)),                      # Erie
    ((80, 21), (84, 20), (85, 23), (81, 24)),                      # Ontario
    ((24, 29), (27, 29), (27, 31), (25, 32)),                     # Great Salt Lake
    ((78, 54), (80, 54), (81, 56), (79, 57))                      # Okeechobee
)

RIVER_ROUTES = (
    ((9, 10), (8, 12), (7, 15), (5, 17)),                         # Columbia
    ((23, 18), (20, 20), (15, 20), (10, 17)),                    # Snake
    ((37, 19), (36, 25), (32, 30), (27, 32), (24, 37)),          # Colorado
    ((41, 37), (42, 43), (46, 48), (51, 53)),                    # Rio Grande
    ((51, 13), (54, 20), (59, 24), (63, 29), (68, 32)),           # Missouri
    ((65, 14), (67, 22), (68, 29), (70, 36), (71, 43), (70, 50)), # Mississippi
    ((82, 30), (79, 32), (75, 33), (72, 34)),                    # Ohio
    ((75, 38), (73, 41), (74, 44), (72, 47)),                    # Tennessee
    ((85, 23), (88, 21), (89, 20))                                # St Lawrence
)

# 1950s numbered-highway corridors. Gaps are intentionally left as missing
# route tiles to suggest damaged, abandoned stretches of the old road network.
HIGHWAY_ROUTES = (
    ("US 1", ((87, 21), (86, 25), (84, 28), (82, 32), (81, 36), (79, 41), (77, 47), (80, 57))),
    ("US 2", ((9, 4), (16, 7), (27, 8), (38, 9), (51, 11), (63, 14), (69, 17))),
    ("US 30", ((4, 30), (15, 27), (25, 29), (39, 29), (55, 28), (71, 25), (79, 27), (84, 27))),
    ("US 50", ((4, 30), (20, 29), (31, 31), (40, 29), (52, 31), (62, 32), (70, 34), (81, 35))),
    ("US 66", ((71, 25), (69, 33), (61, 39), (51, 40), (42, 41), (31, 40), (21, 40), (10, 39))),
    ("US 80", ((12, 43), (22, 41), (34, 43), (45, 46), (58, 44), (69, 47), (78, 42), (80, 41))),
    ("US 90", ((10, 39), (21, 42), (34, 46), (48, 49), (61, 51), (70, 48), (77, 47)))
)

HIGHWAY_GAPS = (
    ("US 1", 0.31, 0.35), ("US 2", 0.40, 0.44), ("US 30", 0.20, 0.23),
    ("US 50", 0.48, 0.52), ("US 66", 0.31, 0.36), ("US 66", 0.70, 0.74),
    ("US 80", 0.28, 0.32), ("US 90", 0.53, 0.57)
)

RAIL_ROUTES = (
    ((4, 30), (15, 28), (25, 29), (40, 29), (55, 28), (71, 25), (79, 27), (84, 27)),
    ((10, 39), (18, 39), (28, 40), (42, 41), (52, 40), (61, 39), (71, 35), (81, 35)),
    ((12, 43), (22, 41), (34, 43), (45, 46), (58, 44), (69, 47), (78, 42), (80, 41)),
    ((9, 4), (16, 7), (27, 8), (38, 9), (51, 11), (63, 14), (69, 17), (71, 25)),
    ((70, 48), (75, 45), (78, 42), (80, 38), (81, 35), (84, 31), (85, 27))
)

RAIL_GAPS = ((0.42, 0.45), (0.73, 0.76))

balancer = BonusBalancer()


def getDescription():
    return "TXT_KEY_MAP_SCRIPT_FTTWR_USA_DESCR"


def getGridSize(argsList):
    # CvMap expands custom map-script dimensions by four in this DLL, so
    # return quarter-sized values to produce the intended plot dimensions.
    gridSizes = {
        WorldSizeTypes.WORLDSIZE_DUEL: (8, 5),
        WorldSizeTypes.WORLDSIZE_TINY: (10, 6),
        WorldSizeTypes.WORLDSIZE_SMALL: (13, 8),
        WorldSizeTypes.WORLDSIZE_STANDARD: (17, 10),
        WorldSizeTypes.WORLDSIZE_LARGE: (22, 13),
        WorldSizeTypes.WORLDSIZE_HUGE: (26, 15)
    }
    if argsList[0] == -1:
        return []
    [worldSize] = argsList
    return gridSizes[worldSize]


def getWrapX():
    return False


def getWrapY():
    return False


def isClimateMap():
    return 0


def isSeaLevelMap():
    return 0


def isAdvancedMap():
    return 0


def _pointInPolygon(x, y, polygon):
    inside = False
    previous = len(polygon) - 1
    for current in range(len(polygon)):
        x1, y1 = polygon[current]
        x2, y2 = polygon[previous]
        if ((y1 > y) != (y2 > y)):
            crossingX = (float(x2 - x1) * (y - y1) / float(y2 - y1)) + x1
            if x < crossingX:
                inside = not inside
        previous = current
    return inside


def _inAnyPolygon(x, y, polygons):
    for polygon in polygons:
        if _pointInPolygon(x, y, polygon):
            return True
    return False


def _lineCells(startX, startY, endX, endY):
    # Return a cardinally-connected path; these cells can be used for roads
    # and river edges without diagonal gaps.
    cells = [(startX, startY)]
    x = startX
    y = startY
    if endX > x:
        stepX = 1
    else:
        stepX = -1
    if endY > y:
        stepY = 1
    else:
        stepY = -1
    while x != endX or y != endY:
        if x != endX:
            x += stepX
            cells.append((x, y))
        if y != endY:
            y += stepY
            cells.append((x, y))
    return cells


def _polylineCells(points):
    cells = []
    for index in range(len(points) - 1):
        segment = _lineCells(points[index][0], points[index][1],
                             points[index + 1][0], points[index + 1][1])
        for cell in segment:
            if not cells or cells[-1] != cell:
                cells.append(cell)
    if len(points) == 1:
        cells.append(points[0])
    return cells


def _distanceSquaredToCells(x, y, cells):
    bestDistance = 1000000
    for cellX, cellY in cells:
        distance = (x - cellX) * (x - cellX) + (y - cellY) * (y - cellY)
        if distance < bestDistance:
            bestDistance = distance
            if distance == 0:
                return 0
    return bestDistance


def _sourceForPlot(iX, iY, iWidth, iHeight):
    playableHeight = iHeight - SOUTHERN_WATER_ROWS
    northRow = iHeight - 1 - iY
    if playableHeight <= 0 or northRow >= playableHeight:
        return (-1, -1)
    sourceX = int(((iX + 0.5) * BASE_WIDTH) / iWidth)
    sourceY = int((float(northRow) * (BASE_HEIGHT - 1)) / max(1, playableHeight - 1) + 0.5)
    sourceX = min(BASE_WIDTH - 1, max(0, sourceX))
    sourceY = min(BASE_HEIGHT - 1, max(0, sourceY))
    return (sourceX, sourceY)


def _latitudeForUSA(iY, iHeight):
    if iHeight <= 1:
        return 0.5
    # Civ coordinates start in the south; map the northern US to cooler terrain.
    return 0.27 + 0.46 * float(iY) / float(iHeight - 1)


def generatePlotTypes():
    gameMap = CyMap()
    mapRand = CyGlobalContext().getGame().getMapRand()
    width = gameMap.getGridWidth()
    height = gameMap.getGridHeight()
    plotTypes = [PlotTypes.PLOT_OCEAN] * (width * height)
    mountainCells = []
    for mountainLine in MOUNTAIN_RANGES:
        mountainCells.extend(_polylineCells(mountainLine))

    for y in range(height):
        for x in range(width):
            sourceX, sourceY = _sourceForPlot(x, y, width, height)
            if sourceX < 0 or LAND_MASK[sourceY][sourceX] != "#":
                continue

            if _inAnyPolygon(sourceX, sourceY, INTERIOR_WATER):
                continue

            distanceSquared = _distanceSquaredToCells(sourceX, sourceY, mountainCells)
            roll = mapRand.get(100, "USA relief")
            if distanceSquared <= 1 and roll < 22:
                plotType = PlotTypes.PLOT_PEAK
            elif distanceSquared <= 1 and roll < 82:
                plotType = PlotTypes.PLOT_HILLS
            elif distanceSquared <= 4 and roll < 8:
                plotType = PlotTypes.PLOT_PEAK
            elif distanceSquared <= 4 and roll < 49:
                plotType = PlotTypes.PLOT_HILLS
            elif roll < 2:
                plotType = PlotTypes.PLOT_PEAK
            elif roll < 17:
                plotType = PlotTypes.PLOT_HILLS
            else:
                plotType = PlotTypes.PLOT_LAND
            plotTypes[y * width + x] = plotType

    return plotTypes


class FTTWRUSATerrainGenerator(TerrainGenerator):
    def getLatitudeAtPlot(self, iX, iY):
        latitude = _latitudeForUSA(iY, self.iHeight)
        variationHeight = self.variation.getHeight(iX, iY)
        latitude += (128 - variationHeight) / (255.0 * 7.0)
        return max(0.0, min(1.0, latitude))


def generateTerrainTypes():
    generator = FTTWRUSATerrainGenerator(
        iDesertPercent=24,
        iPlainsPercent=34,
        fSnowLatitude=0.92,
        fTundraLatitude=0.70,
        fGrassLatitude=0.12,
        fDesertBottomLatitude=0.18,
        fDesertTopLatitude=0.58
    )
    terrainTypes = generator.generateTerrain()
    gameMap = CyMap()
    gc = CyGlobalContext()
    wastelandTerrain = gc.getInfoTypeForString("TERRAIN_WASTELAND")
    width = gameMap.getGridWidth()
    height = gameMap.getGridHeight()
    if wastelandTerrain >= 0:
        for y in range(height):
            for x in range(width):
                sourceX, sourceY = _sourceForPlot(x, y, width, height)
                if sourceX < 0 or gameMap.plot(x, y).isWater():
                    continue
                if _inAnyPolygon(sourceX, sourceY, ARID_ZONES):
                    terrainTypes[y * width + x] = wastelandTerrain
    return terrainTypes


class FTTWRUSAFeatureGenerator(FeatureGenerator):
    def getLatitudeAtPlot(self, iX, iY):
        return _latitudeForUSA(iY, self.iGridH)


def _sourceToMap(sourceX, sourceY, width, height):
    playableHeight = height - SOUTHERN_WATER_ROWS
    x = int(float(sourceX) * (width - 1) / float(BASE_WIDTH - 1) + 0.5)
    rowFromNorth = int(float(sourceY) * (playableHeight - 1) / float(BASE_HEIGHT - 1) + 0.5)
    y = height - 1 - rowFromNorth
    return (x, y)


def _nearestLandPlot(gameMap, x, y, maxRadius):
    width = gameMap.getGridWidth()
    height = gameMap.getGridHeight()
    bestPlot = None
    bestDistance = 1000000
    for radius in range(maxRadius + 1):
        for dx in range(-radius, radius + 1):
            for dy in range(-radius, radius + 1):
                nx = x + dx
                ny = y + dy
                if nx < 0 or nx >= width or ny < 0 or ny >= height:
                    continue
                plot = gameMap.plot(nx, ny)
                if plot.isWater():
                    continue
                distance = dx * dx + dy * dy
                if distance < bestDistance:
                    bestPlot = plot
                    bestDistance = distance
        if bestPlot is not None and bestDistance <= radius * radius:
            return bestPlot
    return bestPlot


def _nearestNonPeakLandPlot(gameMap, x, y, maxRadius):
    width = gameMap.getGridWidth()
    height = gameMap.getGridHeight()
    bestPlot = None
    bestDistance = 1000000
    for radius in range(maxRadius + 1):
        for dx in range(-radius, radius + 1):
            for dy in range(-radius, radius + 1):
                nx = x + dx
                ny = y + dy
                if nx < 0 or nx >= width or ny < 0 or ny >= height:
                    continue
                plot = gameMap.plot(nx, ny)
                if plot.isWater() or plot.isPeak():
                    continue
                distance = dx * dx + dy * dy
                if distance < bestDistance:
                    bestPlot = plot
                    bestDistance = distance
        if bestPlot is not None and bestDistance <= radius * radius:
            return bestPlot
    return bestPlot


def _nearestUnusedLandPlot(gameMap, x, y, maxRadius, usedPlots,
                           minimumDistance=1, blockedPlots=None):
    width = gameMap.getGridWidth()
    height = gameMap.getGridHeight()
    bestPlot = None
    bestDistance = 1000000
    for radius in range(maxRadius + 1):
        for dx in range(-radius, radius + 1):
            for dy in range(-radius, radius + 1):
                nx = x + dx
                ny = y + dy
                if nx < 0 or nx >= width or ny < 0 or ny >= height:
                    continue
                plot = gameMap.plot(nx, ny)
                if plot.isWater():
                    continue
                key = (nx, ny)
                if key in usedPlots:
                    continue
                if blockedPlots is not None and key in blockedPlots:
                    continue
                tooClose = False
                if minimumDistance > 1:
                    for usedX, usedY in usedPlots.keys():
                        plotDistance = max(abs(nx - usedX), abs(ny - usedY))
                        if plotDistance < minimumDistance:
                            tooClose = True
                            break
                if tooClose:
                    continue
                distance = dx * dx + dy * dy
                if distance < bestDistance:
                    bestPlot = plot
                    bestDistance = distance
        if bestPlot is not None and bestDistance <= radius * radius:
            return bestPlot
    return bestPlot



def _enforceVaultSpacing(gameMap, gc, protectedVaultPlots):
    vaultFeature = gc.getInfoTypeForString("FEATURE_VAULT")
    urbanTerrain = gc.getInfoTypeForString("TERRAIN_URBAN_WASTELAND")
    if vaultFeature < 0:
        return

    noFeature = FeatureTypes.NO_FEATURE
    vaultPlots = []
    reservedVaultPlots = {}
    for i in range(gameMap.numPlots()):
        plot = gameMap.plotByIndex(i)
        if plot.getFeatureType() == vaultFeature:
            vaultPlots.append(plot)
            reservedVaultPlots[(plot.getX(), plot.getY())] = 1

    reservedPlots = dict(protectedVaultPlots)
    for key in reservedVaultPlots.keys():
        reservedPlots[key] = 1
    usedPlots = {}

    # Civ4 plot distance is the larger axis delta. Four therefore leaves
    # at least three intervening plots, including on diagonals.
    for plot in vaultPlots:
        if plot.getFeatureType() != vaultFeature:
            continue
        x = plot.getX()
        y = plot.getY()
        key = (x, y)
        if key in reservedPlots:
            del reservedPlots[key]

        tooClose = False
        for usedX, usedY in usedPlots.keys():
            plotDistance = max(abs(x - usedX), abs(y - usedY))
            if plotDistance < VAULT_MIN_SPACING:
                tooClose = True
                break
        if not tooClose:
            usedPlots[key] = 1
            continue

        replacement = _nearestUnusedLandPlot(
            gameMap, x, y, 6, usedPlots, VAULT_MIN_SPACING, reservedPlots)
        if replacement is None or replacement.isNone():
            plot.setFeatureType(noFeature, -1)
            continue

        replacementKey = (replacement.getX(), replacement.getY())
        plot.setFeatureType(noFeature, -1)
        if urbanTerrain >= 0:
            replacement.setTerrainType(urbanTerrain, True, True)
        replacement.setFeatureType(vaultFeature, -1)
        usedPlots[replacementKey] = 1

def _plotForSourceSite(gameMap, sourceX, sourceY):
    x, y = _sourceToMap(sourceX, sourceY, gameMap.getGridWidth(), gameMap.getGridHeight())
    return _nearestLandPlot(gameMap, x, y, 5)


def _createFacilityRuins(gameMap, gc, protectedVaultPlots):
    width = gameMap.getGridWidth()
    height = gameMap.getGridHeight()
    urbanTerrain = gc.getInfoTypeForString("TERRAIN_URBAN_WASTELAND")
    ruinsFeature = gc.getInfoTypeForString("FEATURE_RUINS")

    for siteName, sourceX, sourceY in FACILITY_SITES:
        x, y = _sourceToMap(sourceX, sourceY, width, height)
        center = _nearestNonPeakLandPlot(gameMap, x, y, 5)
        if center is None or center.isNone():
            continue

        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            plotX = center.getX() + dx
            plotY = center.getY() + dy
            if plotX < 0 or plotX >= width or plotY < 0 or plotY >= height:
                continue
            plot = gameMap.plot(plotX, plotY)
            if plot.isWater() or plot.isPeak():
                continue
            if urbanTerrain >= 0:
                plot.setTerrainType(urbanTerrain, True, True)
            if ruinsFeature >= 0:
                plot.setFeatureType(ruinsFeature, -1)
            protectedVaultPlots[(plotX, plotY)] = 1


def _placeResourcePoiCluster(gameMap, gc, mapRand, poiName, sourceX,
                             sourceY, packages, scale, placedPlots,
                             extraSearchRadius=0):
    width = gameMap.getGridWidth()
    height = gameMap.getGridHeight()
    center = _plotForSourceSite(gameMap, sourceX, sourceY)
    if center is None or center.isNone():
        return 0

    placedCount = 0
    radiusX = max(2, int(4.0 * width / float(BASE_WIDTH) + 0.5),
                  int(extraSearchRadius * width / float(BASE_WIDTH) + 0.5))
    playableHeight = height - SOUTHERN_WATER_ROWS
    radiusY = max(2, int(4.0 * playableHeight / float(BASE_HEIGHT) + 0.5),
                  int(extraSearchRadius * playableHeight /
                      float(BASE_HEIGHT) + 0.5))
    easternCapitalSites = ("Washington DC", "New York", "Boston")
    guaranteedBonuses = ("BONUS_ADVANCED_MUNITIONS", "BONUS_PRE_WAR_TECH",
                         "BONUS_FUSION_CELLS")

    for bonusType, baseCount in packages:
        bonusID = gc.getInfoTypeForString(bonusType)
        if bonusID < 0:
            continue

        scaledCount = baseCount * scale
        placeCount = int(scaledCount)
        remainder = scaledCount - placeCount
        if remainder > 0 and mapRand.get(100, "USA resource POI rounding") < int(remainder * 100):
            placeCount += 1
        if poiName in easternCapitalSites and bonusType in guaranteedBonuses:
            placeCount = max(1, placeCount)

        for resourceIndex in range(placeCount):
            candidates = []
            for dx in range(-radiusX, radiusX + 1):
                for dy in range(-radiusY, radiusY + 1):
                    if (dx * dx * radiusY * radiusY +
                            dy * dy * radiusX * radiusX >
                            radiusX * radiusX * radiusY * radiusY):
                        continue
                    plotX = center.getX() + dx
                    plotY = center.getY() + dy
                    if plotX < 0 or plotX >= width or plotY < 0 or plotY >= height:
                        continue
                    key = (plotX, plotY)
                    if key in placedPlots:
                        continue
                    plot = gameMap.plot(plotX, plotY)
                    if plot.isWater() or plot.getBonusType(-1) >= 0:
                        continue
                    if not plot.canHaveBonus(bonusID, True):
                        continue
                    candidates.append((dx * dx + dy * dy, plotX, plotY))

            if not candidates:
                break
            candidates.sort()
            distance, plotX, plotY = candidates[0]
            gameMap.plot(plotX, plotY).setBonusType(bonusID)
            placedPlots[(plotX, plotY)] = 1
            placedCount += 1

    return placedCount


def _countBonusOnMap(gameMap, bonusID):
    count = 0
    for plotIndex in range(gameMap.numPlots()):
        if gameMap.plotByIndex(plotIndex).getBonusType(-1) == bonusID:
            count += 1
    return count


def _getAlivePlayerStarts(gc):
    starts = []
    for playerID in range(gc.getMAX_CIV_PLAYERS()):
        player = gc.getPlayer(playerID)
        if not player.isAlive():
            continue
        start = player.getStartingPlot()
        if start is None or start.isNone():
            continue
        starts.append(start)
    return starts


def _placeStrategicResourceFloor(gameMap, gc, mapRand, bonusType,
                                 baseMinimum, scale, poiGroups, placedPlots,
                                 aliveStarts):
    bonusID = gc.getInfoTypeForString(bonusType)
    if bonusID < 0:
        return

    targetCount = max(len(aliveStarts), int(baseMinimum * scale + 0.5))
    if _countBonusOnMap(gameMap, bonusID) >= targetCount:
        return

    # Give eastern military, science, and city ruin sites extra turns in the
    # placement round, matching the intended west-to-east resource gradient.
    easternSites = []
    otherSites = []
    for poiName, sourceX, sourceY, packages in poiGroups:
        if sourceX >= 70:
            easternSites.append((poiName, sourceX, sourceY))
            easternSites.append((poiName, sourceX, sourceY))
        else:
            otherSites.append((poiName, sourceX, sourceY))
    placementSites = easternSites + otherSites

    # Use a wider search only for the strategic-resource top-up. The normal POI
    # pass remains compact, while the fallback can reach nearby legal ruin tiles.
    while _countBonusOnMap(gameMap, bonusID) < targetCount:
        placedThisPass = 0
        for poiName, sourceX, sourceY in placementSites:
            if _countBonusOnMap(gameMap, bonusID) >= targetCount:
                break
            placedThisPass += _placeResourcePoiCluster(
                gameMap, gc, mapRand, poiName, sourceX, sourceY,
                ((bonusType, 1),), 1.0, placedPlots, 8)
        if placedThisPass == 0:
            break


def _trimCommonStrategicResource(gameMap, gc, mapRand, bonusType,
                                 baseMaximum, scale, aliveStarts):
    bonusID = gc.getInfoTypeForString(bonusType)
    if bonusID < 0:
        return

    # Retain one nearby copy for every start that already has access to this
    # resource, then trim excess map-wide placements to the scaled target.
    protectedPlots = {}
    width = gameMap.getGridWidth()
    height = gameMap.getGridHeight()
    startSearchRadius = 5
    for start in aliveStarts:
        bestPlot = None
        bestDistance = 999999
        for dx in range(-startSearchRadius, startSearchRadius + 1):
            for dy in range(-startSearchRadius, startSearchRadius + 1):
                plotX = start.getX() + dx
                plotY = start.getY() + dy
                if plotX < 0 or plotX >= width or plotY < 0 or plotY >= height:
                    continue
                plot = gameMap.plot(plotX, plotY)
                if plot.getBonusType(-1) != bonusID:
                    continue
                distance = dx * dx + dy * dy
                if distance < bestDistance:
                    bestDistance = distance
                    bestPlot = plot
        if bestPlot is not None and not bestPlot.isNone():
            protectedPlots[(bestPlot.getX(), bestPlot.getY())] = 1

    targetCount = max(len(aliveStarts), len(protectedPlots),
                      int(baseMaximum * scale + 0.5))
    excessPlots = []
    for plotIndex in range(gameMap.numPlots()):
        plot = gameMap.plotByIndex(plotIndex)
        if plot.getBonusType(-1) != bonusID:
            continue
        key = (plot.getX(), plot.getY())
        if key not in protectedPlots:
            excessPlots.append(plot)

    while len(protectedPlots) + len(excessPlots) > targetCount:
        removeIndex = mapRand.get(len(excessPlots),
                                  "USA common strategic resource cap")
        excessPlots[removeIndex].setBonusType(BonusTypes.NO_BONUS)
        del excessPlots[removeIndex]


def _mapPolylineCells(gameMap, sourcePoints):
    mappedPoints = []
    for sourceX, sourceY in sourcePoints:
        mappedPoints.append(_sourceToMap(sourceX, sourceY,
                                         gameMap.getGridWidth(),
                                         gameMap.getGridHeight()))
    return _polylineCells(mappedPoints)


def _placeRiverSegment(gameMap, x1, y1, x2, y2):
    if x1 == x2 and y1 == y2:
        return
    if y1 == y2:
        edgeX = min(x1, x2)
        edgeY = y1
        if edgeY + 1 >= gameMap.getGridHeight():
            return
        edgePlot = gameMap.plot(edgeX, edgeY)
        northPlot = gameMap.plot(edgeX, edgeY + 1)
        if edgePlot.isWater() or northPlot.isWater():
            return
        direction = CardinalDirectionTypes.CARDINALDIRECTION_EAST
        if x2 < x1:
            direction = CardinalDirectionTypes.CARDINALDIRECTION_WEST
        edgePlot.setNOfRiver(True, direction)
    elif x1 == x2:
        edgeX = x1
        edgeY = min(y1, y2)
        if edgeX <= 0:
            return
        edgePlot = gameMap.plot(edgeX, edgeY)
        westPlot = gameMap.plot(edgeX - 1, edgeY)
        if edgePlot.isWater() or westPlot.isWater():
            return
        direction = CardinalDirectionTypes.CARDINALDIRECTION_NORTH
        if y2 < y1:
            direction = CardinalDirectionTypes.CARDINALDIRECTION_SOUTH
        edgePlot.setWOfRiver(True, direction)


def addRivers():
    gameMap = CyMap()
    for sourcePoints in RIVER_ROUTES:
        cells = _mapPolylineCells(gameMap, sourcePoints)
        for index in range(len(cells) - 1):
            _placeRiverSegment(gameMap, cells[index][0], cells[index][1],
                               cells[index + 1][0], cells[index + 1][1])


def _isWithinGap(fraction, gaps, routeName=None):
    for gap in gaps:
        if len(gap) == 3:
            if gap[0] != routeName:
                continue
            startFraction = gap[1]
            endFraction = gap[2]
        else:
            startFraction = gap[0]
            endFraction = gap[1]
        if startFraction <= fraction <= endFraction:
            return True
    return False


def _routeTileHasClearance(x, y, placedRouteCells):
    buffer = ROUTE_MIN_CENTER_DISTANCE - 1
    for dx in range(-buffer, buffer + 1):
        for dy in range(-buffer, buffer + 1):
            if (x + dx, y + dy) in placedRouteCells:
                return False
    return True


def _nearestSeparatedRoutePlot(gameMap, x, y, placedRouteCells,
                               previousPlaced, expectedStepX, expectedStepY):
    bestPlot = None
    bestScore = 1000000
    width = gameMap.getGridWidth()
    height = gameMap.getGridHeight()
    expectedX = x
    expectedY = y
    if previousPlaced is not None:
        expectedX = previousPlaced[0] + expectedStepX
        expectedY = previousPlaced[1] + expectedStepY
    for radius in range(ROUTE_MAX_LOCAL_SHIFT + 1):
        for dx in range(-radius, radius + 1):
            for dy in range(-radius, radius + 1):
                nx = x + dx
                ny = y + dy
                if nx < 0 or nx >= width or ny < 0 or ny >= height:
                    continue
                if not _routeTileHasClearance(nx, ny, placedRouteCells):
                    continue
                if previousPlaced is not None:
                    if max(abs(nx - previousPlaced[0]),
                           abs(ny - previousPlaced[1])) > 1:
                        continue
                plot = gameMap.plot(nx, ny)
                if plot.isWater():
                    continue
                distance = dx * dx + dy * dy
                continuity = ((nx - expectedX) * (nx - expectedX) +
                              (ny - expectedY) * (ny - expectedY))
                score = distance * 16 + continuity * 4
                if score < bestScore:
                    bestPlot = plot
                    bestScore = score
    return bestPlot


def _drawRoute(gameMap, routeType, sourcePoints, gaps, routeName=None,
               placedRouteCells=None):
    if routeType < 0:
        return
    if placedRouteCells is None:
        placedRouteCells = {}
    routeCells = {}
    cells = _mapPolylineCells(gameMap, sourcePoints)
    denominator = float(max(1, len(cells) - 1))
    previousOriginal = None
    previousPlaced = None
    for index in range(len(cells)):
        fraction = float(index) / denominator
        if _isWithinGap(fraction, gaps, routeName):
            previousOriginal = None
            previousPlaced = None
            continue
        x, y = cells[index]
        if x < 0 or x >= gameMap.getGridWidth() or y < 0 or y >= gameMap.getGridHeight():
            previousOriginal = None
            previousPlaced = None
            continue
        plot = gameMap.plot(x, y)
        stepX = 0
        stepY = 0
        if previousOriginal is not None:
            stepX = x - previousOriginal[0]
            stepY = y - previousOriginal[1]
        needsShift = (plot.isWater() or
                      not _routeTileHasClearance(x, y, placedRouteCells))
        if previousPlaced is not None:
            if max(abs(x - previousPlaced[0]),
                   abs(y - previousPlaced[1])) > 1:
                needsShift = True
        if needsShift:
            plot = _nearestSeparatedRoutePlot(gameMap, x, y,
                                              placedRouteCells,
                                              previousPlaced, stepX, stepY)
        if plot is None:
            previousOriginal = None
            previousPlaced = None
            continue
        plot.setRouteType(routeType)
        placed = (plot.getX(), plot.getY())
        routeCells[placed] = 1
        previousOriginal = (x, y)
        previousPlaced = placed
    for placed in routeCells.keys():
        placedRouteCells[placed] = 1


def addRoutes():
    gameMap = CyMap()
    gc = CyGlobalContext()
    highway = gc.getInfoTypeForString("ROUTE_HIGHWAY")
    railroad = gc.getInfoTypeForString("ROUTE_RAILROAD")
    placedRouteCells = {}
    for routeName, sourcePoints in HIGHWAY_ROUTES:
        _drawRoute(gameMap, highway, sourcePoints, HIGHWAY_GAPS, routeName,
                   placedRouteCells)
    for sourcePoints in RAIL_ROUTES:
        _drawRoute(gameMap, railroad, sourcePoints, RAIL_GAPS, None,
                   placedRouteCells)


def _radialFalloutChance(distanceSquared):
    if distanceSquared == 0:
        return 100
    if distanceSquared <= 2:
        return 90
    if distanceSquared <= 5:
        return 62
    if distanceSquared <= 10:
        return 36
    if distanceSquared <= 16:
        return 16
    return 0


def _falloutChance(dx, dy, windX, windY):
    chance = _radialFalloutChance(dx * dx + dy * dy)
    projection = dx * windX + dy * windY
    crosswind = abs(dx * windY - dy * windX)
    if projection > 0 and projection <= 12 and crosswind <= 2 + projection / 3:
        downwindChance = max(8, 54 - projection * 4)
        chance = max(chance, downwindChance)
    return chance


def _windForBomb(sourceX, sourceY):
    # The arrows in the supplied reference vary by region. These broad
    # prevailing-wind bands retain the large-scale direction without implying
    # that a tile grid can preserve the image's exact plume geometry.
    if sourceY < 14:
        return (1, -1)
    if sourceX < 18:
        return (1, 0)
    if sourceY > 43:
        return (1, -1)
    if sourceX > 76 and sourceY > 24:
        return (0, -1)
    return (1, 0)


def addFeatures():
    gameMap = CyMap()
    gc = CyGlobalContext()
    mapRand = gc.getGame().getMapRand()
    featureGen = FTTWRUSAFeatureGenerator()
    featureGen.addFeatures()

    vaultFeature = gc.getInfoTypeForString("FEATURE_VAULT")
    falloutFeature = gc.getInfoTypeForString("FEATURE_FALLOUT")
    ruinsFeature = gc.getInfoTypeForString("FEATURE_RUINS")
    wastelandTerrain = gc.getInfoTypeForString("TERRAIN_WASTELAND")
    urbanTerrain = gc.getInfoTypeForString("TERRAIN_URBAN_WASTELAND")
    noFeature = FeatureTypes.NO_FEATURE

    # Remove random Vault and Fallout placements so the designed sites remain
    # reproducible and the reference map controls their distribution.
    for i in range(gameMap.numPlots()):
        plot = gameMap.plotByIndex(i)
        feature = plot.getFeatureType()
        if feature == vaultFeature or feature == falloutFeature:
            plot.setFeatureType(noFeature, -1)

    bombPlots = []
    usedBombPlots = {}
    for sourceX, sourceY in BOMB_SITES:
        x, y = _sourceToMap(sourceX, sourceY, gameMap.getGridWidth(),
                            gameMap.getGridHeight())
        plot = _nearestUnusedLandPlot(gameMap, x, y, 5, usedBombPlots)
        if plot is None or plot.isNone():
            continue
        usedBombPlots[(plot.getX(), plot.getY())] = 1
        windX, windY = _windForBomb(sourceX, sourceY)
        key = (plot.getX(), plot.getY(), windX, windY)
        if key not in bombPlots:
            bombPlots.append(key)

    mapWidth = gameMap.getGridWidth()
    mapHeight = gameMap.getGridHeight()
    playableHeight = mapHeight - SOUTHERN_WATER_ROWS
    sourceScaleX = float(BASE_WIDTH - 1) / max(1, mapWidth - 1)
    sourceScaleY = float(BASE_HEIGHT - 1) / max(1, playableHeight - 1)
    for y in range(mapHeight):
        for x in range(mapWidth):
            plot = gameMap.plot(x, y)
            if plot.isWater() or plot.getFeatureType() == vaultFeature:
                continue

            chance = 0
            for bombX, bombY, windX, windY in bombPlots:
                dx = (x - bombX) * sourceScaleX
                dy = (y - bombY) * sourceScaleY
                chance = max(chance, _falloutChance(dx, dy, windX, windY))
            if chance <= 0 or mapRand.get(100, "USA fallout spread") >= chance:
                continue

            # The blast footprint sterilizes soil to wasteland before Fallout
            # is placed; Vault sites retain their special feature.
            plot.setTerrainType(wastelandTerrain, True, True)
            plot.setFeatureType(falloutFeature, -1)

    # Recreate the largest pre-war urban centers as compact ruin districts.
    # This pass follows fallout so city ruins remain legible where the two
    # reference layers overlap; Vault sites are restored last below.
    protectedVaultPlots = {}
    for cityName, sourceX, sourceY, radius in CITY_SITES:
        cityPlot = _plotForSourceSite(gameMap, sourceX, sourceY)
        if cityPlot is None or cityPlot.isNone():
            continue
        cityKey = (cityPlot.getX(), cityPlot.getY())
        if cityKey in protectedVaultPlots:
            cityPlot = _nearestUnusedLandPlot(gameMap, cityPlot.getX(),
                                              cityPlot.getY(), 4,
                                              protectedVaultPlots)
            if cityPlot is None:
                continue
            cityKey = (cityPlot.getX(), cityPlot.getY())
        protectedVaultPlots[cityKey] = 1
        for dx in range(-radius, radius + 1):
            for dy in range(-radius, radius + 1):
                if dx * dx + dy * dy > radius * radius:
                    continue
                x = cityPlot.getX() + dx
                y = cityPlot.getY() + dy
                if x < 0 or x >= mapWidth or y < 0 or y >= mapHeight:
                    continue
                plot = gameMap.plot(x, y)
                if plot.isWater():
                    continue
                if urbanTerrain >= 0:
                    plot.setTerrainType(urbanTerrain, True, True)
                if dx == 0 and dy == 0:
                    plot.setFeatureType(ruinsFeature, -1)
                elif mapRand.get(100, "USA city ruins") < 48:
                    plot.setFeatureType(ruinsFeature, -1)
                else:
                    plot.setFeatureType(noFeature, -1)

    # Military bases and research campuses are compact existing-art ruin sites.
    # Their flat urban plots make the strategic resources in these clusters legal.
    _createFacilityRuins(gameMap, gc, protectedVaultPlots)

    # Every mapped Vault marker gets a distinct land tile. Dense clusters are
    # shifted only to the closest unused nearby land tile at this map scale.
    usedVaultPlots = {}
    for sourceX, sourceY in VAULT_SITES:
        x, y = _sourceToMap(sourceX, sourceY, mapWidth, mapHeight)
        plot = _nearestUnusedLandPlot(gameMap, x, y, 6, usedVaultPlots,
                                      VAULT_MIN_SPACING, protectedVaultPlots)
        if plot is None or plot.isNone():
            continue
        key = (plot.getX(), plot.getY())
        usedVaultPlots[key] = 1
        if urbanTerrain >= 0:
            plot.setTerrainType(urbanTerrain, True, True)
        plot.setFeatureType(vaultFeature, -1)

    # Check the actual feature layer too, so every Vault obeys the spacing rule.
    _enforceVaultSpacing(gameMap, gc, protectedVaultPlots)

    # Highway and rail routes are scripted layers; Civ's default route pass
    # does not invoke this callback's route definitions automatically.
    addRoutes()


def findStartingPlot(argsList):
    [playerID] = argsList
    gc = CyGlobalContext()
    gameMap = CyMap()
    biggestArea = gameMap.findBiggestArea(False)
    if biggestArea is None or biggestArea.isNone():
        return CvMapGeneratorUtil.findStartingPlot(playerID)

    minimumRange = max(8, gc.getPlayer(playerID).startingPlotRange())
    sourceXLimit = min(WESTERN_START_MAX_X, BASE_WIDTH - 1)
    rangeSteps = (minimumRange, max(4, minimumRange // 2), 3, 0)

    for requiredRange in rangeSteps:
        def isValid(playerID, x, y, minimumDistance=requiredRange):
            plot = gameMap.plot(x, y)
            if plot.isWater() or plot.getArea() != biggestArea.getID():
                return False
            sourceX, sourceY = _sourceForPlot(x, y, gameMap.getGridWidth(),
                                               gameMap.getGridHeight())
            if sourceX < 0 or sourceX > sourceXLimit:
                return False
            for otherID in range(gc.getMAX_CIV_PLAYERS()):
                if otherID == playerID:
                    continue
                otherPlayer = gc.getPlayer(otherID)
                if not otherPlayer.isAlive():
                    continue
                otherStart = otherPlayer.getStartingPlot()
                if otherStart is None or otherStart.isNone():
                    continue
                distance = max(abs(x - otherStart.getX()),
                               abs(y - otherStart.getY()))
                if distance < minimumDistance:
                    return False
            return True

        plotIndex = CvMapGeneratorUtil.findStartingPlot(playerID, isValid)
        if plotIndex >= 0:
            return plotIndex

    return -1


def normalizeAddExtras():
    balancer.normalizeAddExtras()
    CyPythonMgr().allowDefaultImpl()

    gameMap = CyMap()
    gc = CyGlobalContext()
    mapRand = gc.getGame().getMapRand()
    scale = max(0.35, min(1.0, float(gameMap.numPlots()) /
                          float(BASE_WIDTH * BASE_HEIGHT)))
    placedPlots = {}

    # Strategic sites are placed first so broad urban/food clusters cannot
    # consume their scarce ruins-compatible tiles.
    poiGroups = FACILITY_RESOURCE_POIS + URBAN_RESOURCE_POIS
    for poiName, sourceX, sourceY, packages in poiGroups:
        _placeResourcePoiCluster(gameMap, gc, mapRand, poiName, sourceX,
                                 sourceY, packages, scale, placedPlots)

    # Gold districts are geographically spread and Gold is hills-only, so use
    # a wider local search to find legal plots around each historical region.
    for poiName, sourceX, sourceY, packages in GOLD_RESOURCE_POIS:
        _placeResourcePoiCluster(gameMap, gc, mapRand, poiName, sourceX,
                                 sourceY, packages, scale, placedPlots, 8)

    for poiName, sourceX, sourceY, packages in FOOD_RESOURCE_POIS:
        _placeResourcePoiCluster(gameMap, gc, mapRand, poiName, sourceX,
                                 sourceY, packages, scale, placedPlots)

    aliveStarts = _getAlivePlayerStarts(gc)
    _placeStrategicResourceFloor(gameMap, gc, mapRand,
                                 "BONUS_ADVANCED_MUNITIONS", 42, scale,
                                 FACILITY_RESOURCE_POIS + URBAN_RESOURCE_POIS,
                                 placedPlots, aliveStarts)
    _placeStrategicResourceFloor(gameMap, gc, mapRand,
                                 "BONUS_FUSION_CELLS", 48, scale,
                                 FACILITY_RESOURCE_POIS + URBAN_RESOURCE_POIS,
                                 placedPlots, aliveStarts)
    _placeStrategicResourceFloor(gameMap, gc, mapRand,
                                 "BONUS_GOLD", 30, scale,
                                 GOLD_RESOURCE_POIS, placedPlots, aliveStarts)

    # Coal and Uranium remain available for production, but their default map
    # abundance no longer crowds out the late-game strategic resources.
    _trimCommonStrategicResource(gameMap, gc, mapRand,
                                 "BONUS_COAL", 24, scale, aliveStarts)
    _trimCommonStrategicResource(gameMap, gc, mapRand,
                                 "BONUS_URANIUM", 16, scale, aliveStarts)
