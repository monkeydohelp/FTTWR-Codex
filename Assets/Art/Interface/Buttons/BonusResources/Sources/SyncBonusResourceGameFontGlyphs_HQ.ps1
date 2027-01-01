$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Drawing

$sourceRoot = $PSScriptRoot
$modRoot = [System.IO.Path]::GetFullPath((Join-Path $sourceRoot '..\..\..\..\..\..'))
$bonusXmlPath = Join-Path $modRoot 'Assets\XML\Terrain\CIV4BonusInfos.xml'
$artXmlPath = Join-Path $modRoot 'Assets\XML\Art\CIV4ArtDefines_Bonus.xml'
$fontRoot = Join-Path $modRoot 'Assets\Res\Fonts'
$previewRoot = Join-Path $sourceRoot 'BonusResourceHighQualityPreviews'
$glyphRoot = Join-Path $sourceRoot 'GeneratedGlyphs'
$mappingPath = Join-Path $sourceRoot 'Bonus_Resource_Glyph_Mapping.json'
$reviewPath = Join-Path $sourceRoot 'Bonus_Resource_Glyphs_500-548_Review.png'

function Read-XmlState([string]$path) {
    $bytes = [System.IO.File]::ReadAllBytes($path)
    $hasBom = $bytes.Length -ge 3 -and $bytes[0] -eq 239 -and $bytes[1] -eq 187 -and $bytes[2] -eq 191
    $offset = if ($hasBom) { 3 } else { 0 }
    $encoding = [System.Text.UTF8Encoding]::new($false)
    return [pscustomobject]@{
        Text = $encoding.GetString($bytes, $offset, $bytes.Length - $offset)
        HasBom = $hasBom
        Encoding = $encoding
        Bytes = $bytes
    }
}

function Write-XmlState([string]$path, [string]$text, [bool]$hasBom, [System.Text.Encoding]$encoding) {
    $body = $encoding.GetBytes($text)
    if ($hasBom) {
        $bytes = [byte[]]::new($body.Length + 3)
        $bytes[0] = 239; $bytes[1] = 187; $bytes[2] = 191
        [Array]::Copy($body, 0, $bytes, 3, $body.Length)
    } else {
        $bytes = $body
    }
    [System.IO.File]::WriteAllBytes($path, $bytes)
}

$code = @"
using System;
using System.Collections.Generic;

public static class BonusResourceFontTga
{
    private static void Layout(byte[] raw, out int width, out int height, out int offset, out byte descriptor)
    {
        if (raw == null || raw.Length < 18 || raw[1] != 0 || raw[2] != 2 || raw[16] != 32)
            throw new InvalidOperationException("Expected an uncompressed 32-bit true-color TGA.");
        width = raw[12] | (raw[13] << 8);
        height = raw[14] | (raw[15] << 8);
        offset = 18 + raw[0];
        descriptor = raw[17];
        if (width < 1 || height < 1 || offset + (long)width * height * 4 > raw.Length)
            throw new InvalidOperationException("Invalid or truncated TGA pixel data.");
    }

    private static int PixelOffset(int x, int y, int width, int height, int offset, byte descriptor)
    {
        int storedX = (descriptor & 0x10) != 0 ? width - 1 - x : x;
        int storedY = (descriptor & 0x20) != 0 ? y : height - 1 - y;
        return offset + (storedY * width + storedX) * 4;
    }

    private static bool IsFrame(byte[] raw, int x, int y, int width, int height, int offset, byte descriptor)
    {
        int p = PixelOffset(x, y, width, height, offset, descriptor);
        if (raw[p + 3] != 0) return false;
        bool magenta = raw[p + 2] == 255 && raw[p + 1] == 0 && raw[p] == 255;
        bool cyan = raw[p + 2] == 0 && raw[p + 1] == 255 && raw[p] == 255;
        return magenta || cyan;
    }

