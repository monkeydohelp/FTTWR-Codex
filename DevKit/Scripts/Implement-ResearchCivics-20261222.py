from pathlib import Path
import re, sys

ROOT = Path.cwd()
ENC = "utf-8"

def read(path):
    with (ROOT / path).open("r", encoding=ENC, newline="") as f:
        return f.read()

def write(path, value):
    with (ROOT / path).open("w", encoding=ENC, newline="") as f:
        f.write(value)

def blocks(text, tag):
    start_tag = "<" + tag + ">"
    end_tag = "</" + tag + ">"
    pos = 0
    while True:
        start = text.find(start_tag, pos)
        if start < 0:
            break
        end = text.find(end_tag, start)
        if end < 0:
            raise RuntimeError("unclosed " + tag)
        end += len(end_tag)
        yield start, end, text[start:end]
        pos = end

def find_record(text, tag, type_id):
    for start, end, block in blocks(text, tag):
        if re.search(r"<Type>\s*" + re.escape(type_id) + r"\s*</Type>", block):
            return start, end, block
    raise RuntimeError("record not found: " + tag + " " + type_id)

SCHEMA_PATHS = {
    "CivicInfo": "Assets/XML/GameInfo/CIV4GameInfoSchema.xml",
    "BuildingInfo": "Assets/XML/Buildings/CIV4BuildingsSchema.xml",
    "BuildingClassInfo": "Assets/XML/Buildings/CIV4BuildingsSchema.xml",
    "UnitInfo": "Assets/XML/Units/CIV4UnitSchema.xml",
    "UnitClassInfo": "Assets/XML/Units/CIV4UnitSchema.xml",
    "BuildInfo": "Assets/XML/Units/CIV4UnitSchema.xml",
    "ImprovementInfo": "Assets/XML/Terrain/CIV4TerrainSchema.xml",
    "MissionInfo": "Assets/XML/Units/CIV4UnitSchema.xml",
}

def schema_order(record_tag):
    path = SCHEMA_PATHS.get(record_tag)
    if path is None:
        raise RuntimeError("no schema configured for " + record_tag)
    schema = read(path)
    match = re.search(r'<ElementType name="' + re.escape(record_tag) +
                      r'" content="eltOnly">(.*?)</ElementType>', schema, re.S)
    if not match:
        raise RuntimeError("schema record missing: " + record_tag)
    return re.findall(r'<element type="([^"]+)"', match.group(1))

def child_spans(block, root_tag):
    """Return direct child line spans and names, ignoring nested same-name fields."""
    lines = block.splitlines(keepends=True)
    root_index = None
    root_indent = None
    for index, line in enumerate(lines):
        match = re.match(r'^([ \t]*)<' + re.escape(root_tag) + r'>\s*$', line.rstrip("\r\n"))
        if match:
            root_index = index
            root_indent = match.group(1)
            break
    if root_index is None:
        raise RuntimeError("record root missing: " + root_tag)
    direct_indent = None
    for line in lines[root_index + 1:]:
        match = re.match(r'^([ \t]*)<([A-Za-z0-9_]+)(?:\s[^>]*)?>', line.rstrip("\r\n"))
        if match and len(match.group(1)) > len(root_indent):
            direct_indent = match.group(1)
            break
    if direct_indent is None:
        raise RuntimeError("direct children missing: " + root_tag)
    out = []
    offsets = []
    offset = 0
    for line in lines:
        offsets.append(offset)
        offset += len(line)
    index = root_index + 1
    while index < len(lines):
        line = lines[index]
        content = line.rstrip("\r\n")
        match = re.match(r'^([ \t]*)<([A-Za-z0-9_]+)(?:\s[^>]*)?>', content)
        if not match or match.group(1) != direct_indent:
            index += 1
            continue
        name = match.group(2)
        if content.rstrip().endswith("/>") or re.search(r'</' + re.escape(name) + r'\s*>', content[match.end():]):
            out.append((offsets[index], offsets[index] + len(line), name))
            index += 1
            continue
        closing = None
        for end_index in range(index + 1, len(lines)):
            end_line = lines[end_index].rstrip("\r\n")
            end_match = re.match(r'^([ \t]*)</' + re.escape(name) + r'\s*>\s*$', end_line)
            if end_match and end_match.group(1) == direct_indent:
                closing = end_index
                break
        if closing is None:
            raise RuntimeError("direct child close missing: " + root_tag + "/" + name)
        out.append((offsets[index], offsets[closing] + len(lines[closing]), name))
        index = closing + 1
    return out

def set_child(block, root_tag, tag, inner):
    spans = child_spans(block, root_tag)
    nl = "\r\n" if "\r\n" in block else "\n"
    value = inner.replace("\n", nl)
    for start, end, name in spans:
        if name == tag:
            indent = re.match(r'[ \t]*', block[start:end]).group(0)
            original = block[start:end]
            suffix = "\r\n" if original.endswith("\r\n") else "\n" if original.endswith("\n") else ""
            if value == "":
                snippet = indent + "<" + tag + " />"
            elif "\n" in value:
                snippet = (indent + "<" + tag + ">" + nl + value + nl +
                           indent + "</" + tag + ">")
            else:
                snippet = indent + "<" + tag + ">" + value + "</" + tag + ">"
            snippet += suffix
            return block[:start] + snippet + block[end:]
    order = schema_order(root_tag)
    if tag not in order:
        raise RuntimeError("child absent from schema: " + root_tag + "/" + tag)
    target_index = order.index(tag)
    insertion = len(block)
    for start, _, name in spans:
        if name in order and order.index(name) > target_index:
            insertion = start
            break
    if insertion == len(block):
        closing = re.search(r'(?m)^([ \t]*)</' + re.escape(root_tag) + r'>', block)
        if not closing:
            raise RuntimeError("record close missing: " + root_tag)
        insertion = closing.start()
    if spans:
        child_indent = re.match(r'[ \t]*', block[spans[0][0]:spans[0][1]]).group(0)
    else:
        indent_match = re.search(r'(?m)^([ \t]*)<' + re.escape(root_tag) + r'>', block)
        child_indent = indent_match.group(1) + "\t"
    if value == "":
        snippet = child_indent + "<" + tag + " />" + nl
    elif "\n" in value:
        snippet = (child_indent + "<" + tag + ">" + nl + value + nl +
                   child_indent + "</" + tag + ">" + nl)
    else:
        snippet = child_indent + "<" + tag + ">" + value + "</" + tag + ">" + nl
    return block[:insertion] + snippet + block[insertion:]

def set_simple(block, tag, value):
    raise RuntimeError("set_simple is obsolete; pass the parent record tag")

def replace_record(path, tag, type_id, transform):
    text = read(path)
    start, end, block = find_record(text, tag, type_id)
    new_block = transform(block)
    write(path, text[:start] + new_block + text[end:])

