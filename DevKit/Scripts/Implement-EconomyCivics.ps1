param()

$ErrorActionPreference = 'Stop'
$Root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
$Utf8 = New-Object System.Text.UTF8Encoding($false)

function Load-Xml([string]$RelativePath) {
	$path = Join-Path $Root $RelativePath
	$doc = New-Object System.Xml.XmlDocument
	$doc.PreserveWhitespace = $true
	$doc.XmlResolver = $null
	$doc.Load($path)
	return ,$doc
}

function Save-Xml([System.Xml.XmlDocument]$Doc, [string]$RelativePath) {
	$path = Join-Path $Root $RelativePath
	$settings = New-Object System.Xml.XmlWriterSettings
	$settings.Encoding = $Utf8
	$settings.Indent = $false
	$settings.NewLineHandling = [System.Xml.NewLineHandling]::None
	$writer = [System.Xml.XmlWriter]::Create($path, $settings)
	try { $Doc.Save($writer) } finally { $writer.Dispose() }
}

function Get-Child([System.Xml.XmlNode]$Parent, [string]$Name) {
	foreach ($node in $Parent.ChildNodes) {
		if ($node.NodeType -eq [System.Xml.XmlNodeType]::Element -and
			$node.LocalName -eq $Name) { return $node }
	}
	return $null
}

function Set-Text([System.Xml.XmlNode]$Parent, [string]$Name, [string]$Value) {
	$node = Get-Child $Parent $Name
	if ($null -eq $node) { throw "Missing XML element $Name under $($Parent.LocalName)" }
	$node.InnerText = $Value
}

function New-Element([System.Xml.XmlDocument]$Doc, [string]$Name,
	[string]$Value, [string]$NamespaceUri) {
	$node = $Doc.CreateElement($Name, $NamespaceUri)
	if ($null -ne $Value) { $node.InnerText = $Value }
	return ,$node
}

function Clear-Group([System.Xml.XmlNode]$Parent, [string]$Name) {
	$group = Get-Child $Parent $Name
	if ($null -eq $group) { throw "Missing XML group $Name under $($Parent.LocalName)" }
	while ($group.HasChildNodes) { [void]$group.RemoveChild($group.FirstChild) }
	return ,$group
}

function Add-GroupEntry([System.Xml.XmlDocument]$Doc,
	[System.Xml.XmlNode]$Group, [string]$EntryName,
	[string[]]$Names, [string[]]$Values) {
	$entry = New-Element $Doc $EntryName $null $Group.NamespaceURI
	for ($i = 0; $i -lt $Names.Length; $i++) {
		$field = New-Element $Doc $Names[$i] $Values[$i] $Group.NamespaceURI
		[void]$entry.AppendChild($field)
	}
	[void]$Group.AppendChild($entry)
	return ,$entry
}

function Add-FormattedGroupEntries([System.Xml.XmlDocument]$Doc,
	[System.Xml.XmlNode]$Group, [object[]]$Entries) {
	while ($Group.HasChildNodes) { [void]$Group.RemoveChild($Group.FirstChild) }
	if ($Entries.Count -eq 0) { return }
	$Group.AppendChild($Doc.CreateWhitespace("`r`n`t`t`t`t")) | Out-Null
	for ($i = 0; $i -lt $Entries.Count; $i++) {
		$spec = $Entries[$i]
		$entry = Add-GroupEntry $Doc $Group $spec.Entry $spec.Names $spec.Values
		if ($i -lt $Entries.Count - 1) {
			$Group.AppendChild($Doc.CreateWhitespace("`r`n`t`t`t`t")) | Out-Null
		}
	}
	$Group.AppendChild($Doc.CreateWhitespace("`r`n`t`t`t")) | Out-Null
}

function Format-XmlTree([System.Xml.XmlNode]$Node, [int]$Depth) {
	$hasElements = $false
	foreach ($child in $Node.ChildNodes) {
		if ($child.NodeType -eq [System.Xml.XmlNodeType]::Element) {
			$hasElements = $true
			break
		}
	}
	if (-not $hasElements) { return }
	foreach ($child in @($Node.ChildNodes)) {
		if (($child.NodeType -eq [System.Xml.XmlNodeType]::Whitespace -or
			$child.NodeType -eq [System.Xml.XmlNodeType]::SignificantWhitespace -or
			$child.NodeType -eq [System.Xml.XmlNodeType]::Text) -and
			$child.Value.Trim().Length -eq 0) {
			[void]$Node.RemoveChild($child)
		}
	}
	foreach ($child in @($Node.ChildNodes)) {
		if ($child.NodeType -eq [System.Xml.XmlNodeType]::Element -or
			$child.NodeType -eq [System.Xml.XmlNodeType]::Comment) {
			$indent = "`r`n" + ("`t" * ($Depth + 1))
			[void]$Node.InsertBefore($Node.OwnerDocument.CreateWhitespace($indent), $child)
			if ($child.NodeType -eq [System.Xml.XmlNodeType]::Element) {
				Format-XmlTree $child ($Depth + 1)
			}
		}
	}
	[void]$Node.AppendChild($Node.OwnerDocument.CreateWhitespace("`r`n" + ("`t" * $Depth)))
}

function Get-Record([System.Xml.XmlNode]$Container, [string]$RecordName,
	[string]$Type) {
	foreach ($record in $Container.ChildNodes) {
		if ($record.NodeType -ne [System.Xml.XmlNodeType]::Element -or
			$record.LocalName -ne $RecordName) { continue }
		$typeNode = Get-Child $record 'Type'
		if ($null -ne $typeNode -and $typeNode.InnerText -eq $Type) {
			return ,$record
		}
	}
	return $null
}

function Add-Record([System.Xml.XmlNode]$Container,
	[System.Xml.XmlNode]$Record) {
	$tail = $Container.LastChild
	if ($null -ne $tail -and ($tail.NodeType -eq [System.Xml.XmlNodeType]::Whitespace -or
		$tail.NodeType -eq [System.Xml.XmlNodeType]::Text) -and
		$tail.Value.Trim().Length -eq 0) {
		$indent = "`r`n`t`t"
		if ($tail.Value.Contains("`t`t`t")) { $indent = "`r`n`t`t`t" }
		[void]$Container.InsertBefore($Container.OwnerDocument.CreateWhitespace($indent), $tail)
		[void]$Container.InsertBefore($Record, $tail)
	} else {
		[void]$Container.AppendChild($Container.OwnerDocument.CreateWhitespace("`r`n`t`t"))
		[void]$Container.AppendChild($Record)
		[void]$Container.AppendChild($Container.OwnerDocument.CreateWhitespace("`r`n`t"))
	}
}

