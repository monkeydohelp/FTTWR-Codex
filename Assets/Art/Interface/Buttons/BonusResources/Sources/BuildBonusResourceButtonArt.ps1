param(
    [switch]$Wire,
    [switch]$ReplaceExisting
)
$ErrorActionPreference = 'Stop'
$sourceRoot = $PSScriptRoot
$bonusRoot = [System.IO.Path]::GetFullPath((Join-Path $sourceRoot '..'))
$modRoot = [System.IO.Path]::GetFullPath((Join-Path $sourceRoot '..\..\..\..\..\..'))
$extractor = Join-Path $sourceRoot 'ExtractBonusButtonSources.py'
$manifestPath = Join-Path $sourceRoot 'BonusButtonSourceManifest.json'
$buttonRoot = Join-Path $bonusRoot 'BonusButtonArt'
$previewRoot = Join-Path $sourceRoot 'BonusButtonPreviews'
$manifestCsv = Join-Path $sourceRoot 'BONUS_RESOURCE_BUTTON_ART_IMPLEMENTATION.csv'
$artXmlPath = Join-Path $modRoot 'Assets\XML\Art\CIV4ArtDefines_Bonus.xml'
$blenderPath = 'C:\Program Files\Blender Foundation\Blender 5.1\blender.exe'

if (-not (Test-Path -LiteralPath $blenderPath -PathType Leaf)) { throw "Blender not found: $blenderPath" }
& $blenderPath -b --python $extractor
if ($LASTEXITCODE -ne 0) { throw "Blender source extraction failed with exit code $LASTEXITCODE." }

$manifest = Get-Content -LiteralPath $manifestPath -Raw | ConvertFrom-Json
if ($manifest.active_art_type_count -ne 35 -or $manifest.active_bonus_type_count -ne 49) {
    throw "Unexpected active bonus scope: $($manifest.active_art_type_count) art types / $($manifest.active_bonus_type_count) bonus types."
}
New-Item -ItemType Directory -Force -Path $buttonRoot,$previewRoot | Out-Null

$existing = @()
foreach ($entry in $manifest.entries) {
    foreach ($size in @(64,128)) {
        $dds = Join-Path $buttonRoot ("{0}_{1}.dds" -f $entry.stem,$size)
        $png = Join-Path $previewRoot ("{0}_{1}_preview.png" -f $entry.stem,$size)
        foreach ($path in @($dds,$png)) { if (Test-Path -LiteralPath $path -PathType Leaf) { $existing += $path } }
    }
}
if ($existing.Count -gt 0 -and -not $ReplaceExisting) {
    throw "Existing bonus button outputs found. Rebuild only with -ReplaceExisting."
}
if ($existing.Count -gt 0) {
    $backupDir = Join-Path $modRoot ("_CodexBackups\BonusResourceButtons-PreTransparent-{0}" -f (Get-Date -Format 'yyyyMMdd-HHmmss'))
    $backupArt = Join-Path $backupDir 'BonusButtonArt'
    $backupPreviews = Join-Path $backupDir 'BonusButtonPreviews'
    New-Item -ItemType Directory -Force -Path $backupArt,$backupPreviews | Out-Null
    foreach ($path in $existing) {
        $name = [System.IO.Path]::GetFileName($path)
        if ($path -like "$buttonRoot\*") { Copy-Item -LiteralPath $path -Destination (Join-Path $backupArt $name) }
        else { Copy-Item -LiteralPath $path -Destination (Join-Path $backupPreviews $name) }
    }
    Write-Output "Preserved prior bordered outputs in $backupDir"
}