def append_records(path, tag, templates, records):
    text = read(path)
    for template_id, new_id, transform in records:
        _, _, block = find_record(text, tag, template_id)
        if re.search(r"<Type>\s*" + re.escape(new_id) + r"\s*</Type>", text):
            raise RuntimeError("duplicate type before adding: " + new_id)
        block = transform(block)
        close = "</" + tag + "s>"
        idx = text.rfind(close)
        if idx < 0:
            raise RuntimeError("root close missing for " + path)
        if "\r\n" in text:
            nl = "\r\n"
        else:
            nl = "\n"
        text = text[:idx] + block + nl + "\t" + close + text[idx+len(close):]
    write(path, text)

def simple_list(tag, itemtag, entries, indent="\t\t\t\t"):
    if not entries:
        return ""
    lines = []
    for entry in entries:
        lines.append(indent + "<" + itemtag + ">")
        for key, val in entry:
            lines.append(indent + "\t<" + key + ">" + str(val) + "</" + key + ">")
        lines.append(indent + "</" + itemtag + ">")
    return "\n".join(lines)

def specialist_counts(items):
    return simple_list("SpecialistCounts", "SpecialistCount",
        [[("SpecialistType", t), ("iSpecialistCount", n)] for t,n in items])

def local_commerce(items):
    # items: specialist -> (gold, research, culture, espionage)
    chunks=[]
    for specialist, vals in items:
        chunks.append("\t\t\t\t<LocalSpecialistCommerceChange>")
        chunks.append("\t\t\t\t\t<SpecialistType>"+specialist+"</SpecialistType>")
        chunks.append("\t\t\t\t\t<CommerceChanges>")
        for v in vals:
            chunks.append("\t\t\t\t\t\t<iCommerce>"+str(v)+"</iCommerce>")
        chunks.append("\t\t\t\t\t</CommerceChanges>")
        chunks.append("\t\t\t\t</LocalSpecialistCommerceChange>")
    return "\n".join(chunks)

def local_value(itemtag, valtag, items):
    chunks=[]
    for specialist, val in items:
        chunks.append("\t\t\t\t<"+itemtag+">")
        chunks.append("\t\t\t\t\t<SpecialistType>"+specialist+"</SpecialistType>")
        chunks.append("\t\t\t\t\t<"+valtag+">"+str(val)+"</"+valtag+">")
        chunks.append("\t\t\t\t</"+itemtag+">")
    return "\n".join(chunks)

def unit_or_civic_commerce(items, itemtag="SpecialistCommerceChange"):
    chunks=[]
    for specialist, vals in items:
        chunks.append("\t\t\t\t<"+itemtag+">")
        chunks.append("\t\t\t\t\t<SpecialistType>"+specialist+"</SpecialistType>")
        chunks.append("\t\t\t\t\t<CommerceChanges>")
        for v in vals:
            chunks.append("\t\t\t\t\t\t<iCommerceChange>"+str(v)+"</iCommerceChange>")
        chunks.append("\t\t\t\t\t</CommerceChanges>")
        chunks.append("\t\t\t\t</"+itemtag+">")
    return "\n".join(chunks)

def yield_changes(items):
    chunks=[]
    for specialist, vals in items:
        chunks.append("\t\t\t\t<SpecialistYieldChange>")
        chunks.append("\t\t\t\t\t<SpecialistType>"+specialist+"</SpecialistType>")
        chunks.append("\t\t\t\t\t<YieldChanges>")
        for v in vals:
            chunks.append("\t\t\t\t\t\t<iYieldChange>"+str(v)+"</iYieldChange>")
        chunks.append("\t\t\t\t\t</YieldChanges>")
        chunks.append("\t\t\t\t</SpecialistYieldChange>")
    return "\n".join(chunks)

def specialist_scalar_changes(itemtag, valtag, items):
    chunks=[]
    for specialist, val in items:
        chunks.append("\t\t\t\t<"+itemtag+">")
        chunks.append("\t\t\t\t\t<SpecialistType>"+specialist+"</SpecialistType>")
        chunks.append("\t\t\t\t\t<"+valtag+">"+str(val)+"</"+valtag+">")
        chunks.append("\t\t\t\t</"+itemtag+">")
    return "\n".join(chunks)

def civic_set(type_id, changes):
    path="Assets/XML/GameInfo/CIV4CivicInfos.xml"
    def transform(block):
        for tag, value in changes.items():
            block=set_child(block, "CivicInfo", tag, value)
        return block
    replace_record(path, "CivicInfo", type_id, transform)

# Civic-wide specialist and commerce changes.
civic_set("CIVIC_SCAVENGING", {
    "Civilopedia": "TXT_KEY_CIVIC_SCAVENGING_PEDIA",
    "Strategy": "TXT_KEY_CIVIC_SCAVENGING_STRATEGY",
    "SpecialistCommerceChanges": unit_or_civic_commerce([
        ("SPECIALIST_SCAVENGER", (0,4,0,0)),
        ("SPECIALIST_MERCHANT", (-2,2,0,0)),
    ]),
})
civic_set("CIVIC_HUMAN_TESTING", {
    "Civilopedia": "TXT_KEY_CIVIC_HUMAN_TESTING_PEDIA",
    "Strategy": "TXT_KEY_CIVIC_HUMAN_TESTING_STRATEGY",
    "bAllowsSlavery": "0",
})
civic_set("CIVIC_SCIENTIFIC_STUDY", {
    "Civilopedia": "TXT_KEY_CIVIC_SCIENTIFIC_STUDY_PEDIA",
    "Strategy": "TXT_KEY_CIVIC_SCIENTIFIC_STUDY_STRATEGY",
    "iGreatPeopleRateModifier": "30",
    "iNumCitiesMaintenanceModifier": "30",
    "iCorporationMaintenanceModifier": "25",
    "iWarWearinessModifier": "50",
    "CommerceModifiers": "\n\t\t\t\t<iCommerce>0</iCommerce>\n\t\t\t\t<iCommerce>20</iCommerce>\n\t\t\t\t<iCommerce>0</iCommerce>\n\t\t\t",
    "SpecialistCommerceChanges": unit_or_civic_commerce([
        ("SPECIALIST_SCIENTIST", (0,10,0,0)),
        ("SPECIALIST_GREAT_SCIENTIST", (0,20,0,0)),
        ("SPECIALIST_DOCTOR", (0,4,0,0)),
    ]),
    "SpecialistYieldChanges": yield_changes([
        ("SPECIALIST_SCIENTIST", (0,0,-2)),
        ("SPECIALIST_GREAT_SCIENTIST", (0,0,0)),
        ("SPECIALIST_ENGINEER", (0,2,0)),
    ]),
    "SpecialistHealthChanges": specialist_scalar_changes(
        "SpecialistHealthChange", "iSpecialistHealthChange",
        [("SPECIALIST_DOCTOR", 2)]),
})
civic_set("CIVIC_MILITARY_SCIENCE", {
    "Civilopedia": "TXT_KEY_CIVIC_MILITARY_SCIENCE_PEDIA",
    "Strategy": "TXT_KEY_CIVIC_MILITARY_SCIENCE_STRATEGY",
    "iCorporationMaintenanceModifier": "0",
    "iExtraHealth": "0",
    "iExtraHappiness": "0",
    "iBaseFreeUnits": "0",
    "iBaseFreeMilitaryUnits": "0",
    "iFreeUnitsPopulationPercent": "0",
    "iFreeMilitaryUnitsPopulationPercent": "0",
    "iGoldPerMilitaryUnit": "0",
    "iHappyPerMilitaryUnit": "0",
    "bMilitaryFoodProduction": "0",
    "iMaxConscript": "0",
    "iExpInBorderModifier": "0",
    "iLargestCityHappiness": "0",
    "iWarWearinessModifier": "0",
    "CommerceModifiers": "\n\t\t\t\t<iCommerce>-50</iCommerce>\n\t\t\t\t<iCommerce>-30</iCommerce>\n\t\t\t\t<iCommerce>25</iCommerce>\n\t\t\t",
    "YieldModifiers": "\n\t\t\t\t<iYield>0</iYield>\n\t\t\t\t<iYield>-25</iYield>\n\t\t\t\t<iYield>0</iYield>\n\t\t\t",
    "SpecialistCommerceChanges": unit_or_civic_commerce([
        ("SPECIALIST_PROTECTOR", (0,2,0,0)),
        ("SPECIALIST_MILITARY_TRAINER", (0,2,0,0)),
    ]),
})
civic_set("CIVIC_COMPUTER_SIMULATION", {
    "Civilopedia": "TXT_KEY_CIVIC_COMPUTER_SIMULATION_PEDIA",
    "Strategy": "TXT_KEY_CIVIC_COMPUTER_SIMULATION_STRATEGY",
    "iWorkerSpeedModifier": "0",
    "CommerceModifiers": "\n\t\t\t\t<iCommerce>-15</iCommerce>\n\t\t\t\t<iCommerce>20</iCommerce>\n\t\t\t\t<iCommerce>0</iCommerce>\n\t\t\t",
    "UnitRaceProductionModifiers": "\n\t\t\t\t<UnitRaceProductionModifier>\n\t\t\t\t\t<RaceType>RACE_ROBOT</RaceType>\n\t\t\t\t\t<iProductionModifier>20</iProductionModifier>\n\t\t\t\t</UnitRaceProductionModifier>\n\t\t\t",
    "SpecialistCommerceChanges": unit_or_civic_commerce([
        ("SPECIALIST_GREAT_SCIENTIST", (0,10,0,0)),
        ("SPECIALIST_GREAT_ENGINEER", (0,10,0,0)),
        ("SPECIALIST_ROBOT", (-8,10,0,0)),
    ]),
    "SpecialistYieldChanges": yield_changes([
        ("SPECIALIST_GREAT_SCIENTIST", (0,0,0)),
        ("SPECIALIST_GREAT_ENGINEER", (0,2,0)),
    ]),
})