function Ensure-CivicList([System.Xml.XmlDocument]$Doc,
	[System.Xml.XmlNode]$Civic, [string]$GroupName,
	[string]$EntryName, [object[]]$Items) {
	$group = Get-Child $Civic $GroupName
	if ($null -eq $group) {
		$group = New-Element $Doc $GroupName $null $Civic.NamespaceURI
		$nextNames = @{
			SpecialistYieldChanges=@('SpecialistHappinessChanges','SpecialistHealthChanges','SpecialistExperienceChanges','SpecialistYieldModifiers','SpecialistCommerceChanges','SpecialistCommerceModifiers','Hurrys');
			SpecialistExperienceChanges=@('SpecialistYieldModifiers','SpecialistCommerceChanges','SpecialistCommerceModifiers','Hurrys');
			SpecialistCommerceChanges=@('SpecialistCommerceModifiers','Hurrys');
			ImprovementYieldChanges=@('WeLoveTheKing')
		}
		$insertBefore = $null
		foreach ($nextName in $nextNames[$GroupName]) {
			$insertBefore = Get-Child $Civic $nextName
			if ($null -ne $insertBefore) { break }
		}
		if ($null -ne $insertBefore) { [void]$Civic.InsertBefore($group,$insertBefore) }
		else { [void]$Civic.AppendChild($group) }
	}
	while ($group.HasChildNodes) { [void]$group.RemoveChild($group.FirstChild) }
	if ($Items.Count -eq 0) { return }
	$group.AppendChild($Doc.CreateWhitespace("`r`n`t`t`t`t")) | Out-Null
	for ($i = 0; $i -lt $Items.Count; $i++) {
		$spec = $Items[$i]
		$entry = New-Element $Doc $EntryName $null $group.NamespaceURI
		foreach ($field in $spec.Fields) {
			if ($field.Name -eq 'YieldChanges' -or $field.Name -eq 'CommerceChanges' -or
				$field.Name -eq 'ImprovementYields') {
				$nested = New-Element $Doc $field.Name $null $group.NamespaceURI
				$idx = 0
				foreach ($value in $field['Values']) {
					if ($field.Name -eq 'YieldChanges') { $itemName = 'iYieldChange' }
					elseif ($field.Name -eq 'CommerceChanges') { $itemName = 'iCommerceChange' }
					else { $itemName = 'iYield' }
					$leaf = New-Element $Doc $itemName ([string]$value) $group.NamespaceURI
					[void]$nested.AppendChild($leaf)
					$idx++
				}
				[void]$entry.AppendChild($nested)
			} else {
				$leaf = New-Element $Doc $field.Name ([string]$field.Value) $group.NamespaceURI
				[void]$entry.AppendChild($leaf)
			}
		}
		[void]$group.AppendChild($entry)
		if ($i -lt $Items.Count - 1) { $group.AppendChild($Doc.CreateWhitespace("`r`n`t`t`t`t")) | Out-Null }
	}
	$group.AppendChild($Doc.CreateWhitespace("`r`n`t`t`t")) | Out-Null
	Format-XmlTree $group 3
}

function Specialist-Yield([string]$Type, [int]$Food, [int]$Production,
	[int]$Commerce) {
	return @{ Entry='SpecialistYieldChange'; Fields=@(
		@{Name='SpecialistType'; Value=$Type},
		@{Name='YieldChanges'; Values=@($Food,$Production,$Commerce)}) }
}
function Specialist-Commerce([string]$Type, [int]$Gold, [int]$Research,
	[int]$Culture, [int]$Espionage) {
	return @{ Entry='SpecialistCommerceChange'; Fields=@(
		@{Name='SpecialistType'; Value=$Type},
		@{Name='CommerceChanges'; Values=@($Gold,$Research,$Culture,$Espionage)}) }
}
function Specialist-Experience([string]$Type, [int]$Value) {
	return @{ Entry='SpecialistExperienceChange'; Fields=@(
		@{Name='SpecialistType'; Value=$Type},
		@{Name='iSpecialistExperienceChange'; Value=[string]$Value}) }
}
function Improvement-Yield([string]$Type, [int]$Food, [int]$Production,
	[int]$Commerce) {
	return @{ Entry='ImprovementYieldChange'; Fields=@(
		@{Name='ImprovementType'; Value=$Type},
		@{Name='ImprovementYields'; Values=@($Food,$Production,$Commerce)}) }
}

function Add-TextRecord([System.Xml.XmlDocument]$Doc, [string]$Tag,
	[string]$Text) {
	$root = $Doc.DocumentElement
	$entry = $null
	foreach ($candidate in $root.ChildNodes) {
		if ($candidate.NodeType -ne [System.Xml.XmlNodeType]::Element -or
			$candidate.LocalName -ne 'TEXT') { continue }
		$tagNode = Get-Child $candidate 'Tag'
		if ($null -ne $tagNode -and $tagNode.InnerText -eq $Tag) {
			$entry = $candidate
			break
		}
	}
	if ($null -eq $entry) {
		$entry = New-Element $Doc 'TEXT' $null $root.NamespaceURI
		$tail = $root.LastChild
		if ($null -ne $tail -and $tail.NodeType -eq [System.Xml.XmlNodeType]::Whitespace) {
			$tail.Value = "`r`n"
			[void]$root.InsertBefore($Doc.CreateWhitespace("`r`n`t"), $tail)
			[void]$root.InsertBefore($entry, $tail)
		} else {
			[void]$root.AppendChild($Doc.CreateWhitespace("`r`n`t"))
			[void]$root.AppendChild($entry)
			[void]$root.AppendChild($Doc.CreateWhitespace("`r`n"))
		}
	}
	foreach ($language in @('English','French','German','Italian','Spanish','Russian','Japanese','Korean','Chinese')) {
		$node = Get-Child $entry $language
		if ($null -eq $node) {
			$node = New-Element $Doc $language $Text $entry.NamespaceURI
			[void]$entry.AppendChild($node)
		} else { $node.InnerText = $Text }
	}
	$tagNode = Get-Child $entry 'Tag'
	if ($null -eq $tagNode) {
		$tagNode = New-Element $Doc 'Tag' $Tag $entry.NamespaceURI
		[void]$entry.PrependChild($tagNode)
	} else { $tagNode.InnerText = $Tag }
}

$civicPath = 'Assets/XML/GameInfo/CIV4CivicInfos.xml'
$civicsDoc = Load-Xml $civicPath
$civics = Get-Child $civicsDoc.DocumentElement 'CivicInfos'

$barter = Get-Record $civics 'CivicInfo' 'CIVIC_BARTER'
Set-Text $barter 'Upkeep' 'UPKEEP_LOW'
Set-Text $barter 'iNumCitiesMaintenanceModifier' '25'
Ensure-CivicList $civicsDoc $barter 'SpecialistYieldChanges' 'SpecialistYieldChange' @(
	(Specialist-Yield 'SPECIALIST_SCAVENGER' 1 1 0),
	(Specialist-Yield 'SPECIALIST_MERCHANT' 0 2 0))
Ensure-CivicList $civicsDoc $barter 'SpecialistCommerceChanges' 'SpecialistCommerceChange' @(
	(Specialist-Commerce 'SPECIALIST_MERCHANT' -2 0 0 0))
Ensure-CivicList $civicsDoc $barter 'ImprovementYieldChanges' 'ImprovementYieldChange' @(
	(Improvement-Yield 'IMPROVEMENT_SCAVENGER_CAMP' 1 2 0),
	(Improvement-Yield 'IMPROVEMENT_SCAVENGER_BASE' 2 4 0),
	(Improvement-Yield 'IMPROVEMENT_PROSPECTOR_SITE' 3 6 0))

$caps = Get-Record $civics 'CivicInfo' 'CIVIC_BOTTLE_CAPS'
Set-Text $caps 'Upkeep' 'UPKEEP_LOW'
Set-Text $caps 'iFreeSpecialist' '1'
Ensure-CivicList $civicsDoc $caps 'SpecialistYieldChanges' 'SpecialistYieldChange' @(
	(Specialist-Yield 'SPECIALIST_SCAVENGER' -1 -1 2))