$cs = @"
using System;
using System.Drawing;
using System.Drawing.Imaging;
using System.IO;
using System.Runtime.InteropServices;
public static class BonusButtonDds {
    private struct RGB { public int R, G, B; public RGB(int r,int g,int b){R=r;G=g;B=b;} }
    public static Bitmap MakeButton(string path, int size) {
        using (Bitmap loaded = new Bitmap(path)) {
        using (Bitmap source = new Bitmap(loaded.Width,loaded.Height,PixelFormat.Format32bppArgb)) {
            using (Graphics g = Graphics.FromImage(source)) { g.Clear(Color.Transparent); g.CompositingMode=System.Drawing.Drawing2D.CompositingMode.SourceCopy; g.DrawImage(loaded,0,0,loaded.Width,loaded.Height); }
            Rectangle all = new Rectangle(0,0,source.Width,source.Height);
            BitmapData data = source.LockBits(all,ImageLockMode.ReadOnly,PixelFormat.Format32bppArgb);
            int stride=data.Stride; byte[] raw=new byte[Math.Abs(stride)*source.Height]; Marshal.Copy(data.Scan0,raw,0,raw.Length); source.UnlockBits(data);
            int left=source.Width, top=source.Height, right=-1, bottom=-1;
            for(int y=0;y<source.Height;y++) for(int x=0;x<source.Width;x++) { int a=raw[y*stride+x*4+3]; if(a>=32){if(x<left)left=x;if(y<top)top=y;if(x>right)right=x;if(y>bottom)bottom=y;} }
            if(right<left || bottom<top) throw new InvalidDataException("Source contains no visible pixels: "+path);
            int bw=right-left+1, bh=bottom-top+1, max=size-4;
            double scale=Math.Min((double)max/bw,(double)max/bh);
            int dw=Math.Max(1,(int)Math.Round(bw*scale)), dh=Math.Max(1,(int)Math.Round(bh*scale));
            Bitmap result = new Bitmap(size,size,PixelFormat.Format32bppArgb);
            using(Graphics g=Graphics.FromImage(result)) {
                g.Clear(Color.Transparent); g.CompositingMode=System.Drawing.Drawing2D.CompositingMode.SourceCopy;
                g.InterpolationMode=System.Drawing.Drawing2D.InterpolationMode.HighQualityBicubic;
                g.PixelOffsetMode=System.Drawing.Drawing2D.PixelOffsetMode.HighQuality;
                g.DrawImage(source,new Rectangle((size-dw)/2,(size-dh)/2,dw,dh),new Rectangle(left,top,bw,bh),GraphicsUnit.Pixel);
            }
            return result;
        }}
    }
    private static int RGB565(RGB c){return ((c.R>>3)<<11)|((c.G>>2)<<5)|(c.B>>3);}
    private static RGB Expand565(int v){int r=(v>>11)&31,g=(v>>5)&63,b=v&31;return new RGB((r<<3)|(r>>2),(g<<2)|(g>>4),(b<<3)|(b>>2));}
    private static void WriteU32(byte[] b,int o,uint v){b[o]=(byte)v;b[o+1]=(byte)(v>>8);b[o+2]=(byte)(v>>16);b[o+3]=(byte)(v>>24);}
    private static void WriteU16(byte[] b,int o,ushort v){b[o]=(byte)v;b[o+1]=(byte)(v>>8);}
    public static byte[] Encode(Bitmap image){
        if(image.Width!=64 && image.Width!=128) throw new ArgumentException("Button width must be 64 or 128.");
        if(image.Width!=image.Height) throw new ArgumentException("Button must be square.");
        int size=image.Width, blocksPerSide=size/4, blockBytes=blocksPerSide*blocksPerSide*16;
        BitmapData data=image.LockBits(new Rectangle(0,0,size,size),ImageLockMode.ReadOnly,PixelFormat.Format32bppArgb);
        int stride=data.Stride; byte[] raw=new byte[Math.Abs(stride)*size]; Marshal.Copy(data.Scan0,raw,0,raw.Length); image.UnlockBits(data);
        byte[] output=new byte[128+blockBytes]; output[0]=(byte)'D';output[1]=(byte)'D';output[2]=(byte)'S';output[3]=(byte)' ';
        WriteU32(output,4,124); WriteU32(output,8,0x00081007); WriteU32(output,12,(uint)size); WriteU32(output,16,(uint)size); WriteU32(output,20,(uint)blockBytes);
        WriteU32(output,76,32); WriteU32(output,80,4); WriteU32(output,84,0x33545844); WriteU32(output,108,0x1000);
        int outPos=128;
        for(int by=0;by<size;by+=4) for(int bx=0;bx<size;bx+=4){
            RGB[] pix=new RGB[16]; byte[] alpha=new byte[16]; int n=0;
            for(int y=0;y<4;y++) for(int x=0;x<4;x++){int p=(by+y)*stride+(bx+x)*4; pix[n]=new RGB(raw[p+2],raw[p+1],raw[p]); alpha[n]=raw[p+3]; n++;}
            ulong abits=0; for(int i=0;i<16;i++) abits |= (ulong)((alpha[i]*15+127)/255) << (4*i);
            for(int i=0;i<8;i++) output[outPos++]=(byte)(abits>>(8*i));
            RGB[] unique=new RGB[16]; int uniqueCount=0;
            for(int i=0;i<16;i++){bool found=false;for(int j=0;j<uniqueCount;j++)if(unique[j].R==pix[i].R&&unique[j].G==pix[i].G&&unique[j].B==pix[i].B){found=true;break;}if(!found)unique[uniqueCount++]=pix[i];}
            RGB hi=unique[0],lo=unique[0]; long best=-1;
            for(int i=0;i<uniqueCount;i++)for(int j=0;j<uniqueCount;j++){long dr=unique[i].R-unique[j].R,dg=unique[i].G-unique[j].G,db=unique[i].B-unique[j].B;long d=dr*dr+dg*dg+db*db;if(d>best){best=d;hi=unique[i];lo=unique[j];}}
            if(hi.R+hi.G+hi.B < lo.R+lo.G+lo.B){RGB t=hi;hi=lo;lo=t;}
            ushort c0=(ushort)RGB565(hi), c1=(ushort)RGB565(lo);
            if(c0<=c1){ushort t=c0;c0=c1;c1=t;RGB q=hi;hi=lo;lo=q;}
            RGB p0=Expand565(c0),p1=Expand565(c1); RGB[] palette=new RGB[4];palette[0]=p0;palette[1]=p1;palette[2]=new RGB((2*p0.R+p1.R)/3,(2*p0.G+p1.G)/3,(2*p0.B+p1.B)/3);palette[3]=new RGB((p0.R+2*p1.R)/3,(p0.G+2*p1.G)/3,(p0.B+2*p1.B)/3);
            uint selectors=0;
            for(int i=0;i<16;i++){int chosen=0;long dBest=long.MaxValue;for(int j=0;j<4;j++){long dr=pix[i].R-palette[j].R,dg=pix[i].G-palette[j].G,db=pix[i].B-palette[j].B;long d=dr*dr+dg*dg+db*db;if(d<dBest){dBest=d;chosen=j;}}selectors|=(uint)chosen<<(2*i);}
            WriteU16(output,outPos,c0);WriteU16(output,outPos+2,c1);WriteU32(output,outPos+4,selectors);outPos+=8;
        }
        return output;
    }
}
"@
$drawingAssembly = [System.Drawing.Bitmap].Assembly.Location
$gdiAssembly = Join-Path (Split-Path $drawingAssembly -Parent) 'System.Private.Windows.GdiPlus.dll'
$coreAssembly = Join-Path (Split-Path $drawingAssembly -Parent) 'System.Private.Windows.Core.dll'
$drawingPrimitives = [System.Drawing.Color].Assembly.Location
Add-Type -TypeDefinition $cs -ReferencedAssemblies @($drawingAssembly,$gdiAssembly,$coreAssembly,$drawingPrimitives)