# New buildings use the schema-complete Book Repository record as a template,
# with generic template yields/bonuses removed and only approved effects applied.
BUILDING_PATH="Assets/XML/Buildings/CIV4BuildingInfos.xml"

def build_info(new_type, civic, tech, cost, *, yield_changes=(0,0,0),
               commerce_changes=(0,0,0,0), commerce_mods=(0,0,0,0),
               yield_mods=(0,0,0), health=0, happiness=0, resources="",
               specialists=(), local_c=(), local_h=(), local_hap=(),
               gp_class="NONE", gp_rate=0, needed=()):
    def transform(block):
        rep={
            "BuildingClass":"BUILDINGCLASS_"+new_type.removeprefix("BUILDING_"),
            "Type":new_type,
            "Description":"TXT_KEY_"+new_type,
            "Civilopedia":"TXT_KEY_"+new_type+"_PEDIA",
            "Strategy":"TXT_KEY_"+new_type+"_STRATEGY",
            "Advisor":"ADVISOR_SCIENCE",
            "PrereqTech":tech,
            "PrereqAndCivics":"\n\t\t\t\t<Civic>"+civic+"</Civic>\n\t\t\t",
            "PrereqOrCivics":"",
            "PrereqVicinityBonuses":"",
            "bPrereqNoVault":"0",
            "iCost":str(cost),
            "iAdvancedStartCost":"-1",
            "ResourceCapacityOutputs":resources,
            "iHealth":str(health),
            "iHappiness":str(happiness),
            "GreatPeopleUnitClass":gp_class,
            "iGreatPeopleRateChange":str(gp_rate),
            "YieldChanges":"\n"+"\n".join("\t\t\t\t<iYield>"+str(v)+"</iYield>" for v in yield_changes)+"\n\t\t\t",
            "CommerceChanges":"\n"+"\n".join("\t\t\t\t<iCommerce>"+str(v)+"</iCommerce>" for v in commerce_changes)+"\n\t\t\t",
            "CommerceModifiers":"\n"+"\n".join("\t\t\t\t<iCommerce>"+str(v)+"</iCommerce>" for v in commerce_mods)+"\n\t\t\t",
            "YieldModifiers":"\n"+"\n".join("\t\t\t\t<iYield>"+str(v)+"</iYield>" for v in yield_mods)+"\n\t\t\t",
            "SpecialistCounts":specialist_counts(specialists),
            "BonusProductionModifiers":"",
            "UnitCombatFreeExperiences":"",
            "DomainFreeExperiences":"",
            "DomainProductionModifiers":"",
            "BuildingHappinessChanges":"",
            "BuildingClassNeededs":simple_list("BuildingClassNeededs","BuildingClassNeeded",
                [[("BuildingClassType",t),("bNeededInCity",1)] for t in needed]),
            "LocalSpecialistCommerceChanges":local_commerce(local_c),
            "LocalSpecialistHealthChanges":local_value("LocalSpecialistHealthChange","iLocalSpecialistHealthChange",local_h),
            "LocalSpecialistHappinessChanges":local_value("LocalSpecialistHappinessChange","iLocalSpecialistHappinessChange",local_hap),
            "SpecialistCommerceChanges":"",
            "SpecialistYieldChanges":"",
            "SpecialistYieldModifiers":"",
            "BonusYieldModifiers":"",
            "ImprovementFreeSpecialists":"",
            "FreeBonus":"NONE",
            "iNumFreeBonuses":"0",
            "FreeBonusGrants":"",
        }
        for tag,val in rep.items():
            block=set_child(block,"BuildingInfo",tag,val)
        return block
    return ("BUILDING_BOOK_REPOSITORY",new_type,transform)