Ensure-CivicList $civicsDoc $caps 'ImprovementYieldChanges' 'ImprovementYieldChange' @(
	(Improvement-Yield 'IMPROVEMENT_SCAVENGER_CAMP' 0 0 3),
	(Improvement-Yield 'IMPROVEMENT_SCAVENGER_BASE' 0 0 6),
	(Improvement-Yield 'IMPROVEMENT_PROSPECTOR_SITE' 0 0 9))

$stocks = Get-Record $civics 'CivicInfo' 'CIVIC_STOCKS_AND_SHARES'
Set-Text $stocks 'Upkeep' 'UPKEEP_MEDIUM'
Set-Text $stocks 'iCorporationMaintenanceModifier' '50'
Set-Text $stocks 'iExtraHappiness' '-10'
Set-Text $stocks 'iTradeRoutes' '2'
Ensure-CivicList $civicsDoc $stocks 'SpecialistYieldChanges' 'SpecialistYieldChange' @(
	(Specialist-Yield 'SPECIALIST_MERCHANT' -2 -2 4),
	(Specialist-Yield 'SPECIALIST_GREAT_MERCHANT' 0 0 5),
	(Specialist-Yield 'SPECIALIST_ENGINEER' 0 2 0),
	(Specialist-Yield 'SPECIALIST_GREAT_ENGINEER' 0 5 0))
Ensure-CivicList $civicsDoc $stocks 'SpecialistCommerceChanges' 'SpecialistCommerceChange' @(
	(Specialist-Commerce 'SPECIALIST_SCIENTIST' 0 2 0 0),
	(Specialist-Commerce 'SPECIALIST_GREAT_SCIENTIST' 0 5 0 0))
Ensure-CivicList $civicsDoc $stocks 'ImprovementYieldChanges' 'ImprovementYieldChange' @(
	(Improvement-Yield 'IMPROVEMENT_MINE' 0 0 5),
	(Improvement-Yield 'IMPROVEMENT_QUARRY' 0 0 5),
	(Improvement-Yield 'IMPROVEMENT_PASTURE' 0 0 5),
	(Improvement-Yield 'IMPROVEMENT_WORKSHOP' 0 0 5),
	(Improvement-Yield 'IMPROVEMENT_LUMBERMILL' 0 0 5),
	(Improvement-Yield 'IMPROVEMENT_WATERMILL' 0 0 5))

$military = Get-Record $civics 'CivicInfo' 'CIVIC_MILITARY_CONTROL'
Set-Text $military 'Upkeep' 'UPKEEP_LOW'
Set-Text $military 'iGreatGeneralRateModifier' '50'
Set-Text $military 'iDistanceMaintenanceModifier' '-100'
Set-Text $military 'iExtraHappiness' '-20'
Set-Text $military 'iFreeExperience' '2'
Set-Text $military 'iMilitaryProductionModifier' '50'
Set-Text $military 'iBaseFreeMilitaryUnits' '10'
Set-Text $military 'iFreeMilitaryUnitsPopulationPercent' '20'
Set-Text $military 'bMilitaryFoodProduction' '1'
Set-Text $military 'iMaxConscript' '10'
Set-Text $military 'iUnhealthyPopulationModifier' '50'
Set-Text $military 'iLargestCityHappiness' '-20'
Set-Text $military 'iWarWearinessModifier' '-30'
Set-Text $military 'bNoForeignTrade' '1'
Set-Text $military 'bNoCorporations' '1'
Set-Text $military 'bNoForeignCorporations' '1'
$yieldModifiers = Clear-Group $military 'YieldModifiers'
$yieldModifiers.InnerXml = '<iYield>0</iYield><iYield>0</iYield><iYield>-20</iYield>'
Format-XmlTree $yieldModifiers 3
Ensure-CivicList $civicsDoc $military 'SpecialistYieldChanges' 'SpecialistYieldChange' @(
	(Specialist-Yield 'SPECIALIST_PROTECTOR' 0 2 -2),
	(Specialist-Yield 'SPECIALIST_MILITARY_TRAINER' 0 2 -2),
	(Specialist-Yield 'SPECIALIST_GREAT_GENERAL' 0 5 0),
	(Specialist-Yield 'SPECIALIST_GREAT_PROTECTOR' 0 5 0))
Ensure-CivicList $civicsDoc $military 'SpecialistExperienceChanges' 'SpecialistExperienceChange' @(
	(Specialist-Experience 'SPECIALIST_MILITARY_TRAINER' 1),
	(Specialist-Experience 'SPECIALIST_GREAT_GENERAL' 5),
	(Specialist-Experience 'SPECIALIST_GREAT_PROTECTOR' 5))

$printed = Get-Record $civics 'CivicInfo' 'CIVIC_PRINTED_CURRENCY'
Set-Text $printed 'Upkeep' 'UPKEEP_HIGH'
Set-Text $printed 'iGoldPerUnit' '100'
Set-Text $printed 'iGoldPerMilitaryUnit' '100'
$printedYields = Clear-Group $printed 'YieldModifiers'
$printedYields.InnerXml = '<iYield>0</iYield><iYield>0</iYield><iYield>20</iYield>'
Format-XmlTree $printedYields 3
Ensure-CivicList $civicsDoc $printed 'SpecialistYieldChanges' 'SpecialistYieldChange' @(
	(Specialist-Yield 'SPECIALIST_CITIZEN' 0 0 1),
	(Specialist-Yield 'SPECIALIST_POLITICIAN' 0 0 1),
	(Specialist-Yield 'SPECIALIST_GREAT_POLITICIAN' 0 0 2))
Ensure-CivicList $civicsDoc $printed 'ImprovementYieldChanges' 'ImprovementYieldChange' @(
	(Improvement-Yield 'IMPROVEMENT_TOWN' 0 0 10))
Save-Xml $civicsDoc $civicPath

$buildingPath = 'Assets/XML/Buildings/CIV4BuildingInfos.xml'
$buildingClassPath = 'Assets/XML/Buildings/CIV4BuildingClassInfos.xml'
$buildingsDoc = Load-Xml $buildingPath
$buildingClassesDoc = Load-Xml $buildingClassPath
$buildingContainer = Get-Child $buildingsDoc.DocumentElement 'BuildingInfos'
$classContainer = Get-Child $buildingClassesDoc.DocumentElement 'BuildingClassInfos'
$buildingTemplate = Get-Record $buildingContainer 'BuildingInfo' 'BUILDING_MARKET'
$classTemplate = Get-Record $classContainer 'BuildingClassInfo' 'BUILDINGCLASS_MARKET'