$csvRows = @()
foreach ($entry in $manifest.entries) {
    $sourcePng = Join-Path $modRoot ($entry.source_png -replace '/', '\')
    if (-not (Test-Path -LiteralPath $sourcePng -PathType Leaf)) { throw "Missing extracted source PNG: $sourcePng" }
    foreach ($size in @(64,128)) {
        $button = [BonusButtonDds]::MakeButton($sourcePng,$size)
        $previewPath = Join-Path $previewRoot ("{0}_{1}_preview.png" -f $entry.stem,$size)
        $ddsPath = Join-Path $buttonRoot ("{0}_{1}.dds" -f $entry.stem,$size)
        $button.Save($previewPath,[System.Drawing.Imaging.ImageFormat]::Png)
        [System.IO.File]::WriteAllBytes($ddsPath,[BonusButtonDds]::Encode($button))
        $button.Dispose()
        $bytes = [System.IO.File]::ReadAllBytes($ddsPath)
        $expectedLength = if ($size -eq 64) { 4224 } else { 16512 }
        if ($bytes.Length -ne $expectedLength -or [Text.Encoding]::ASCII.GetString($bytes,84,4) -ne 'DXT3') {
            throw "Generated DDS format check failed: $ddsPath"
        }
        if ([BitConverter]::ToUInt32($bytes,12) -ne $size -or [BitConverter]::ToUInt32($bytes,16) -ne $size) {
            throw "Generated DDS dimension check failed: $ddsPath"
        }
    }
    $cell = if ($entry.source_cell_1_based) { "$($entry.source_cell_1_based[0]),$($entry.source_cell_1_based[1])" } else { 'Direct DDS source' }
    $csvRows += [pscustomobject]@{
        ArtType = $entry.art_type
        BonusTypes = ($entry.bonus_types -join ';')
        SourceCell = $cell
        SourcePNG = $entry.source_png
        BackgroundPixelsRemoved = $entry.background_pixels_removed
        Button64 = "Art/Interface/Buttons/BonusResources/BonusButtonArt/$($entry.stem)_64.dds"
        Button128 = "Art/Interface/Buttons/BonusResources/BonusButtonArt/$($entry.stem)_128.dds"
    }
}
$csvRows | Export-Csv -LiteralPath $manifestCsv -NoTypeInformation -Encoding UTF8

if ($Wire) {
    $originalBytes = [System.IO.File]::ReadAllBytes($artXmlPath)
    $hadBom = $originalBytes.Length -ge 3 -and $originalBytes[0] -eq 239 -and $originalBytes[1] -eq 187 -and $originalBytes[2] -eq 191
    $utf8 = New-Object System.Text.UTF8Encoding($false)
    $start = if ($hadBom) { 3 } else { 0 }
    $xmlText = $utf8.GetString($originalBytes,$start,$originalBytes.Length-$start)
    $pathByType = @{}
    foreach ($entry in $manifest.entries) {
        $pathByType[$entry.art_type] = "Art/Interface/Buttons/BonusResources/BonusButtonArt/$($entry.stem)_64.dds"
    }
    $script:changedButtonCount = 0
    $evaluator = [System.Text.RegularExpressions.MatchEvaluator]{
        param($match)
        $block = $match.Value
        $typeMatch = [regex]::Match($block,'<Type>\s*([^<]+?)\s*</Type>')
        if (-not $typeMatch.Success) { throw 'BonusArtInfo block has no Type.' }
        $artType = $typeMatch.Groups[1].Value.Trim()
        if (-not $pathByType.ContainsKey($artType)) { return $block }
        if ([regex]::Matches($block,'<Button>.*?</Button>').Count -ne 1) {
            throw "BonusArtInfo button count is not one: $artType"
        }
        $replacement = "<Button>$($pathByType[$artType])</Button>"
        $script:changedButtonCount++
        return [regex]::Replace($block,'<Button>.*?</Button>',$replacement,1)
    }
    $newText = [regex]::Replace($xmlText,'(?s)<BonusArtInfo\b[^>]*>.*?</BonusArtInfo>',$evaluator)
    if ($script:changedButtonCount -ne $manifest.active_art_type_count) {
        throw "Expected to wire $($manifest.active_art_type_count) art definitions, changed $script:changedButtonCount."
    }
    $backupDir = Join-Path $modRoot ("_CodexBackups\BonusResourceButtons-{0}" -f (Get-Date -Format 'yyyyMMdd-HHmmss'))
    New-Item -ItemType Directory -Force -Path $backupDir | Out-Null
    $backupPath = Join-Path $backupDir 'CIV4ArtDefines_Bonus.xml'
    Copy-Item -LiteralPath $artXmlPath -Destination $backupPath
    $newBody = $utf8.GetBytes($newText)
    if ($hadBom) {
        $outBytes = New-Object byte[] ($newBody.Length+3)
        $outBytes[0]=239; $outBytes[1]=187; $outBytes[2]=191
        [Array]::Copy($newBody,0,$outBytes,3,$newBody.Length)
    } else { $outBytes = $newBody }
    [System.IO.File]::WriteAllBytes($artXmlPath,$outBytes)
    $written = [System.IO.File]::ReadAllBytes($artXmlPath)
    $skip = if ($hadBom) { 3 } else { 0 }
    [xml]$parsed = $utf8.GetString($written,$skip,$written.Length-$skip)
    foreach ($entry in $manifest.entries) {
        $art = $parsed.SelectNodes("//*[local-name()='BonusArtInfo']") | Where-Object { $_.SelectSingleNode("./*[local-name()='Type']").InnerText -eq $entry.art_type }
        if (-not $art -or $art.SelectSingleNode("./*[local-name()='Button']").InnerText -ne $pathByType[$entry.art_type]) {
            throw "Written XML reference failed: $($entry.art_type)"
        }
    }
    Write-Output "Wired $script:changedButtonCount active bonus art definitions. Backup: $backupPath"
}
Write-Output "Generated 35 active bonus art pairs: 64x64 and 128x128 transparent DXT3 DDS with PNG previews."