building_defs=[
    build_info("BUILDING_SIFTERS_YARD","CIVIC_SCAVENGING","TECH_SCAVENGING",500,
        yield_changes=(0,0,2),
        resources="BONUS_SCRAP_METAL:YIELD_COMMERCE:1;BONUS_JUNK:YIELD_COMMERCE:1;BONUS_BUILDING_MATERIALS:YIELD_COMMERCE:2;BONUS_PRE_WAR_GOODS:YIELD_COMMERCE:3",
        specialists=(("SPECIALIST_ENGINEER",2),("SPECIALIST_SCIENTIST",2),("SPECIALIST_SCAVENGER",10))),
    build_info("BUILDING_OLD_WORLD_CURIOS","CIVIC_SCAVENGING","TECH_FIDDLING",700,
        yield_changes=(0,0,10),
        resources="BONUS_BOOKS:YIELD_COMMERCE:2;BONUS_PRE_WAR_GOODS:YIELD_COMMERCE:2;BONUS_PRE_WAR_TECH:YIELD_COMMERCE:5;BONUS_FUSION_CELLS:YIELD_COMMERCE:3;BONUS_ADVANCED_MUNITIONS:YIELD_COMMERCE:3",
        specialists=(("SPECIALIST_MERCHANT",3),("SPECIALIST_SCIENTIST",3),("SPECIALIST_SCAVENGER",3))),
    build_info("BUILDING_TESTING_FACILITY","CIVIC_HUMAN_TESTING","NONE",10000,
        commerce_changes=(0,4,0,0), health=-2, happiness=-2,
        specialists=(("SPECIALIST_SCIENTIST",5),("SPECIALIST_DOCTOR",5)),
        local_c=(("SPECIALIST_SCIENTIST",(0,2,0,0)),),
        local_h=(("SPECIALIST_DOCTOR",2),)),
    build_info("BUILDING_WASTELAND_RESEARCH_DIRECTORATE","CIVIC_SCIENTIFIC_STUDY","TECH_BOOK_GATHERING",4000,
        commerce_mods=(0,10,0,0),
        resources="BONUS_BOOKS:COMMERCE_RESEARCH:5;BONUS_PRE_WAR_TECH:COMMERCE_RESEARCH:5;BONUS_FUSION_CELLS:COMMERCE_RESEARCH:5",
        specialists=(("SPECIALIST_SCIENTIST",20),)),
    build_info("BUILDING_POST_WAR_APPLICATIONS_INSTITUTE","CIVIC_SCIENTIFIC_STUDY","TECH_RADIO",5000,
        commerce_mods=(0,10,0,0), yield_mods=(0,10,0),
        resources="BONUS_BUILDING_MATERIALS:YIELD_PRODUCTION:5;BONUS_PRE_WAR_TECH:COMMERCE_RESEARCH:5;BONUS_FUSION_CELLS:COMMERCE_RESEARCH:5",
        specialists=(("SPECIALIST_ENGINEER",15),("SPECIALIST_DOCTOR",5))),
build_info("BUILDING_AFTER_ACTION_ANALYSIS_BUREAU","CIVIC_MILITARY_SCIENCE","TECH_ADV_MILITARY_TRAINING",5000,
        resources="BONUS_RECRUITS_ADVANCED:UNIT_EXPERIENCE:5;BONUS_RECRUITS_VETERAN:UNIT_EXPERIENCE:3;BONUS_MUNITIONS:UNIT_EXPERIENCE:2;BONUS_ADVANCED_MUNITIONS:UNIT_EXPERIENCE:2;BONUS_FUSION_CELLS:UNIT_EXPERIENCE:2;BONUS_PRE_WAR_TECH:UNIT_EXPERIENCE:10",
        specialists=(("SPECIALIST_MILITARY_TRAINER",5),("SPECIALIST_PROTECTOR",5)),
        local_c=(("SPECIALIST_MILITARY_TRAINER",(0,1,0,0)),
                 ("SPECIALIST_PROTECTOR",(0,0,1,0))),
        gp_class="UNITCLASS_GREAT_GENERAL",gp_rate=3),
    build_info("BUILDING_ORDNANCE_RESEARCH_BUREAU","CIVIC_MILITARY_SCIENCE","NONE",4000,
        commerce_mods=(0,20,0,0),
        resources="BONUS_MUNITIONS:COMMERCE_RESEARCH:10;BONUS_ADVANCED_MUNITIONS:COMMERCE_RESEARCH:10;BONUS_FUSION_CELLS:COMMERCE_RESEARCH:10;BONUS_COMBAT_DRUGS:COMMERCE_RESEARCH:10;BONUS_PRE_WAR_TECH:COMMERCE_RESEARCH:10",
        specialists=(("SPECIALIST_SCIENTIST",10),("SPECIALIST_MILITARY_TRAINER",5)),
        local_c=(("SPECIALIST_MILITARY_TRAINER",(0,1,1,0)),)),
    build_info("BUILDING_NEURAL_SIMULATOR","CIVIC_COMPUTER_SIMULATION","TECH_MASS_RELIGION",5000,
        local_c=(("SPECIALIST_HOMELESS",(5,5,0,0)),),
        local_hap=(("SPECIALIST_HOMELESS",-1),)),
    build_info("BUILDING_BEHAVIORAL_MODEL","CIVIC_COMPUTER_SIMULATION","TECH_RADIO",10000,
        commerce_changes=(4,10,0,0)),
]
# Correct the two ordinary building direct effects: Neural Simulator's per-Homeless
# values are local and Behavioral Model is +10 Research/+4 Gold each turn.
append_records(BUILDING_PATH,"BuildingInfo",None,building_defs)

# Jet Lab: Human Testing + Drugs + Workshop; no Brahmin prerequisite; retain Jet output.
def jet_transform(b):
    for tag,val in {
        "PrereqTech":"TECH_DRUGS",
        "PrereqAndCivics":"\n\t\t\t\t<Civic>CIVIC_HUMAN_TESTING</Civic>\n\t\t\t",
        "PrereqVicinityBonuses":"",
        "BuildingClassNeededs":simple_list("BuildingClassNeededs","BuildingClassNeeded",
            [[("BuildingClassType","BUILDINGCLASS_WORKSHOP"),("bNeededInCity",1)]]),
        "SpecialistCounts":specialist_counts((("SPECIALIST_SCIENTIST",5),("SPECIALIST_DOCTOR",5))),
        "ResourceCapacityOutputs":"BONUS_BRAHMIN:COMMERCE_RESEARCH:2;BONUS_WILD_HERBS:COMMERCE_RESEARCH:2",
        "CommerceChanges":"\n\t\t\t\t<iCommerce>0</iCommerce>\n\t\t\t\t<iCommerce>5</iCommerce>\n\t\t\t\t<iCommerce>0</iCommerce>\n\t\t\t",
        "iHealth":"-2",
        "LocalSpecialistCommerceChanges":local_commerce((("SPECIALIST_ENSLAVED_WORKER",(0,2,0,0)),)),
        "LocalSpecialistHealthChanges":"",
        "LocalSpecialistHappinessChanges":"",
    }.items(): b=set_child(b,"BuildingInfo",tag,val)
    return b
replace_record(BUILDING_PATH,"BuildingInfo","BUILDING_JET_LAB",jet_transform)

def stash_transform(b):
    m=re.search(r"<FreeBonusGrants>(.*?)</FreeBonusGrants>",b,re.S)
    if not m: raise RuntimeError("stash FreeBonusGrants missing")
    parts=[p for p in m.group(1).split(";") if p and not p.startswith("BONUS_JET:")]
    b=b[:m.start(1)]+";".join(parts)+b[m.end(1):]
    b=set_child(b,"BuildingInfo","ResourceCapacityOutputs","BONUS_JET:YIELD_COMMERCE:5")
    return b