    public static int[][] ScanCells(byte[] raw)
    {
        int width, height, offset;
        byte descriptor;
        Layout(raw, out width, out height, out offset, out descriptor);
        bool[,] frame = new bool[height, width];
        for (int y = 0; y < height; y++)
            for (int x = 0; x < width; x++)
                frame[y, x] = IsFrame(raw, x, y, width, height, offset, descriptor);

        List<int[]> cells = new List<int[]>();
        for (int y = 0; y < height; y++)
        {
            int x = 0;
            while (x < width)
            {
                int bottom = y;
                while (bottom < height && !frame[bottom, x]) bottom++;
                if (bottom == y || bottom >= height) { x++; continue; }
                if ((x > 0 && !frame[y, x - 1]) || (y > 0 && !frame[y - 1, x])) { x++; continue; }
                int right = x + 1;
                while (right < width && !frame[y, right]) right++;
                if (right >= width) { x++; continue; }
                cells.Add(new int[] { x, y, right - 1, bottom - 1 });
                x = right + 1;
            }
        }
        return cells.ToArray();
    }

    public static int Ordinal(string fileName, int codepoint)
    {
        if (fileName == "GameFont.tga" && codepoint >= 415) return codepoint - 67;
        return codepoint - 69;
    }

    public static bool SameCells(int[][] left, int[][] right)
    {
        if (left.Length != right.Length) return false;
        for (int i = 0; i < left.Length; i++)
            for (int j = 0; j < 4; j++)
                if (left[i][j] != right[i][j]) return false;
        return true;
    }

    public static bool SameBytes(byte[] left, byte[] right)
    {
        if (left.Length != right.Length) return false;
        for (int i = 0; i < left.Length; i++) if (left[i] != right[i]) return false;
        return true;
    }

    public static void PatchCell(byte[] raw, int[] box, byte[] cellBgra)
    {
        int width, height, offset;
        byte descriptor;
        Layout(raw, out width, out height, out offset, out descriptor);
        int cellWidth = box[2] - box[0] + 1;
        int cellHeight = box[3] - box[1] + 1;
        if (cellBgra.Length != cellWidth * cellHeight * 4)
            throw new InvalidOperationException("Replacement pixels do not match the GameFont cell.");
        for (int y = 0; y < cellHeight; y++)
            for (int x = 0; x < cellWidth; x++)
            {
                int source = (y * cellWidth + x) * 4;
                int target = PixelOffset(box[0] + x, box[1] + y, width, height, offset, descriptor);
                raw[target] = cellBgra[source];
                raw[target + 1] = cellBgra[source + 1];
                raw[target + 2] = cellBgra[source + 2];
                raw[target + 3] = cellBgra[source + 3];
            }
    }

    public static int CountAlpha(byte[] pixels)
    {
        int count = 0;
        for (int i = 3; i < pixels.Length; i += 4) if (pixels[i] != 0) count++;
        return count;
    }

    public static int Validate(byte[] before, byte[] after, int[][] targetBoxes)
    {
        int width, height, offset;
        byte descriptor;
        Layout(before, out width, out height, out offset, out descriptor);
        int afterWidth, afterHeight, afterOffset;
        byte afterDescriptor;
        Layout(after, out afterWidth, out afterHeight, out afterOffset, out afterDescriptor);
        if (width != afterWidth || height != afterHeight || offset != afterOffset || descriptor != afterDescriptor)
            throw new InvalidOperationException("TGA header changed.");
        if (!SameCells(ScanCells(before), ScanCells(after)))
            throw new InvalidOperationException("GameFont framed-cell sequence changed.");
        for (int i = 0; i < offset; i++) if (before[i] != after[i]) throw new InvalidOperationException("TGA header bytes changed.");
        for (int i = before.Length - 26; i < before.Length; i++) if (before[i] != after[i]) throw new InvalidOperationException("TGA footer bytes changed.");

        HashSet<int> allowed = new HashSet<int>();
        foreach (int[] box in targetBoxes)
        {
            for (int y = box[1]; y <= box[3]; y++)
                for (int x = box[0]; x <= box[2]; x++)
                {
                    int p = PixelOffset(x, y, width, height, offset, descriptor);
                    allowed.Add(p); allowed.Add(p + 1); allowed.Add(p + 2); allowed.Add(p + 3);
                }
        }
        int differences = 0;
        for (int i = 0; i < before.Length; i++)
        {
            if (before[i] == after[i]) continue;
            if (!allowed.Contains(i)) throw new InvalidOperationException("A TGA byte outside target glyph interiors changed.");
            differences++;
        }
        return differences;
    }
}
"@
Add-Type -TypeDefinition $code