function Configure-Building([System.Xml.XmlDocument]$Doc,
	[System.Xml.XmlNode]$Template, [hashtable]$Spec) {
	$building = $Template.CloneNode($true)
	foreach ($child in @($building.ChildNodes)) {
		if ($child.NodeType -eq [System.Xml.XmlNodeType]::Element) {
			$hasElement = $false
			foreach ($sub in $child.ChildNodes) {
				if ($sub.NodeType -eq [System.Xml.XmlNodeType]::Element) { $hasElement = $true; break }
			}
			if ($hasElement) { while ($child.HasChildNodes) { [void]$child.RemoveChild($child.FirstChild) } }
			elseif ($child.LocalName -match '^(i|b)[A-Z]' -and $child.InnerText -match '^-?\d+$') { $child.InnerText = '0' }
		}
	}
	$values = @{
		BuildingClass=$Spec.Class; Type=$Spec.Type; SpecialBuildingType='NONE';
		Description="TXT_KEY_$($Spec.Type)"; Civilopedia="TXT_KEY_$($Spec.Type)_PEDIA";
		Strategy="TXT_KEY_$($Spec.Type)_STRATEGY"; Advisor=$Spec.Advisor;
		ArtDefineTag='ART_DEF_BUILDING_MARKET'; MovieDefineTag='NONE'; HolyCity='NONE';
		ReligionType='NONE'; StateReligion='NONE'; bStateReligion='0';
		PrereqReligion='NONE'; PrereqCorporation='NONE'; FoundsCorporation='NONE';
		GlobalReligionCommerce='NONE'; GlobalCorporationCommerce='NONE'; VictoryPrereq='NONE';
		FreeStartEra='NONE'; MaxStartEra='NONE'; ObsoleteTech='NONE'; PrereqTech=$Spec.Tech;
		Bonus=$Spec.Bonus; NoBonus='NONE'; PowerBonus='NONE'; FreeBonus=$Spec.FreeBonus;
		iNumFreeBonuses=[string]$Spec.NumFreeBonus; FreeBuilding=$Spec.FreeBuilding;
		FreePromotion='NONE'; CivicOption='NONE'; GreatPeopleUnitClass=$Spec.GreatPeopleClass;
		iGreatPeopleRateChange=[string]$Spec.GreatPeopleRate; bPrereqNoVault='0';
		bPrereqReligion=[string]$Spec.PrereqReligion; iCost=[string]$Spec.Cost;
		iAdvancedStartCost='100'; iMinAreaSize='-1'; iConquestProb='66';
		ResourceCapacityOutputs=$Spec.Outputs
	}
	foreach ($key in $values.Keys) { Set-Text $building $key $values[$key] }
	$andCivics = Clear-Group $building 'PrereqAndCivics'
	if ($Spec.Civic -ne 'NONE') {
		$entry = New-Element $Doc 'Civic' $Spec.Civic $andCivics.NamespaceURI
		[void]$andCivics.AppendChild($entry)
	}
	$prereqClasses = Clear-Group $building 'PrereqBuildingClasses'
	foreach ($need in $Spec.BuildingNeeds) {
		$entry = New-Element $Doc 'PrereqBuildingClass' $null $prereqClasses.NamespaceURI
		[void]$entry.AppendChild((New-Element $Doc 'BuildingClassType' $need.Type $entry.NamespaceURI))
		[void]$entry.AppendChild((New-Element $Doc 'iNumBuildingNeeded' ([string]$need.Count) $entry.NamespaceURI))
		[void]$prereqClasses.AppendChild($entry)
	}
	$specialists = Clear-Group $building 'SpecialistCounts'
	foreach ($slot in $Spec.Slots) {
		$entry = New-Element $Doc 'SpecialistCount' $null $specialists.NamespaceURI
		[void]$entry.AppendChild((New-Element $Doc 'SpecialistType' $slot.Type $entry.NamespaceURI))
		[void]$entry.AppendChild((New-Element $Doc 'iSpecialistCount' ([string]$slot.Count) $entry.NamespaceURI))
		[void]$specialists.AppendChild($entry)
	}
	if ($Spec.PowerUp) {
		$before = Get-Child $building 'FreeBuilding'
		$extra = @(
			@('PowerUpUnitCombatList',$Spec.PowerUp.Combats),
			@('PowerUpThresholdSchedule',$Spec.PowerUp.Thresholds),
			@('PowerUpGoldMultiplier','5'),
			@('PowerUpThresholdIncrement',[string]$Spec.PowerUp.Increment),
			@('PowerUpCivic',$Spec.PowerUp.Civic),
			@('PowerUpPromotionCivicGate','NONE'),
			@('PowerUpPromotionPoolList',$Spec.PowerUp.Pool),
			@('PowerUpPromotionPriorityList',$Spec.PowerUp.Priorities))
		foreach ($pair in $extra) {
			$node = New-Element $Doc $pair[0] $pair[1] $building.NamespaceURI
			[void]$building.InsertBefore($node, $before)
		}
	}
	Format-XmlTree $building 2
	return ,$building
}

function Add-BuildingClass([System.Xml.XmlDocument]$Doc,
	[System.Xml.XmlNode]$Template, [System.Xml.XmlNode]$Container,
	[string]$Class, [string]$Building, [string]$Description,
	[string]$Limit) {
	$record = $Template.CloneNode($true)
	Set-Text $record 'Type' $Class
	Set-Text $record 'Description' $Description
	Set-Text $record 'DefaultBuilding' $Building
	Set-Text $record 'iMaxGlobalInstances' $(if ($Limit -eq 'world') {'1'} else {'-1'})
	Set-Text $record 'iMaxPlayerInstances' $(if ($Limit -eq 'national') {'1'} else {'-1'})
	Set-Text $record 'iMaxTeamInstances' '-1'
	Set-Text $record 'iExtraPlayerInstances' '0'
	Set-Text $record 'bNoLimit' '0'
	Set-Text $record 'bMonument' '0'
	Format-XmlTree $record 2
	Add-Record $Container $record
}