replace_record(BUILDING_PATH,"BuildingInfo","BUILDING_STASH_HOUSE",stash_transform)

# Building class records.
CLASS_PATH="Assets/XML/Buildings/CIV4BuildingClassInfos.xml"
class_defs=[
    ("BUILDINGCLASS_BOOK_REPOSITORY","BUILDINGCLASS_SIFTERS_YARD","BUILDING_SIFTERS_YARD","TXT_KEY_BUILDING_SIFTERS_YARD",None),
    ("BUILDINGCLASS_BOOK_REPOSITORY","BUILDINGCLASS_OLD_WORLD_CURIOS","BUILDING_OLD_WORLD_CURIOS","TXT_KEY_BUILDING_OLD_WORLD_CURIOS",None),
    ("BUILDINGCLASS_BOOK_REPOSITORY","BUILDINGCLASS_TESTING_FACILITY","BUILDING_TESTING_FACILITY","TXT_KEY_BUILDING_TESTING_FACILITY",None),
    ("BUILDINGCLASS_BOOK_REPOSITORY","BUILDINGCLASS_WASTELAND_RESEARCH_DIRECTORATE","BUILDING_WASTELAND_RESEARCH_DIRECTORATE","TXT_KEY_BUILDING_WASTELAND_RESEARCH_DIRECTORATE",None),
    ("BUILDINGCLASS_BOOK_REPOSITORY","BUILDINGCLASS_POST_WAR_APPLICATIONS_INSTITUTE","BUILDING_POST_WAR_APPLICATIONS_INSTITUTE","TXT_KEY_BUILDING_POST_WAR_APPLICATIONS_INSTITUTE",None),
    ("BUILDINGCLASS_BOOK_REPOSITORY","BUILDINGCLASS_AFTER_ACTION_ANALYSIS_BUREAU","BUILDING_AFTER_ACTION_ANALYSIS_BUREAU","TXT_KEY_BUILDING_AFTER_ACTION_ANALYSIS_BUREAU",None),
    ("BUILDINGCLASS_BOOK_REPOSITORY","BUILDINGCLASS_ORDNANCE_RESEARCH_BUREAU","BUILDING_ORDNANCE_RESEARCH_BUREAU","TXT_KEY_BUILDING_ORDNANCE_RESEARCH_BUREAU",None),
    ("BUILDINGCLASS_BOOK_REPOSITORY","BUILDINGCLASS_NEURAL_SIMULATOR","BUILDING_NEURAL_SIMULATOR","TXT_KEY_BUILDING_NEURAL_SIMULATOR",None),
    ("BUILDINGCLASS_BOOK_REPOSITORY","BUILDINGCLASS_BEHAVIORAL_MODEL","BUILDING_BEHAVIORAL_MODEL","TXT_KEY_BUILDING_BEHAVIORAL_MODEL",1),
]
class_records=[]
for template_id, class_id, building_id, text_id, max_player in class_defs:
    def class_transform(b, class_id=class_id, building_id=building_id, text_id=text_id, max_player=max_player):
        b=set_child(b,"BuildingClassInfo","Type",class_id)
        b=set_child(b,"BuildingClassInfo","Description",text_id)
        b=set_child(b,"BuildingClassInfo","DefaultBuilding",building_id)
        if max_player is not None:
            b=set_child(b,"BuildingClassInfo","iMaxPlayerInstances",str(max_player))
        return b
    class_records.append((template_id,class_id,class_transform))
append_records(CLASS_PATH,"BuildingClassInfo",None,class_records)

# Scavenger and Test Subject unit records.
UNIT_CLASS_PATH="Assets/XML/Units/CIV4UnitClassInfos.xml"
def test_subject_class(block):
    for tag, value in {
        "Type":"UNITCLASS_TEST_SUBJECT",
        "Description":"TXT_KEY_UNIT_TEST_SUBJECT",
        "iMaxGlobalInstances":"-1",
        "iMaxTeamInstances":"-1",
        "iMaxPlayerInstances":"-1",
        "DefaultUnit":"UNIT_TEST_SUBJECT",
    }.items():
        block=set_child(block,"UnitClassInfo",tag,value)
    return block
append_records(UNIT_CLASS_PATH,"UnitClassInfo",None,[
    ("UNITCLASS_AID_WORKER","UNITCLASS_TEST_SUBJECT",test_subject_class),
])

UNIT_PATH="Assets/XML/Units/CIV4UnitInfos.xml"
def scavenger_transform(block):
    fields={
        "Special":"NONE",
        "Capture":"UNITCLASS_WORKER",
        "Combat":"UNITCOMBAT_WORKER",
        "CategoryType":"UNITCATEGORY_CIVILIAN",
        "DefaultUnitAI":"UNITAI_WORKER",
        "Advisor":"ADVISOR_SCIENCE",
        "bPrereqNoVault":"0",
        "bOnlyDefensive":"0",
        "bNoCapture":"0",
        "bFood":"1",
        "bRivalTerritory":"0",
        "bMilitaryHappiness":"0",
        "bMilitarySupport":"0",
        "bMilitaryProduction":"0",
        "bPillage":"0",
        "bSpy":"0",
        "bSabotage":"0",
        "bDestroy":"0",
        "bStealPlans":"0",
        "bInvestigate":"0",
        "bCounterSpy":"0",
        "bInvisible":"0",
        "bNoDefensiveBonus":"0",
        "bHiddenNationality":"0",
        "bAlwaysHostile":"0",
        "UnitClassUpgrades":"",
        "UnitClassTargets":"",
        "UnitCombatTargets":"",
        "UnitClassDefenders":"",
        "UnitCombatDefenders":"",
        "FlankingStrikes":"",
        "UnitAIs":"\n\t\t\t\t<UnitAI>\n\t\t\t\t\t<UnitAIType>UNITAI_WORKER</UnitAIType>\n\t\t\t\t\t<bUnitAI>1</bUnitAI>\n\t\t\t\t</UnitAI>\n\t\t\t",
        "NotUnitAIs":"",
        "Builds":"",
        "PrereqBuilding":"BUILDING_SIFTERS_YARD",
        "PrereqTech":"NONE",
        "PrereqAndCivics":"\n\t\t\t\t<Civic>CIVIC_SCAVENGING</Civic>\n\t\t\t",
        "PrereqOrCivics":"",
        "iPrereqPopulation":"1",
        "iCost":"100",
        "iMoves":"1",
        "iWorkRate":"0",
        "iCombat":"0",
        "iCombatLimit":"0",
        "iConscription":"0",
        "iCultureGarrison":"0",
        "iAsset":"2",
        "iPower":"0",
    }
    for tag,value in fields.items(): block=set_child(block,"UnitInfo",tag,value)
    return block
replace_record(UNIT_PATH,"UnitInfo","UNIT_SKAVENGER",scavenger_transform)