$bonusState = Read-XmlState $bonusXmlPath
$artState = Read-XmlState $artXmlPath
[xml]$bonusXml = $bonusState.Text
[xml]$artXml = $artState.Text
$bonusInfos = @($bonusXml.SelectNodes("//*[local-name()='BonusInfo']"))
$artInfos = @($artXml.SelectNodes("//*[local-name()='BonusArtInfo']"))
if ($bonusInfos.Count -ne 49) { throw "Expected 49 active BonusInfo records, found $($bonusInfos.Count)." }

$artByType = @{}
foreach ($art in $artInfos) {
    $tag = $art.SelectSingleNode("./*[local-name()='Type']").InnerText.Trim()
    $artByType[$tag] = $art
}
$rows = @()
foreach ($bonus in $bonusInfos) {
    $type = $bonus.SelectSingleNode("./*[local-name()='Type']").InnerText.Trim()
    $artType = $bonus.SelectSingleNode("./*[local-name()='ArtDefineTag']").InnerText.Trim()
    if (-not $artByType.ContainsKey($artType)) { throw ("Missing BonusArtInfo for {0}: {1}" -f $type,$artType) }
    $index = [int]$artByType[$artType].SelectSingleNode("./*[local-name()='FontButtonIndex']").InnerText.Trim()
    $rows += [pscustomobject]@{ BonusType = $type; ArtType = $artType; OldIndex = $index }
}
if (@($rows.ArtType | Sort-Object -Unique).Count -ne 49) { throw 'Expected 49 unique active art tags before assigning unique glyph slots.' }

$indexByBonus = @{}
$used = [System.Collections.Generic.HashSet[int]]::new()
$indexByBonus['BONUS_FAITH'] = 10
[void]$used.Add(10)
$indexByBonus['BONUS_FUSION_CELLS'] = 24
[void]$used.Add(24)
$pending = [System.Collections.Generic.List[object]]::new()
foreach ($row in $rows) {
    if ($row.BonusType -eq 'BONUS_FAITH' -or $row.BonusType -eq 'BONUS_FUSION_CELLS') { continue }
    if ($row.OldIndex -ge 0 -and $row.OldIndex -le 48 -and $used.Add($row.OldIndex)) {
        $indexByBonus[$row.BonusType] = $row.OldIndex
    } else {
        $pending.Add($row)
    }
}
$free = [System.Collections.Generic.List[int]]::new()
for ($i = 0; $i -le 48; $i++) { if (-not $used.Contains($i)) { $free.Add($i) } }
if ($free.Count -lt $pending.Count) { throw 'Not enough unique FontButtonIndex values for all active bonuses.' }
for ($i = 0; $i -lt $pending.Count; $i++) {
    $indexByBonus[$pending[$i].BonusType] = $free[$i]
}
if ($indexByBonus.Count -ne 49 -or @($indexByBonus.Values | Sort-Object -Unique).Count -ne 49) {
    throw 'Failed to assign 49 unique FontButtonIndex values.'
}