$none = 'NONE'
$landCombats = 'UNITCOMBAT_RECON,UNITCOMBAT_ARCHER,UNITCOMBAT_MOUNTED,UNITCOMBAT_MELEE,UNITCOMBAT_SIEGE,UNITCOMBAT_GUN,UNITCOMBAT_ARMOR,UNITCOMBAT_HELICOPTER'
$logisticsPromos = 'PROMOTION_SUPPLY_NETWORK_I,PROMOTION_SUPPLY_NETWORK_II,PROMOTION_SUPPLY_NETWORK_III,PROMOTION_FORWARD_LOGISTICS_I,PROMOTION_FORWARD_LOGISTICS_II,PROMOTION_FORWARD_LOGISTICS_III'
$priorityPromos = 'PROMOTION_SUPPLY_NETWORK_I,PROMOTION_FORWARD_LOGISTICS_I,PROMOTION_SUPPLY_NETWORK_II,PROMOTION_FORWARD_LOGISTICS_II,PROMOTION_SUPPLY_NETWORK_III,PROMOTION_FORWARD_LOGISTICS_III'
$priorityList = @('UNITCOMBAT_RECON','UNITCOMBAT_ARCHER','UNITCOMBAT_MOUNTED','UNITCOMBAT_MELEE','UNITCOMBAT_SIEGE','UNITCOMBAT_GUN','UNITCOMBAT_ARMOR','UNITCOMBAT_HELICOPTER' | ForEach-Object { "$_=$priorityPromos" }) -join ';'
$baseSpecs = @(
	@{Type='BUILDING_SWAP_MEET'; Civic='CIVIC_BARTER'; Tech='TECH_BARTERING'; Cost=150; Advisor='ADVISOR_ECONOMY'; Bonus='NONE'; FreeBonus='NONE'; NumFreeBonus=0; FreeBuilding='NONE'; GreatPeopleClass='NONE'; GreatPeopleRate=0; PrereqReligion=0; BuildingNeeds=@(); Slots=@(@{Type='SPECIALIST_MERCHANT';Count=5},@{Type='SPECIALIST_SCAVENGER';Count=5}); Outputs='BONUS_SCRAP_METAL:YIELD_PRODUCTION:1;BONUS_JUNK:YIELD_PRODUCTION:1;BONUS_BUILDING_MATERIALS:YIELD_PRODUCTION:1;BONUS_PRE_WAR_GOODS:YIELD_PRODUCTION:1;BONUS_PRE_WAR_CLOTHING:YIELD_PRODUCTION:1;BONUS_CORN:YIELD_FOOD:1;BONUS_CABBAGE:YIELD_FOOD:1;BONUS_CRAB:YIELD_FOOD:1;BONUS_IGUANA:YIELD_FOOD:1;BONUS_GECKO:YIELD_FOOD:1'},
	@{Type='BUILDING_WASTELAND_CANTEEN'; Civic='CIVIC_BARTER'; Tech='TECH_EDIBLE_YUM_YUMS'; Cost=100; Advisor='ADVISOR_ECONOMY'; Bonus='NONE'; FreeBonus='NONE'; NumFreeBonus=0; FreeBuilding='NONE'; GreatPeopleClass='NONE'; GreatPeopleRate=0; PrereqReligion=0; BuildingNeeds=@(); Slots=@(@{Type='SPECIALIST_COOK';Count=5}); Outputs='BONUS_SCRAP_METAL:YIELD_FOOD:1;BONUS_JUNK:YIELD_FOOD:1;BONUS_BUILDING_MATERIALS:YIELD_FOOD:1;BONUS_PRE_WAR_GOODS:YIELD_FOOD:1;BONUS_PRE_WAR_CLOTHING:YIELD_FOOD:1;BONUS_CORN:YIELD_PRODUCTION:1;BONUS_CABBAGE:YIELD_PRODUCTION:1;BONUS_CRAB:YIELD_PRODUCTION:1;BONUS_IGUANA:YIELD_PRODUCTION:1;BONUS_GECKO:YIELD_PRODUCTION:1'},
	@{Type='BUILDING_WATER_STANDARD_EXCHANGE'; Civic='CIVIC_BOTTLE_CAPS'; Tech='TECH_LOCAL_BUSINESS'; Cost=2000; Advisor='ADVISOR_ECONOMY'; Bonus='NONE'; FreeBonus='BONUS_BOTTLE_CAPS'; NumFreeBonus=1; FreeBuilding='NONE'; GreatPeopleClass='UNITCLASS_MERCHANT'; GreatPeopleRate=5; PrereqReligion=0; BuildingNeeds=@(); Slots=@(); Outputs='BONUS_PRE_WAR_GOODS:YIELD_COMMERCE:3;BONUS_NUKA_COLA:YIELD_COMMERCE:3;BONUS_PRE_WAR_BOOZE:YIELD_COMMERCE:3'},
	@{Type='BUILDING_CAP_EXCHANGE_COUNTER'; Civic='CIVIC_BOTTLE_CAPS'; Tech='TECH_LOCAL_BUSINESS'; Cost=1000; Advisor='ADVISOR_ECONOMY'; Bonus='BONUS_BOTTLE_CAPS'; FreeBonus='NONE'; NumFreeBonus=0; FreeBuilding='NONE'; GreatPeopleClass='NONE'; GreatPeopleRate=0; PrereqReligion=0; BuildingNeeds=@(); Slots=@(@{Type='SPECIALIST_MERCHANT';Count=5},@{Type='SPECIALIST_SCAVENGER';Count=5}); Outputs='BONUS_BOTTLE_CAPS:YIELD_PRODUCTION:5'},
	@{Type='BUILDING_MINERALS_HOLDINGS_COMPANY'; Civic='CIVIC_STOCKS_AND_SHARES'; Tech='TECH_MINING_COMPANIES'; Cost=3000; Advisor='ADVISOR_ECONOMY'; Bonus='NONE'; FreeBonus='NONE'; NumFreeBonus=0; FreeBuilding='NONE'; GreatPeopleClass='NONE'; GreatPeopleRate=0; PrereqReligion=0; BuildingNeeds=@(); Slots=@(@{Type='SPECIALIST_ENGINEER';Count=10},@{Type='SPECIALIST_MERCHANT';Count=2}); Outputs='BONUS_COAL:YIELD_COMMERCE:2;BONUS_GOLD:YIELD_COMMERCE:2;BONUS_SILVER:YIELD_COMMERCE:2;BONUS_URANIUM:YIELD_COMMERCE:2'},
	@{Type='BUILDING_WASTELAND_LIVESTOCK_EXCHANGE'; Civic='CIVIC_STOCKS_AND_SHARES'; Tech='NONE'; Cost=3000; Advisor='ADVISOR_ECONOMY'; Bonus='NONE'; FreeBonus='NONE'; NumFreeBonus=0; FreeBuilding='NONE'; GreatPeopleClass='NONE'; GreatPeopleRate=0; PrereqReligion=0; BuildingNeeds=@(); Slots=@(@{Type='SPECIALIST_MERCHANT';Count=5}); Outputs='BONUS_BRAHMIN:YIELD_COMMERCE:3;BONUS_HORSE:YIELD_COMMERCE:3;BONUS_BIG_HORNER:YIELD_COMMERCE:3'},
	@{Type='BUILDING_BRAHMIN_BARONS_COMBINE'; Civic='CIVIC_STOCKS_AND_SHARES'; Tech='TECH_MINING_COMPANIES'; Cost=12000; Advisor='ADVISOR_ECONOMY'; Bonus='NONE'; FreeBonus='NONE'; NumFreeBonus=0; FreeBuilding='BUILDINGCLASS_WASTELAND_LIVESTOCK_EXCHANGE'; GreatPeopleClass='NONE'; GreatPeopleRate=0; PrereqReligion=0; BuildingNeeds=@(@{Type='BUILDINGCLASS_WASTELAND_LIVESTOCK_EXCHANGE';Count=4}); Slots=@(); Outputs=''},
	@{Type='BUILDING_LOGISTICS_CORP_OFFICE'; Civic='CIVIC_MILITARY_CONTROL'; Tech='TECH_MILITARY_OUT_POSTS'; Cost=5100; Advisor='ADVISOR_MILITARY'; Bonus='NONE'; FreeBonus='NONE'; NumFreeBonus=0; FreeBuilding='NONE'; GreatPeopleClass='NONE'; GreatPeopleRate=0; PrereqReligion=0; BuildingNeeds=@(); Slots=@(@{Type='SPECIALIST_MILITARY_TRAINER';Count=5}); Outputs='BONUS_MUNITIONS:YIELD_PRODUCTION:2;BONUS_ADVANCED_MUNITIONS:YIELD_PRODUCTION:2;BONUS_FUSION_CELLS:YIELD_PRODUCTION:2;BONUS_COMBAT_DRUGS:YIELD_PRODUCTION:2'; PowerUp=@{Combats=$landCombats; Thresholds='5,15,30,50,80,120'; Increment=0; Civic='CIVIC_MILITARY_CONTROL'; Pool=$logisticsPromos; Priorities=$priorityList}},
	@{Type='BUILDING_SUPPLY_DEPOT'; Civic='CIVIC_MILITARY_CONTROL'; Tech='TECH_MILITARY_OUT_POSTS'; Cost=5000; Advisor='ADVISOR_MILITARY'; Bonus='NONE'; FreeBonus='NONE'; NumFreeBonus=0; FreeBuilding='NONE'; GreatPeopleClass='NONE'; GreatPeopleRate=0; PrereqReligion=0; BuildingNeeds=@(); Slots=@(@{Type='SPECIALIST_MILITARY_TRAINER';Count=10}); Outputs='BONUS_MUNITIONS:YIELD_PRODUCTION:2;BONUS_ADVANCED_MUNITIONS:YIELD_PRODUCTION:2;BONUS_FUSION_CELLS:YIELD_PRODUCTION:2;BONUS_COMBAT_DRUGS:YIELD_PRODUCTION:2'},
	@{Type='BUILDING_STRATEGIC_RESERVE'; Civic='CIVIC_MILITARY_CONTROL'; Tech='TECH_MILITARY_OUT_POSTS'; Cost=12000; Advisor='ADVISOR_MILITARY'; Bonus='NONE'; FreeBonus='NONE'; NumFreeBonus=0; FreeBuilding='BUILDINGCLASS_SUPPLY_DEPOT'; GreatPeopleClass='NONE'; GreatPeopleRate=0; PrereqReligion=0; BuildingNeeds=@(@{Type='BUILDINGCLASS_SUPPLY_DEPOT';Count=4}); Slots=@(); Outputs=''},
	@{Type='BUILDING_LEGITIMATE_CURRENCY_AUTHORITY'; Civic='CIVIC_PRINTED_CURRENCY'; Tech='TECH_PRINTED_CURRENCY'; Cost=10000; Advisor='ADVISOR_ECONOMY'; Bonus='NONE'; FreeBonus='BONUS_PRINTED_CURRENCY'; NumFreeBonus=1; FreeBuilding='NONE'; GreatPeopleClass='NONE'; GreatPeopleRate=0; PrereqReligion=1; BuildingNeeds=@(@{Type='BUILDINGCLASS_CAPITOL';Count=1}); Slots=@(); Outputs='BONUS_CURRENCY_TRUST:YIELD_COMMERCE:2;BONUS_GOLD:YIELD_COMMERCE:3;BONUS_SILVER:YIELD_COMMERCE:2;BONUS_NUKA_COLA:YIELD_COMMERCE:1'},
	@{Type='BUILDING_CIRCULATION_BUREAU'; Civic='CIVIC_PRINTED_CURRENCY'; Tech='TECH_PRINTED_CURRENCY'; Cost=5000; Advisor='ADVISOR_ECONOMY'; Bonus='NONE'; FreeBonus='BONUS_CURRENCY_TRUST'; NumFreeBonus=1; FreeBuilding='NONE'; GreatPeopleClass='NONE'; GreatPeopleRate=0; PrereqReligion=1; BuildingNeeds=@(); Slots=@(); Outputs='BONUS_PRINTED_CURRENCY:YIELD_COMMERCE:5'}
)