def subject_transform(block):
    fields={
        "Class":"UNITCLASS_TEST_SUBJECT",
        "Type":"UNIT_TEST_SUBJECT",
        "Description":"TXT_KEY_UNIT_TEST_SUBJECT",
        "Civilopedia":"TXT_KEY_UNIT_TEST_SUBJECT_PEDIA",
        "Strategy":"TXT_KEY_UNIT_TEST_SUBJECT_STRATEGY",
        "Combat":"UNITCOMBAT_WORKER",
        "CategoryType":"UNITCATEGORY_CIVILIAN",
        "DefaultUnitAI":"UNITAI_WORKER",
        "Advisor":"ADVISOR_SCIENCE",
        "bSlave":"0",
        "bPrereqNoVault":"0",
        "bOnlyDefensive":"0",
        "bNoCapture":"1",
        "bRivalTerritory":"0",
        "bMilitaryHappiness":"0",
        "bMilitarySupport":"0",
        "bMilitaryProduction":"0",
        "bPillage":"0",
        "bSpy":"0",
        "bSabotage":"0",
        "bDestroy":"0",
        "bStealPlans":"0",
        "bInvestigate":"0",
        "bCounterSpy":"0",
        "bHiddenNationality":"0",
        "bAlwaysHostile":"0",
        "Builds":"\n\t\t\t\t<Build>\n\t\t\t\t\t<BuildType>BUILD_SUBJECT_CAGES</BuildType>\n\t\t\t\t\t<bBuild>1</bBuild>\n\t\t\t\t</Build>\n\t\t\t",
        "PrereqBuilding":"NONE",
        "PrereqTech":"NONE",
        "PrereqAndCivics":"\n\t\t\t\t<Civic>CIVIC_HUMAN_TESTING</Civic>\n\t\t\t",
        "PrereqOrCivics":"",
        "iCost":"0",
        "iWorkRate":"100",
        "iCombat":"0",
        "iCombatLimit":"100",
        "iConscription":"0",
        "iCultureGarrison":"0",
        "iAsset":"0",
        "iPower":"0",
        "PopulationCapacityCost":"0",
    }
    for tag,value in fields.items(): block=set_child(block,"UnitInfo",tag,value)
    return block
append_records(UNIT_PATH,"UnitInfo",None,[
    ("UNIT_AID_WORKER","UNIT_TEST_SUBJECT",subject_transform),
])

# Test Subject build and worked-cage improvement.
BUILD_PATH="Assets/XML/Units/CIV4BuildInfos.xml"
def subject_build(block):
    for tag,value in {
        "Type":"BUILD_SUBJECT_CAGES",
        "Description":"TXT_KEY_BUILD_SUBJECT_CAGES",
        "Help":"TXT_KEY_BUILD_SUBJECT_CAGES_HELP",
        "PrereqTech":"NONE",
        "iTime":"1000",
        "iCost":"0",
        "bKill":"1",
        "ImprovementType":"IMPROVEMENT_SUBJECT_CAGES",
        "Button":"Art/Interface/Buttons/Builds/BuildScav.dds",
    }.items(): block=set_child(block,"BuildInfo",tag,value)
    return block
append_records(BUILD_PATH,"BuildInfo",None,[
    ("BUILD_REFUGEE_CAMP","BUILD_SUBJECT_CAGES",subject_build),
])

IMPROVEMENT_PATH="Assets/XML/Terrain/CIV4ImprovementInfos.xml"
def subject_cages(block):
    for tag,value in {
        "Type":"IMPROVEMENT_SUBJECT_CAGES",
        "Description":"TXT_KEY_IMPROVEMENT_SUBJECT_CAGES",
        "Civilopedia":"TXT_KEY_IMPROVEMENT_SUBJECT_CAGES_PEDIA",
        "ArtDefineTag":"ART_DEF_IMPROVEMENT_CAMP",
        "iPillageGold":"0",
    }.items():
        # iPillageGold is not a schema field in the legacy improvement record.
        if tag == "iPillageGold": continue
        block=set_child(block,"ImprovementInfo",tag,value)
    return block
append_records(IMPROVEMENT_PATH,"ImprovementInfo",None,[
    ("IMPROVEMENT_REFUGEE_CAMP","IMPROVEMENT_SUBJECT_CAGES",subject_cages),
])

# A distinct mission keeps captive processing separate from cash sale and sentencing.
MISSION_PATH="Assets/XML/Units/CIV4MissionInfos.xml"
def lab_rat_mission(block):
    for tag,value in {
        "Type":"MISSION_PREPARE_LAB_RAT",
        "Description":"TXT_KEY_MISSION_PREPARE_LAB_RAT",
        "Help":"TXT_KEY_MISSION_PREPARE_LAB_RAT_HELP",
        "Button":"Art/Interface/Buttons/Builds/BuildCamp.dds",
    }.items(): block=set_child(block,"MissionInfo",tag,value)
    return block
append_records(MISSION_PATH,"MissionInfo",None,[
    ("MISSION_SENTENCE_CHAIN_GANG","MISSION_PREPARE_LAB_RAT",lab_rat_mission),
])