$indexByArt = @{}
foreach ($row in $rows) { $indexByArt[$row.ArtType] = [int]$indexByBonus[$row.BonusType] }
$script:matchedActiveArt = 0
$artEvaluator = [System.Text.RegularExpressions.MatchEvaluator]{
    param($match)
    $block = $match.Value
    $typeMatch = [regex]::Match($block, '<Type>\s*([^<]+?)\s*</Type>')
    if (-not $typeMatch.Success) { throw 'BonusArtInfo block has no Type.' }
    $artType = $typeMatch.Groups[1].Value.Trim()
    if (-not $indexByArt.ContainsKey($artType)) { return $block }
    $fontFields = [regex]::Matches($block, '<FontButtonIndex>\s*[^<]*\s*</FontButtonIndex>')
    if ($fontFields.Count -ne 1) { throw "Expected one FontButtonIndex in $artType." }
    $script:matchedActiveArt++
    $index = $indexByArt[$artType]
    return [regex]::Replace($block, '<FontButtonIndex>\s*[^<]*\s*</FontButtonIndex>', "<FontButtonIndex>$index</FontButtonIndex>", 1)
}
$artText = [regex]::Replace($artState.Text, '(?s)<BonusArtInfo\b[^>]*>.*?</BonusArtInfo>', $artEvaluator)
if ($script:matchedActiveArt -ne 49) { throw "Expected to update 49 active art definitions, found $script:matchedActiveArt." }
[xml]$updatedArtXml = $artText
$updatedArtByType = @{}
foreach ($art in $updatedArtXml.SelectNodes("//*[local-name()='BonusArtInfo']")) {
    $tag = $art.SelectSingleNode("./*[local-name()='Type']").InnerText.Trim()
    $updatedArtByType[$tag] = $art
}
$activeIndices = @()
foreach ($row in $rows) {
    $activeIndices += [int]$updatedArtByType[$row.ArtType].SelectSingleNode("./*[local-name()='FontButtonIndex']").InnerText.Trim()
}
if (@($activeIndices | Sort-Object -Unique).Count -ne 49 -or ($activeIndices | Measure-Object -Minimum).Minimum -ne 0 -or ($activeIndices | Measure-Object -Maximum).Maximum -ne 48) {
    throw 'Updated active FontButtonIndex values are not the unique 0..48 range.'
}

$fontNames = @('GameFont.tga', 'GameFont_75.tga')
$originalByFont = @{}
$candidateByFont = @{}
$cellsByFont = @{}
$boxesByFont = @{}
$targetBoxesByFont = @{}
foreach ($fontName in $fontNames) {
    $path = Join-Path $fontRoot $fontName
    $original = [System.IO.File]::ReadAllBytes($path)
    $cells = [BonusResourceFontTga]::ScanCells($original)
    $anchorIndex = [BonusResourceFontTga]::Ordinal($fontName, 357)
    $anchor = $cells[$anchorIndex]
    $expectedX = if ($fontName -eq 'GameFont.tga') { 704 } else { 544 }
    $expectedY = if ($fontName -eq 'GameFont.tga') { 135 } else { 107 }
    if ($anchor[0] -ne $expectedX -or $anchor[1] -ne $expectedY) {
        throw "Unexpected $fontName cell mapping at CP357: $($anchor[0]),$($anchor[1])"
    }
    $originalByFont[$fontName] = $original
    $cellsByFont[$fontName] = $cells
    $candidateByFont[$fontName] = [byte[]]$original.Clone()
    $boxMap = @{}
    $targets = [System.Collections.Generic.List[int[]]]::new()
    foreach ($row in $rows) {
        $codepoint = 500 + [int]$indexByBonus[$row.BonusType]
        $ordinal = [BonusResourceFontTga]::Ordinal($fontName, $codepoint)
        if ($ordinal -lt 0 -or $ordinal -ge $cells.Length) { throw "$fontName lacks a framed cell for CP$codepoint." }
        $box = $cells[$ordinal]
        $cellWidth = $box[2] - $box[0] + 1
        $cellHeight = $box[3] - $box[1] + 1
        $expectedSize = if ($fontName -eq 'GameFont.tga') { '21x20' } else { '16x16' }
        if ($cellWidth -ne $(if ($fontName -eq 'GameFont.tga') { 21 } else { 16 }) -or $cellHeight -ne $(if ($fontName -eq 'GameFont.tga') { 20 } else { 16 })) {
            throw "Unexpected $fontName cell size $cellWidth x $cellHeight at CP$codepoint."
        }
        $boxMap[$row.BonusType] = $box
        $targets.Add($box)
    }
    $boxesByFont[$fontName] = $boxMap
    $targetBoxesByFont[$fontName] = $targets.ToArray()
}