foreach ($spec in $baseSpecs) {
	$spec.Class = "BUILDINGCLASS_$($spec.Type.Substring('BUILDING_'.Length))"
	if ($spec.Type -in @('BUILDING_WATER_STANDARD_EXCHANGE','BUILDING_STRATEGIC_RESERVE','BUILDING_LEGITIMATE_CURRENCY_AUTHORITY')) { $limit = 'national' }
	elseif ($spec.Type -eq 'BUILDING_BRAHMIN_BARONS_COMBINE') { $limit = 'world' }
	else { $limit = 'local' }
	$existing = Get-Record $buildingContainer 'BuildingInfo' $spec.Type
	if ($null -eq $existing) { Add-Record $buildingContainer (Configure-Building $buildingsDoc $buildingTemplate $spec) }
	else {
		Set-Text $existing 'GreatPeopleUnitClass' $spec.GreatPeopleClass
		Format-XmlTree $existing 2
	}
	$existingClass = Get-Record $classContainer 'BuildingClassInfo' $spec.Class
	if ($null -eq $existingClass) { Add-BuildingClass $buildingClassesDoc $classTemplate $classContainer $spec.Class $spec.Type "TXT_KEY_$($spec.Type)" $limit }
	else { Format-XmlTree $existingClass 2 }
}

$livestockExchange = Get-Record $buildingContainer 'BuildingInfo' 'BUILDING_WASTELAND_LIVESTOCK_EXCHANGE'
if ($null -ne $livestockExchange) { Set-Text $livestockExchange 'PrereqTech' 'NONE' }

foreach ($buildingType in @('BUILDING_CASH_PRINTER','BUILDING_V_CASH_PRINTING_SYSTEM')) {
	$record = Get-Record $buildingContainer 'BuildingInfo' $buildingType
	if ($null -eq $record) { continue }
	foreach ($groupName in @('PrereqAndCivics','PrereqOrCivics')) {
		$group = Get-Child $record $groupName
		if ($null -eq $group) { continue }
		foreach ($child in @($group.ChildNodes)) {
			if ($child.NodeType -eq [System.Xml.XmlNodeType]::Element -and
				$child.LocalName -eq 'Civic' -and
				$child.InnerText -eq 'CIVIC_PRINTED_CURRENCY') {
				[void]$group.RemoveChild($child)
			}
		}
	}
}

foreach ($buildingType in @('BUILDING_MILITARY_BASE','BUILDING_V_MILITARY_BASE')) {
	$record = Get-Record $buildingContainer 'BuildingInfo' $buildingType
	if ($null -eq $record) { continue }
	$before = Get-Child $record 'FreeBuilding'
	$settings = @(@('PowerUpThresholdIncrement','100'),@('PowerUpCivic','CIVIC_PROFESSIONAL_MILITARY'),@('PowerUpPromotionCivicGate','CIVIC_PROFESSIONAL_MILITARY'))
	foreach ($pair in $settings) {
		$node = Get-Child $record $pair[0]
		if ($null -eq $node) { $node = New-Element $buildingsDoc $pair[0] $pair[1] $record.NamespaceURI; [void]$record.InsertBefore($node,$before) }
		else { $node.InnerText = $pair[1] }
	}
}

$textsPath = 'Assets/XML/Text/FTTWR_FalloutWorld_CIV4GameText.xml'
$textsDoc = Load-Xml $textsPath