# Civic, building, unit, improvement, and mission text.
from xml.sax.saxutils import escape
TEXT_PATH="Assets/XML/Text/FTTWR_FalloutWorld_CIV4GameText.xml"
TEXTS={
    "TXT_KEY_CIVIC_SCAVENGING_HELP":"Scavengers gain +4 Research. Merchants lose 2 Gold and gain 2 Research. Scavenger Camp, Scavenger Base, and Prospector Site improvements provide +3, +6, and +9 Commerce. Enables the Sifters Yard, Old World Curios, and Skavenger.",
    "TXT_KEY_CIVIC_SCAVENGING_PEDIA":"Scavenging turns salvaged goods and field expeditions into research. Scavengers add 4 Research, while each Merchant trades 2 Gold for 2 Research. The civic improves Scavenger Camp, Scavenger Base, and Prospector Site Commerce.",
    "TXT_KEY_CIVIC_SCAVENGING_STRATEGY":"Use Sifters Yards and Old World Curios to specialize cities around salvage. Skavengers can gather 100 Research from an eligible unimproved resource tile each turn.",
    "TXT_KEY_CIVIC_HUMAN_TESTING_HELP":"Requires Basic Medicine. Human Testing does not allow Slavery: activate Slavery or Penal Labour as well to process captive counts. Testing Facilities provide +4 Research, 5 Scientist and 5 Doctor slots, −2 Health and −2 Happiness, +2 Research per Scientist, and +2 Health per Doctor. Prepare Lab Rat consumes one captive count, grants 100 Research, and creates a Test Subject. Subject Cages generate one Test Subject per 10 worked turns while Human Testing is active.",
    "TXT_KEY_CIVIC_HUMAN_TESTING_PEDIA":"Human Testing is a high-upkeep research civic unlocked by Basic Medicine. It uses captive populations as research subjects without enabling Slavery itself. Slavery or Penal Labour must also be active to seed the pipeline. Test Subjects can join a city as Enslaved Workers or build Subject Cages, which continue producing subjects while Human Testing remains active.",
    "TXT_KEY_CIVIC_HUMAN_TESTING_STRATEGY":"Build a Testing Facility, keep Human Testing and a labor civic active, and use Prepare Lab Rat in a city with captive counts. Cages pause when their tile is not worked and lose stored progress if Human Testing is turned off.",
    "TXT_KEY_CIVIC_SCIENTIFIC_STUDY_HELP":"High upkeep. +30% Great People rate, +20% Research output, +30% number-of-cities maintenance, +25% corporation maintenance, +50% War Weariness, and 2 free specialists. Scientists add 10 Research and lose 2 Commerce Yield; Great Scientists add 20 Research. Engineers add 2 Production. Doctors add 4 Research and 2 Health.",
    "TXT_KEY_CIVIC_SCIENTIFIC_STUDY_PEDIA":"Scientific Study organizes research through trained specialists and applied institutions. Its higher Great People and Research output comes with higher city and corporation maintenance and War Weariness.",
    "TXT_KEY_CIVIC_SCIENTIFIC_STUDY_STRATEGY":"Build a Wasteland Research Directorate for Scientist capacity or a Post-War Applications Institute for Engineering and connected-resource bonuses.",
    "TXT_KEY_CIVIC_MILITARY_SCIENCE_HELP":"Requires Conquest. Military units receive +50% Production, while general Production falls 25%, Gold commerce falls 50%, Research commerce falls 30%, and Security commerce rises 25%. Protectors and Military Trainers each add 2 Research. Removes the former free military, upkeep, conscription, border-experience, and military-food bonuses.",
    "TXT_KEY_CIVIC_MILITARY_SCIENCE_PEDIA":"Military Science redirects civilian resources into military research, training, and strategic readiness. It keeps its Great General bonuses and +50% military production while trading Gold and Research commerce for Security.",
    "TXT_KEY_CIVIC_MILITARY_SCIENCE_STRATEGY":"Use the After-Action Analysis Bureau to improve units trained with connected recruit and combat resources. The Ordnance Research Bureau converts strategic supplies into city Research.",
    "TXT_KEY_CIVIC_COMPUTER_SIMULATION_HELP":"Requires Mass Religion; 3 turns of anarchy and High upkeep. Keeps the existing Great People, maintenance, improvement-upgrade, and population-unhealthiness modifiers, removes Worker Speed, and changes commerce by −15% Gold and +20% Research. Robot unit Production +20%. Robot specialists can use population capacity and add +10 Research and −8 Gold each. Great Scientists add 10 Research; Great Engineers add 10 Research and 2 Production.",
    "TXT_KEY_CIVIC_COMPUTER_SIMULATION_PEDIA":"Computer Simulation uses predictive models and automated labor to reorganize production and commerce. Robot unit production bonuses stack with Robotic Armies. While this civic is active, Robot specialists can occupy the city's available population instead of requiring building slots.",
    "TXT_KEY_CIVIC_COMPUTER_SIMULATION_STRATEGY":"Build Neural Simulators to make Homeless specialists productive and pursue the Radio-gated Behavioral Model. Pair with Robotic Armies for a combined +40% Robot unit production modifier.",
    "TXT_KEY_BUILDING_SIFTERS_YARD":"Sifters Yard",
    "TXT_KEY_BUILDING_SIFTERS_YARD_PEDIA":"A Scavenging civic workshop that sorts salvage into useful research. It provides +2 Commerce and 2 Engineer, 2 Scientist, and 10 Scavenger slots. Connected Scrap Metal, Junk, Building Materials, and Pre-War Goods add 1, 1, 2, and 3 Commerce respectively.",
    "TXT_KEY_BUILDING_SIFTERS_YARD_STRATEGY":"Requires the Scavenging technology and civic. Build it in a city with salvage resources and Scavenger specialists.",
    "TXT_KEY_BUILDING_OLD_WORLD_CURIOS":"Old World Curios",
    "TXT_KEY_BUILDING_OLD_WORLD_CURIOS_PEDIA":"A Scavenging civic collection of pre-war knowledge and technology. It provides +10 base Commerce and 3 Merchant, 3 Scientist, and 3 Scavenger slots. Connected Books add 2 Commerce, Pre-War Goods 2, Pre-War Tech 5, Fusion Cells 3, and Advanced Munitions 3.",
    "TXT_KEY_BUILDING_OLD_WORLD_CURIOS_STRATEGY":"Requires Fiddling and the Scavenging civic. Connect rare technical goods to turn them into commerce.",
    "TXT_KEY_BUILDING_TESTING_FACILITY":"Testing Facility",
    "TXT_KEY_BUILDING_TESTING_FACILITY_PEDIA":"A Human Testing institution with 5 Scientist and 5 Doctor slots. It provides +4 Research, −2 Health, and −2 Happiness. Scientists provide another +2 Research each and Doctors provide +2 Health each. In a city with active Human Testing and Slavery or Penal Labour, captive carriers can prepare one Lab Rat at a time.",
    "TXT_KEY_BUILDING_TESTING_FACILITY_STRATEGY":"Requires Human Testing, but no additional technology. Use Prepare Lab Rat in the city to convert one captive count into 100 Research and a Test Subject.",
    "TXT_KEY_BUILDING_WASTELAND_RESEARCH_DIRECTORATE":"Wasteland Research Directorate",
    "TXT_KEY_BUILDING_WASTELAND_RESEARCH_DIRECTORATE_PEDIA":"A Scientific Study institution with 20 Scientist slots and +10% Research. Connected Books, Pre-War Tech, and Fusion Cells each add 5 Research.",
    "TXT_KEY_BUILDING_WASTELAND_RESEARCH_DIRECTORATE_STRATEGY":"Requires Book Gathering and Scientific Study. Favor it in cities connected to Books, Pre-War Tech, or Fusion Cells.",
    "TXT_KEY_BUILDING_POST_WAR_APPLICATIONS_INSTITUTE":"Post-War Applications Institute",
    "TXT_KEY_BUILDING_POST_WAR_APPLICATIONS_INSTITUTE_PEDIA":"A Scientific Study institution with 15 Engineer and 5 Doctor slots, +10% Research, and +10% Production. Connected Building Materials add 5 Production; Pre-War Tech and Fusion Cells each add 5 Research.",
    "TXT_KEY_BUILDING_POST_WAR_APPLICATIONS_INSTITUTE_STRATEGY":"Requires Radio and Scientific Study. Use it to combine applied engineering and technical-resource research.",
    "TXT_KEY_BUILDING_AFTER_ACTION_ANALYSIS_BUREAU":"After-Action Analysis Bureau",
    "TXT_KEY_BUILDING_AFTER_ACTION_ANALYSIS_BUREAU_PEDIA":"A Military Science institution with 5 Military Trainer and 5 Protector slots. It adds 3 Great General points. Connected Elite Recruits provide +5 XP, Veteran Recruits +3 XP, Munitions and Advanced Munitions +2 XP, Fusion Cells +2 XP, and Pre-War Tech +10 XP to units trained in the city. Military Trainers add 1 Research and Protectors add 1 Security each.",
    "TXT_KEY_BUILDING_AFTER_ACTION_ANALYSIS_BUREAU_STRATEGY":"Requires Advanced Military Training and Military Science. Connect recruit and combat resources to improve locally trained units.",
    "TXT_KEY_BUILDING_ORDNANCE_RESEARCH_BUREAU":"Ordnance Research Bureau",
    "TXT_KEY_BUILDING_ORDNANCE_RESEARCH_BUREAU_PEDIA":"A Military Science research office with +20% Research, 10 Scientist and 5 Military Trainer slots. Each connected Munitions, Advanced Munitions, Fusion Cells, Combat Drugs, or Pre-War Tech resource adds 10 Research. Military Trainers add 1 Research and 1 Security each.",
    "TXT_KEY_BUILDING_ORDNANCE_RESEARCH_BUREAU_STRATEGY":"Requires Military Science but no extra technology. Place it where strategic resources are connected.",
    "TXT_KEY_BUILDING_NEURAL_SIMULATOR":"Neural Simulator",
    "TXT_KEY_BUILDING_NEURAL_SIMULATOR_PEDIA":"A Computer Simulation facility that adds 5 Research and 5 Gold for every Homeless specialist in the city, at the cost of 1 Happiness per Homeless specialist.",
    "TXT_KEY_BUILDING_NEURAL_SIMULATOR_STRATEGY":"Requires Mass Religion and Computer Simulation. It is available in each city and improves Homeless specialists locally.",
    "TXT_KEY_BUILDING_BEHAVIORAL_MODEL":"Behavioral Model",
    "TXT_KEY_BUILDING_BEHAVIORAL_MODEL_PEDIA":"A Radio-era National Wonder for Computer Simulation that provides +10 Research and +4 Gold.",
    "TXT_KEY_BUILDING_BEHAVIORAL_MODEL_STRATEGY":"Requires Radio and Computer Simulation. Only one may be built by each player.",
    "TXT_KEY_UNIT_SKAVENGER_PEDIA":"A Scavenging specialist trained at a Sifters Yard. Use Forage on an owned, unimproved tile with Books, Pre-War Clothing, Pre-War Goods, Pre-War Tech, Building Materials, Munitions, Advanced Munitions, or Fusion Cells to add 100 Research. It is a civilian worker, not an operative.",
    "TXT_KEY_UNIT_SKAVENGER_STRATEGY":"Train only while Scavenging is active. The Skavenger and AI search for the nearest eligible unimproved resource tile and gather Research once per turn.",
    "TXT_KEY_UNIT_TEST_SUBJECT":"Test Subject",
    "TXT_KEY_UNIT_TEST_SUBJECT_PEDIA":"A person created by the Prepare Lab Rat action. Under active Human Testing, a Test Subject can join a city as an Enslaved Worker when Slavery or Penal Labour is active, or build one Subject Cages improvement. It cannot be sold as a slave.",
    "TXT_KEY_UNIT_TEST_SUBJECT_STRATEGY":"Use Join City to add an Enslaved Worker, or build Subject Cages on a safe, resource-free tile within a city's workable radius.",
    "TXT_KEY_BUILD_SUBJECT_CAGES":"Build Subject Cages",
    "TXT_KEY_BUILD_SUBJECT_CAGES_HELP":"Creates Subject Cages. Requires Human Testing and a Test Subject. The Test Subject is consumed; the tile must be owned, within a city radius, and have no bonus resource.",
    "TXT_KEY_IMPROVEMENT_SUBJECT_CAGES":"Subject Cages",
    "TXT_KEY_IMPROVEMENT_SUBJECT_CAGES_PEDIA":"A worked Subject Cages improvement creates one Test Subject every ten worked turns while Human Testing is active. Progress pauses when the tile is not worked and resets when Human Testing is disabled or the plot changes owner or improvement.",
    "TXT_KEY_IMPROVEMENT_SUBJECT_CAGES_STRATEGY":"Requires a resource-free tile in a city's workable radius. Keep the tile worked and Human Testing active to produce Test Subjects.",
    "TXT_KEY_MISSION_SKAVENGER_HELP":"Forage on this unimproved resource to add 100 Research. Supported resources are Books, Pre-War Clothing, Pre-War Goods, Pre-War Tech, Building Materials, Munitions, Advanced Munitions, and Fusion Cells. The Skavenger must remain on the owned tile while gathering.",
    "TXT_KEY_MISSION_PREPARE_LAB_RAT":"Prepare Lab Rat",
    "TXT_KEY_MISSION_PREPARE_LAB_RAT_HELP":"In a city with an active Testing Facility, Human Testing, and Slavery or Penal Labour, consume one captive count, add 100 Research to the current technology, and create one Test Subject. No sale Gold is paid.",
}
TEXTS["TXT_KEY_BUILDING_JET_LAB_PEDIA"]="A Human Testing and Drugs facility that produces Jet. Requires a Workshop in the city. It provides +5 Research, −2 Health, 5 Scientist and 5 Doctor slots; connected Brahmin and Wild Herbs each add 2 Research, and each Enslaved Worker adds 2 Research."
TEXTS["TXT_KEY_BUILDING_JET_LAB_STRATEGY"]="Requires Drugs, Human Testing, and a local Workshop. Its Jet production makes it the initial supply source for Jet Kitchen buildings. It has no Brahmin construction prerequisite."
TEXTS["TXT_KEY_BUILDING_STASH_HOUSE_PEDIA"]="A Gang civic storehouse that grants Munitions, Recruits, Moonshine, and Veteran Recruits. It no longer grants Jet; connected Jet instead provides +5 Commerce."
TEXTS["TXT_KEY_BUILDING_STASH_HOUSE_STRATEGY"]="Connect Jet to gain Commerce. Jet production is handled by the Human Testing Jet Lab."
TEXTS["TXT_KEY_MISSION_FORAGE_HELP"]="Use Forage to gather once per turn. Survivalism Foragers gain 8 Food from eligible food and animal resources, 5 Food from adjacent Crab, or 5 Production from salvage resources. A Skavenger gains 100 Research from supported unimproved resources. The source tile must remain unimproved and owned."