$glyphMap = @{}
New-Item -ItemType Directory -Force -Path $glyphRoot | Out-Null
foreach ($row in $rows) {
    $type = $row.BonusType
    $previewPath = Join-Path $previewRoot ($type + '_64_preview.png')
    if (-not (Test-Path -LiteralPath $previewPath -PathType Leaf)) { throw "Missing 64px glyph source: $previewPath" }
    $source = [System.Drawing.Bitmap]::FromFile($previewPath)
    if ($source.Width -ne 64 -or $source.Height -ne 64) { $source.Dispose(); throw "Unexpected source size for $type." }
    $glyph = [System.Drawing.Bitmap]::new(16, 16, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $graphics = [System.Drawing.Graphics]::FromImage($glyph)
    $graphics.Clear([System.Drawing.Color]::Transparent)
    $graphics.CompositingMode = [System.Drawing.Drawing2D.CompositingMode]::SourceCopy
    $graphics.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $graphics.PixelOffsetMode = [System.Drawing.Drawing2D.PixelOffsetMode]::HighQuality
    $graphics.DrawImage($source, [System.Drawing.Rectangle]::new(0, 0, 16, 16), [System.Drawing.Rectangle]::new(0, 0, 64, 64), [System.Drawing.GraphicsUnit]::Pixel)
    $graphics.Dispose()
    $source.Dispose()

    $glyphBgra = [byte[]]::new(16 * 16 * 4)
    for ($y = 0; $y -lt 16; $y++) {
        for ($x = 0; $x -lt 16; $x++) {
            $pixel = $glyph.GetPixel($x, $y)
            $p = ($y * 16 + $x) * 4
            $glyphBgra[$p] = $pixel.B
            $glyphBgra[$p + 1] = $pixel.G
            $glyphBgra[$p + 2] = $pixel.R
            $glyphBgra[$p + 3] = $pixel.A
        }
    }
    if ([BonusResourceFontTga]::CountAlpha($glyphBgra) -eq 0) { $glyph.Dispose(); throw "Empty glyph source for $type." }
    $codepoint = 500 + [int]$indexByBonus[$type]
    $glyphPath = Join-Path $glyphRoot ("Glyph_{0}_{1}.png" -f $codepoint, $type.Replace('BONUS_', ''))
    $glyph.Save($glyphPath, [System.Drawing.Imaging.ImageFormat]::Png)
    $glyphMap[$type] = [pscustomobject]@{ Bitmap = $glyph; Bgra = $glyphBgra; Codepoint = $codepoint; PreviewPath = $previewPath; GlyphPath = $glyphPath }
}

foreach ($fontName in $fontNames) {
    $candidate = $candidateByFont[$fontName]
    foreach ($row in $rows) {
        $glyphBytes = $glyphMap[$row.BonusType].Bgra
        $box = $boxesByFont[$fontName][$row.BonusType]
        $cellWidth = $box[2] - $box[0] + 1
        $cellHeight = $box[3] - $box[1] + 1
        $cellBytes = [byte[]]::new($cellWidth * $cellHeight * 4)
        $left = [int][Math]::Floor(($cellWidth - 16) / 2)
        $top = [int][Math]::Floor(($cellHeight - 16) / 2)
        for ($y = 0; $y -lt 16; $y++) {
            for ($x = 0; $x -lt 16; $x++) {
                $from = ($y * 16 + $x) * 4
                $to = (($top + $y) * $cellWidth + $left + $x) * 4
                [Array]::Copy($glyphBytes, $from, $cellBytes, $to, 4)
            }
        }
        [BonusResourceFontTga]::PatchCell($candidate, $box, $cellBytes)
    }
    $changed = [BonusResourceFontTga]::Validate($originalByFont[$fontName], $candidate, $targetBoxesByFont[$fontName])
    $candidateByFont[$fontName] = $candidate
    Write-Output "$fontName candidate verified: $changed changed bytes in 49 target cell interiors."
}

$stamp = Get-Date -Format 'yyyyMMdd-HHmmss'
$backupRoot = Join-Path $modRoot ("_CodexBackups\BonusResourceGameFont-HQ-{0}" -f $stamp)
New-Item -ItemType Directory -Force -Path $backupRoot | Out-Null
Copy-Item -LiteralPath $bonusXmlPath -Destination (Join-Path $backupRoot 'CIV4BonusInfos.xml')
Copy-Item -LiteralPath $artXmlPath -Destination (Join-Path $backupRoot 'CIV4ArtDefines_Bonus.xml')
foreach ($fontName in $fontNames) {
    Copy-Item -LiteralPath (Join-Path $fontRoot $fontName) -Destination (Join-Path $backupRoot $fontName)
    if (-not [BonusResourceFontTga]::SameBytes($originalByFont[$fontName], [System.IO.File]::ReadAllBytes((Join-Path $backupRoot $fontName)))) {
        throw "Backup verification failed for $fontName."
    }
}

try {
    Write-XmlState $artXmlPath $artText $artState.HasBom $artState.Encoding
    foreach ($fontName in $fontNames) {
        [System.IO.File]::WriteAllBytes((Join-Path $fontRoot $fontName), $candidateByFont[$fontName])
    }
    foreach ($fontName in $fontNames) {
        $final = [System.IO.File]::ReadAllBytes((Join-Path $fontRoot $fontName))
        if (-not [BonusResourceFontTga]::SameBytes($candidateByFont[$fontName], $final)) { throw "Read-back mismatch for $fontName." }
        [void][BonusResourceFontTga]::Validate($originalByFont[$fontName], $final, $targetBoxesByFont[$fontName])
    }
    [xml]$finalArt = Get-Content -LiteralPath $artXmlPath -Raw
    $finalMap = @{}
    foreach ($node in $finalArt.SelectNodes("//*[local-name()='BonusArtInfo']")) {
        $tag = $node.SelectSingleNode("./*[local-name()='Type']").InnerText.Trim()
        $finalMap[$tag] = [int]$node.SelectSingleNode("./*[local-name()='FontButtonIndex']").InnerText.Trim()
    }
    foreach ($row in $rows) {
        if ($finalMap[$row.ArtType] -ne $indexByBonus[$row.BonusType]) { throw "Art XML read-back mismatch for $($row.BonusType)." }
    }
} catch {
    Write-XmlState $artXmlPath $artState.Text $artState.HasBom $artState.Encoding
    foreach ($fontName in $fontNames) {
        [System.IO.File]::WriteAllBytes((Join-Path $fontRoot $fontName), $originalByFont[$fontName])
    }
    throw
}

$glyphEntries = @()
foreach ($row in $rows) {
    $fontIndex = [int]$indexByBonus[$row.BonusType]
    $codepoint = 500 + $fontIndex
    $largeMap = $boxesByFont['GameFont.tga']
    $smallMap = $boxesByFont['GameFont_75.tga']
    $largeBox = $largeMap[$row.BonusType]
    $smallBox = $smallMap[$row.BonusType]
    $largeX = [int]$largeBox[0]; $largeY = [int]$largeBox[1]
    $largeW = [int]$largeBox[2] - $largeX + 1; $largeH = [int]$largeBox[3] - $largeY + 1
    $smallX = [int]$smallBox[0]; $smallY = [int]$smallBox[1]
    $smallW = [int]$smallBox[2] - $smallX + 1; $smallH = [int]$smallBox[3] - $smallY + 1
    $glyphEntries += [pscustomobject]@{
        codepoint = $codepoint
        font_button_index = $fontIndex
        bonus_types = @($row.BonusType)
        art_types = @($row.ArtType)
        button_source_path = "Art/Interface/Buttons/BonusResources/BonusButtonArt/$($row.BonusType)_64.dds"
        gamefont_cell_interior = @($largeX, $largeY, $largeW, $largeH)
        gamefont_75_cell_interior = @($smallX, $smallY, $smallW, $smallH)
    }
}
$manifest = [pscustomobject]@{
    mod = 'FTTW-R Test'
    source_atlas = 'Assets/Art/Interface/Buttons/BonusResources/BonusButtonArt/*_64.dds'
    font_codepoint_base = 500
    unique_glyph_count = 49
    bonus_type_count = 49
    assigned_codepoint_range = @(500, 548)
    unused_font_indices_preserved = @()
    glyphs = $glyphEntries
}
$manifest | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $mappingPath -Encoding UTF8

$sheet = [System.Drawing.Bitmap]::new(7 * 150, 7 * 98, [System.Drawing.Imaging.PixelFormat]::Format32bppArgb)
$g = [System.Drawing.Graphics]::FromImage($sheet)
$g.Clear([System.Drawing.Color]::FromArgb(18, 28, 22))
$g.InterpolationMode = [System.Drawing.Drawing2D.InterpolationMode]::NearestNeighbor
$font = [System.Drawing.Font]::new('Arial', 11, [System.Drawing.FontStyle]::Regular, [System.Drawing.GraphicsUnit]::Pixel)
$labelBrush = [System.Drawing.SolidBrush]::new([System.Drawing.Color]::FromArgb(230, 240, 230))
$fmt = [System.Drawing.StringFormat]::new()
$fmt.Alignment = [System.Drawing.StringAlignment]::Center
foreach ($row in $rows) {
    $i = [int]$indexByBonus[$row.BonusType]
    $x = ($i % 7) * 150
    $y = [int][Math]::Floor($i / 7) * 98
    $bitmap = $glyphMap[$row.BonusType].Bitmap
    $g.DrawImage($bitmap, $x + 43, $y + 4, 64, 64)
    $label = "{0} {1}" -f (500 + $i), $row.BonusType.Replace('BONUS_', '')
    $labelRect = [System.Drawing.RectangleF]::new([single]$x, [single]($y + 70), [single]150, [single]22)
    $g.DrawString($label, $font, $labelBrush, $labelRect, $fmt)
}
$sheet.Save($reviewPath, [System.Drawing.Imaging.ImageFormat]::Png)
$fmt.Dispose(); $labelBrush.Dispose(); $font.Dispose(); $g.Dispose(); $sheet.Dispose()
foreach ($entry in $glyphMap.Values) { $entry.Bitmap.Dispose() }

$buttonNotePath = Join-Path $sourceRoot 'BonusResource_Button_Art_Implementation.md'
$buttonNote = [System.IO.File]::ReadAllText($buttonNotePath)
$oldSentence = '- Kept existing map model references, scale values, and FontButtonIndex values. GameFont atlases were not changed.'
$newSentence = '- Kept existing map model references and scale values. Assigned unique FontButtonIndex values to all 49 active bonuses and synchronized both GameFont atlases from their matching 64px button art.'
if ($buttonNote.Contains($oldSentence)) {
    $buttonNote = $buttonNote.Replace($oldSentence, $newSentence)
} elseif (-not $buttonNote.Contains($newSentence)) {
    throw 'Could not update the implementation note GameFont status.'
}
[System.IO.File]::WriteAllText($buttonNotePath, $buttonNote, [System.Text.UTF8Encoding]::new($false))

$engineeringPath = Join-Path $sourceRoot 'BonusResource_Glyph_Engineering_Note.md'
$engineering = [System.IO.File]::ReadAllText($engineeringPath)
$sectionTitle = '## Full 49-resource high-quality GameFont sync'
if (-not $engineering.Contains($sectionTitle)) {
    $section = @"

$sectionTitle

- Active bonus FontButtonIndex values are unique across 0-48, mapping one-to-one to CP500-548.
- Faith uses CP510 and Fusion Cells uses CP524; all other active resources use their own unique glyph slots.
- Both GameFont atlases were rebuilt from the matching 64px resource button previews.
- Static checks confirm the TGA header/footer and framed-cell sequence are unchanged, and pixel differences are confined to the 49 target cell interiors in each atlas.
- Pre-edit XML and atlas copies are preserved in \`_CodexBackups/BonusResourceGameFont-HQ-$stamp\`.
- Runtime status: pending the user's in-game review.
"@
    [System.IO.File]::AppendAllText($engineeringPath, $section, [System.Text.UTF8Encoding]::new($false))
}
Write-Output "Synchronized 49 unique GameFont resource glyphs. Backup: $backupRoot"
Write-Output "Mapping: $mappingPath"
Write-Output "Glyph review: $reviewPath"