$civicTexts = @{
	'TXT_KEY_CIVIC_BARTER_HELP'='Barter improves Scavenger output and adds 2 Production while reducing Merchant Gold by 2. Scavenging improvements gain Food and Production, and the civic adds 25% city-count maintenance. Swap Meets and Wasteland Canteens trade connected goods and food for local yields.';
	'TXT_KEY_CIVIC_BARTER_STRATEGY'='Barter supports direct exchange and local provisioning. Scavenging improvements and Scavengers provide more Food and Production; Merchants trade some Gold for Production. A larger empire costs more to coordinate.';
	'TXT_KEY_CIVIC_BOTTLE_CAPS_HELP'='Bottle Caps shifts Scavenger output toward Commerce, retains one free specialist in each city, and improves Scavenger improvement Commerce. The Water Standard Exchange supplies caps to the trade network; Cap Exchange Counters convert connected caps into production.';
	'TXT_KEY_CIVIC_BOTTLE_CAPS_STRATEGY'='Bottle Caps treats scavenged goods as local purchasing power. Build a Water Standard Exchange and Cap Exchange Counters to turn resource-backed caps into production.';
	'TXT_KEY_CIVIC_STOCKS_AND_SHARES_HELP'='Stocks and Shares adds two trade routes and 50% corporation maintenance, with a 10 happiness penalty. It improves Merchant, Scientist, and Engineer output and adds Commerce to mines, quarries, pastures, workshops, lumbermills, and watermills.';
	'TXT_KEY_CIVIC_STOCKS_AND_SHARES_STRATEGY'='Stocks and Shares rewards a broad resource and infrastructure portfolio. Minerals Holdings Companies and Wasteland Livestock Exchanges provide local specialist capacity and resource-backed Commerce.';
	'TXT_KEY_CIVIC_MILITARY_CONTROL_HELP'='Military Control increases military production, free XP, unit support, and Great General points while reducing distance maintenance and war weariness. It adds a 20% Commerce-yield penalty, unhappiness and unhealth, and restricts foreign trade and corporations. Protectors and Military Trainers trade Commerce for Production; Trainers gain +1 XP, while settled Great Generals and Great Protectors gain +5 Production and +5 XP. Logistics Corp Offices train local land units through a curated promotion track.';
	'TXT_KEY_CIVIC_MILITARY_CONTROL_STRATEGY'='Military Control directs economic and civic capacity toward the armed forces. Logistics Corp Offices develop locally trained land units; Supply Depots and the Strategic Reserve strengthen military infrastructure.';
	'TXT_KEY_CIVIC_PRINTED_CURRENCY_HELP'='Printed Currency increases the Commerce yield by 20%, adds 10 Commerce to Towns, and adds 1 Commerce per Citizen or Politician and 2 per settled Great Politician. Unit and military support cost modifiers each rise by 100%. The Legitimate Currency Authority issues Printed Currency, and Circulation Bureaus produce Currency Trust.';
	'TXT_KEY_CIVIC_PRINTED_CURRENCY_STRATEGY'='Printed Currency expands Commerce while increasing upkeep and unit-support costs. The Legitimate Currency Authority and Circulation Bureaus establish a resource-backed currency network.'
}
foreach ($key in $civicTexts.Keys) { Add-TextRecord $textsDoc $key $civicTexts[$key] }

$buildingText = @{
BUILDING_SWAP_MEET=@('Swap Meet','A local market for exchanging salvaged goods and food.','Provides 5 Merchant and 5 Scavenger slots. Connected scrap, junk, building materials, pre-war goods, and clothing add Production; connected food resources add Food. Requires Barter and Bartering.');
BUILDING_WASTELAND_CANTEEN=@('Wasteland Canteen','A communal kitchen that turns gathered goods into meals and food into work.','Provides 5 Cook slots. Connected salvage goods add Food; connected food resources add Production. Requires Barter and Edible Yum Yums.');
BUILDING_WATER_STANDARD_EXCHANGE=@('Water Standard Exchange','A national exchange that issues water-backed Bottle Caps.','Supplies one Bottle Caps resource to the trade network, adds Commerce from connected Pre-War Goods, Nuka-Cola, and Pre-War Booze, and generates 5 Great Merchant points per turn. Requires Bottle Caps and Local Business.');
BUILDING_CAP_EXCHANGE_COUNTER=@('Cap Exchange Counter','A local counter that accepts trade-network Bottle Caps for production.','Provides 5 Merchant and 5 Scavenger slots. Each connected Bottle Caps resource adds 5 Production. Requires Bottle Caps, Local Business, and connected Bottle Caps.');
BUILDING_MINERALS_HOLDINGS_COMPANY=@('Minerals Holdings Company','An investment office for the wasteland mineral portfolio.','Provides 10 Engineer and 2 Merchant slots. Each connected Coal, Gold, Silver, or Uranium adds 2 Commerce. Requires Mining Companies and Stocks and Shares.');
BUILDING_WASTELAND_LIVESTOCK_EXCHANGE=@('Wasteland Livestock Exchange','A market for livestock and pack animals.','Provides 5 Merchant slots. Each connected Brahmin, Horse, or Big Horner adds 3 Commerce. Requires Stocks and Shares.');
BUILDING_BRAHMIN_BARONS_COMBINE=@('Brahmin Barons Combine','A national livestock combine that extends its local exchanges across the empire.','Grants a Wasteland Livestock Exchange to every city that does not already have one. Requires four Wasteland Livestock Exchanges, Mining Companies, and Stocks and Shares.');
BUILDING_LOGISTICS_CORP_OFFICE=@('Logistics Corp Office','A local command and supply office that develops trained land units.','Provides 5 Military Trainer slots and 2 Production per connected Munitions, Advanced Munitions, Fusion Cells, and Combat Drugs. Each unit combat category has a local training track with six promotion thresholds at 5, 15, 30, 50, 80, and 120 units. At a reached threshold, choose a legal Supply Network or Forward Logistics promotion for 5 Gold per required unit. Purchased promotions apply to future units trained in this city. Requires Military Control and Military Out Posts.');
BUILDING_SUPPLY_DEPOT=@('Supply Depot','A regional storehouse that turns combat supplies into local production.','Provides 10 Military Trainer slots and 2 Production per connected Munitions, Advanced Munitions, Fusion Cells, and Combat Drugs. Requires Military Control and Military Out Posts.');
BUILDING_STRATEGIC_RESERVE=@('Strategic Reserve','A national reserve that supplies each city with a Supply Depot.','Grants a Supply Depot to every city that does not already have one. Requires four Supply Depots, Military Control, and Military Out Posts.');
BUILDING_LEGITIMATE_CURRENCY_AUTHORITY=@('Legitimate Currency Authority','The capital institution that issues Printed Currency and recognizes local Currency Trust.','Supplies one Printed Currency resource to the trade network. Adds 2 Commerce per connected Currency Trust, 3 per Gold, 2 per Silver, and 1 per Nuka-Cola. Requires the National Capital, an Authority in the city, Printed Currency, and the Printed Currency civic.');
BUILDING_CIRCULATION_BUREAU=@('Circulation Bureau','A local exchange that circulates currency through an Authority-backed trust network.','Produces one Currency Trust while Printed Currency is active and adds 5 Commerce per connected Printed Currency. Requires an Authority in the city, Printed Currency technology, and the Printed Currency civic.');
}
foreach ($type in $buildingText.Keys) {
	$values = $buildingText[$type]
	Add-TextRecord $textsDoc "TXT_KEY_$type" $values[0]
	Add-TextRecord $textsDoc "TXT_KEY_${type}_PEDIA" $values[1]
	Add-TextRecord $textsDoc "TXT_KEY_${type}_STRATEGY" $values[2]
}

$resourceText = @{
	BONUS_BOTTLE_CAPS=@('Bottle Caps','Manufactured caps issued by the Water Standard Exchange.');
	BONUS_PRINTED_CURRENCY=@('Printed Currency','Nationally issued paper money from the Legitimate Currency Authority.');
	BONUS_CURRENCY_TRUST=@('Currency Trust','A local Authority-backed unit of trust in the circulating currency.')
}
foreach ($type in $resourceText.Keys) {
	Add-TextRecord $textsDoc "TXT_KEY_$type" $resourceText[$type][0]
	Add-TextRecord $textsDoc "TXT_KEY_$($type)_PEDIA" $resourceText[$type][1]
}