def write_text_catalog(path, entries):
    text=read(path)
    for tag, english in entries.items():
        replacement=escape(english)
        found=False
        for start,end,record in blocks(text,"TEXT"):
            if re.search(r"<Tag>\s*"+re.escape(tag)+r"\s*</Tag>",record):
                found=True
                english_pattern=re.compile(r"<English(?:\s[^>]*)?>.*?</English>",re.S)
                match=english_pattern.search(record)
                if match:
                    new_record=record[:match.start()]+"<English>"+replacement+"</English>"+record[match.end():]
                else:
                    close=record.rfind("</TEXT>")
                    if close<0: raise RuntimeError("TEXT record close missing for "+tag)
                    new_record=record[:close]+"\t\t<English>"+replacement+"</English>\n\t"+record[close:]
                text=text[:start]+new_record+text[end:]
                break
        if not found:
            record="\t<TEXT>\n\t\t<Tag>"+tag+"</Tag>\n\t\t<English>"+replacement+"</English>\n\t</TEXT>\n"
            close=text.rfind("</Civ4GameText>")
            if close<0: raise RuntimeError("text root close missing")
            text=text[:close]+record+text[close:]
    write(path,text)

write_text_catalog(TEXT_PATH,TEXTS)

print("Research civic XML records added and updated.")