$promotionText = @{
	PROMOTION_SUPPLY_NETWORK_I=@('Supply Network I','Adds 10 healing in neutral territory.');
	PROMOTION_SUPPLY_NETWORK_II=@('Supply Network II','Adds another 10 healing in neutral territory.');
	PROMOTION_SUPPLY_NETWORK_III=@('Supply Network III','Adds another 10 healing in neutral territory.');
	PROMOTION_FORWARD_LOGISTICS_I=@('Forward Logistics I','Adds 10 healing in enemy territory.');
	PROMOTION_FORWARD_LOGISTICS_II=@('Forward Logistics II','Adds another 10 healing in enemy territory.');
	PROMOTION_FORWARD_LOGISTICS_III=@('Forward Logistics III','Adds another 10 healing in enemy territory.')
}
foreach ($type in $promotionText.Keys) {
	Add-TextRecord $textsDoc "TXT_KEY_$type" $promotionText[$type][0]
	Add-TextRecord $textsDoc "TXT_KEY_$($type)_PEDIA" $promotionText[$type][1]
}
Save-Xml $textsDoc $textsPath

$bonusPath = 'Assets/XML/Terrain/CIV4BonusInfos.xml'
$bonusesDoc = Load-Xml $bonusPath
$bonusContainer = Get-Child $bonusesDoc.DocumentElement 'BonusInfos'
$bonusTemplate = Get-Record $bonusContainer 'BonusInfo' 'BONUS_NUKA_COLA'
foreach ($spec in @(
	@{Type='BONUS_BOTTLE_CAPS'; Tech='TECH_LOCAL_BUSINESS'; Art='ART_DEF_BONUS_GOLD'},
	@{Type='BONUS_PRINTED_CURRENCY'; Tech='TECH_PRINTED_CURRENCY'; Art='ART_DEF_BONUS_GOLD'},
	@{Type='BONUS_CURRENCY_TRUST'; Tech='TECH_PRINTED_CURRENCY'; Art='ART_DEF_BONUS_GOLD'})) {
	$existingBonus = Get-Record $bonusContainer 'BonusInfo' $spec.Type
	if ($null -ne $existingBonus) { Format-XmlTree $existingBonus 2; continue }
	$record = $bonusTemplate.CloneNode($true)
	Set-Text $record 'Type' $spec.Type
	Set-Text $record 'Description' "TXT_KEY_$($spec.Type)"
	Set-Text $record 'Civilopedia' "TXT_KEY_$($spec.Type)_PEDIA"
	Set-Text $record 'BonusClassType' 'BONUSCLASS_GENERAL'
	Set-Text $record 'ArtDefineTag' $spec.Art
	Set-Text $record 'TechReveal' $spec.Tech
	Set-Text $record 'TechCityTrade' $spec.Tech
	foreach ($name in @('iAITradeModifier','iAIObjective','iHealth','iHappiness','iPlacementOrder','iConstAppearance','iMinAreaSize','iMinLatitude','iPlayer','iTilesPer','iMinLandPercent','iUnique','iGroupRange','iGroupRand')) {
		$node = Get-Child $record $name
		if ($null -ne $node) { $node.InnerText = '0' }
	}
	$yield = Get-Child $record 'YieldChanges'
	$yield.InnerXml = '<iYieldChange>0</iYieldChange><iYieldChange>0</iYieldChange><iYieldChange>0</iYieldChange>'
	Format-XmlTree $yield 3
	foreach ($groupName in @('TerrainBooleans','FeatureBooleans','FeatureTerrainBooleans')) {
		$group = Get-Child $record $groupName
		if ($null -ne $group) { while ($group.HasChildNodes) { [void]$group.RemoveChild($group.FirstChild) } }
	}
	Set-Text $record 'bArea' '0'; Set-Text $record 'bHills' '0'; Set-Text $record 'bFlatlands' '0';
	Set-Text $record 'bNoRiverSide' '0'; Set-Text $record 'bNormalize' '0'
	Format-XmlTree $record 2
	Add-Record $bonusContainer $record
}
Save-Xml $bonusesDoc $bonusPath

$promotionPath = 'Assets/XML/Units/CIV4PromotionInfos.xml'
$promotionsDoc = Load-Xml $promotionPath
$promotionContainer = Get-Child $promotionsDoc.DocumentElement 'PromotionInfos'
$promotionTemplate = Get-Record $promotionContainer 'PromotionInfo' 'PROMOTION_COMBAT1'
$promoSpecs = @(
	@{Type='PROMOTION_SUPPLY_NETWORK_I'; Track='supply'; Rank=1},
	@{Type='PROMOTION_SUPPLY_NETWORK_II'; Track='supply'; Rank=2},
	@{Type='PROMOTION_SUPPLY_NETWORK_III'; Track='supply'; Rank=3},
	@{Type='PROMOTION_FORWARD_LOGISTICS_I'; Track='forward'; Rank=1},
	@{Type='PROMOTION_FORWARD_LOGISTICS_II'; Track='forward'; Rank=2},
	@{Type='PROMOTION_FORWARD_LOGISTICS_III'; Track='forward'; Rank=3})
foreach ($spec in $promoSpecs) {
	$existingPromotion = Get-Record $promotionContainer 'PromotionInfo' $spec.Type
	if ($null -ne $existingPromotion) { Format-XmlTree $existingPromotion 2; continue }
	$record = $promotionTemplate.CloneNode($true)
	Set-Text $record 'Type' $spec.Type
	Set-Text $record 'Description' "TXT_KEY_$($spec.Type)"
	$trackName = 'SUPPLY_NETWORK'
	if ($spec.Track -eq 'forward') { $trackName = 'FORWARD_LOGISTICS' }
	$rankName = @('','I','II','III')[$spec.Rank - 1]
	$prerequisite = 'NONE'
	if ($spec.Rank -gt 1) { $prerequisite = "PROMOTION_${trackName}_$rankName" }
	Set-Text $record 'PromotionPrereq' $prerequisite
	Set-Text $record 'PromotionPrereqOr1' 'NONE'; Set-Text $record 'PromotionPrereqOr2' 'NONE'
	foreach ($child in $record.ChildNodes) {
		if ($child.NodeType -eq [System.Xml.XmlNodeType]::Element -and
			$child.LocalName -match '^i[A-Z]' -and $child.InnerText -match '^-?\d+$') { $child.InnerText = '0' }
	}
	Set-Text $record 'iNeutralHealChange' $(if ($spec.Track -eq 'supply') {'10'} else {'0'})
	Set-Text $record 'iEnemyHealChange' $(if ($spec.Track -eq 'forward') {'10'} else {'0'})
	$combats = Clear-Group $record 'UnitCombats'
	foreach ($combat in @('UNITCOMBAT_RECON','UNITCOMBAT_ARCHER','UNITCOMBAT_MOUNTED','UNITCOMBAT_MELEE','UNITCOMBAT_SIEGE','UNITCOMBAT_GUN','UNITCOMBAT_ARMOR','UNITCOMBAT_HELICOPTER')) {
		$entry = New-Element $promotionsDoc 'UnitCombat' $null $combats.NamespaceURI
		[void]$entry.AppendChild((New-Element $promotionsDoc 'UnitCombatType' $combat $entry.NamespaceURI))
		[void]$entry.AppendChild((New-Element $promotionsDoc 'bUnitCombat' '1' $entry.NamespaceURI))
		[void]$combats.AppendChild($entry)
	}
	Set-Text $record 'Button' 'Art/Interface/Buttons/Promotions/doctor.dds'
	Format-XmlTree $record 2
	Add-Record $promotionContainer $record
}
Save-Xml $promotionsDoc $promotionPath

Save-Xml $buildingsDoc $buildingPath
Save-Xml $buildingClassesDoc $buildingClassPath
Write-Output 'Economy civic XML, 12 buildings, three synthetic resources, and six logistics promotions written to FTTW-R Test.'
