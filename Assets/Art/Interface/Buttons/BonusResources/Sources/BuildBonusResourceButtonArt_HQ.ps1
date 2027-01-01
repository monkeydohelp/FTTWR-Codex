param([switch]$ReplaceExisting)
$ErrorActionPreference = 'Stop'

$sourceRoot = $PSScriptRoot
$modRoot = [System.IO.Path]::GetFullPath((Join-Path $sourceRoot '..\..\..\..\..\..'))
$highQualityRoot = Join-Path $sourceRoot 'BonusResourceHighQualityPNGs'
$buttonRoot = Join-Path $sourceRoot '..\BonusButtonArt'
$previewRoot = Join-Path $sourceRoot 'BonusResourceHighQualityPreviews'
$bonusXmlPath = Join-Path $modRoot 'Assets\XML\Terrain\CIV4BonusInfos.xml'
$manifestPath = Join-Path $sourceRoot 'BonusResourceHighQualityManifest.json'
$csvPath = Join-Path $sourceRoot 'BONUS_RESOURCE_BUTTON_ART_IMPLEMENTATION.csv'

[xml]$bonusXml = Get-Content -LiteralPath $bonusXmlPath -Raw
$bonusInfos = @($bonusXml.SelectNodes("//*[local-name()='BonusInfo']"))
if ($bonusInfos.Count -ne 49) { throw "Expected 49 BonusInfo records, found $($bonusInfos.Count)." }

$entries = @()
foreach ($bonus in $bonusInfos) {
    $bonusType = $bonus.SelectSingleNode("./*[local-name()='Type']").InnerText.Trim()
    $currentArtType = $bonus.SelectSingleNode("./*[local-name()='ArtDefineTag']").InnerText.Trim()
    $stem = $bonusType
    $sourcePng = Join-Path $highQualityRoot ("{0}_source.png" -f $stem)
    if (-not (Test-Path -LiteralPath $sourcePng -PathType Leaf)) { throw "Missing original high quality source art: $sourcePng" }
    $entries += [pscustomobject]@{
        bonus_type = $bonusType
        source_art_type = $currentArtType
        art_type = $currentArtType
        stem = $stem
        source_png = [System.IO.Path]::GetRelativePath($modRoot,$sourcePng).Replace('\','/')
        button_64 = "Art/Interface/Buttons/BonusResources/BonusButtonArt/${stem}_64.dds"
        button_128 = "Art/Interface/Buttons/BonusResources/BonusButtonArt/${stem}_128.dds"
    }
}
if (@($entries.bonus_type | Sort-Object -Unique).Count -ne 49) { throw 'Bonus types are not unique.' }

New-Item -ItemType Directory -Force -Path $buttonRoot,$previewRoot | Out-Null
$existing = @(Get-ChildItem -LiteralPath $buttonRoot -Filter '*.dds' -File -ErrorAction SilentlyContinue)
if ($existing.Count -gt 0 -and -not $ReplaceExisting) { throw 'Bonus button DDS files already exist; rebuild with -ReplaceExisting.' }
if ($existing.Count -gt 0) {
    $backupRoot = Join-Path $modRoot ("_CodexBackups\BonusResourceButtons-PreHighQuality-{0}" -f (Get-Date -Format 'yyyyMMdd-HHmmss'))
    $backupArt = Join-Path $backupRoot 'BonusButtonArt'
    $backupPreviews = Join-Path $backupRoot 'BonusButtonPreviews'
    New-Item -ItemType Directory -Force -Path $backupArt,$backupPreviews | Out-Null
    foreach ($file in $existing) { Copy-Item -LiteralPath $file.FullName -Destination (Join-Path $backupArt $file.Name) }
    $oldPreviewRoot = Join-Path $sourceRoot 'BonusButtonPreviews'
    if (Test-Path -LiteralPath $oldPreviewRoot -PathType Container) {
        Get-ChildItem -LiteralPath $oldPreviewRoot -Filter '*.png' -File | ForEach-Object { Copy-Item -LiteralPath $_.FullName -Destination (Join-Path $backupPreviews $_.Name) }
    }
    Write-Output "Preserved $($existing.Count) previous DDS files in $backupRoot"
}

$cs = @"
using System;
using System.Drawing;
using System.Drawing.Imaging;
using System.IO;
using System.Runtime.InteropServices;
public static class BonusResourceDds {
    private struct RGB { public int R,G,B; public RGB(int r,int g,int b){R=r;G=g;B=b;} }
    private static void WriteU32(byte[] b,int o,uint v){b[o]=(byte)v;b[o+1]=(byte)(v>>8);b[o+2]=(byte)(v>>16);b[o+3]=(byte)(v>>24);}
    private static void WriteU16(byte[] b,int o,ushort v){b[o]=(byte)v;b[o+1]=(byte)(v>>8);}
    private static int RGB565(RGB c){return ((c.R>>3)<<11)|((c.G>>2)<<5)|(c.B>>3);}
    private static RGB Expand565(int v){int r=(v>>11)&31,g=(v>>5)&63,b=v&31;return new RGB((r<<3)|(r>>2),(g<<2)|(g>>4),(b<<3)|(b>>2));}
    public static Bitmap MakeButton(string path,int size){
        using(Bitmap loaded=new Bitmap(path)) using(Bitmap source=new Bitmap(loaded.Width,loaded.Height,PixelFormat.Format32bppArgb)){
            using(Graphics g=Graphics.FromImage(source)){g.Clear(Color.Transparent);g.CompositingMode=System.Drawing.Drawing2D.CompositingMode.SourceCopy;g.DrawImage(loaded,0,0,loaded.Width,loaded.Height);}
            Rectangle all=new Rectangle(0,0,source.Width,source.Height); BitmapData data=source.LockBits(all,ImageLockMode.ReadOnly,PixelFormat.Format32bppArgb);
            int stride=data.Stride; byte[] raw=new byte[Math.Abs(stride)*source.Height]; Marshal.Copy(data.Scan0,raw,0,raw.Length); source.UnlockBits(data);
            int left=source.Width,top=source.Height,right=-1,bottom=-1;
            for(int y=0;y<source.Height;y++)for(int x=0;x<source.Width;x++){int p=y*stride+x*4;int a=raw[p+3];if(a<32){raw[p+3]=0;continue;}if(x<left)left=x;if(y<top)top=y;if(x>right)right=x;if(y>bottom)bottom=y;}
            if(right<left||bottom<top)throw new InvalidDataException("Source contains no visible pixels: "+path);
            int bw=right-left+1,bh=bottom-top+1,max=size-8;double scale=Math.Min((double)max/bw,(double)max/bh);
            int dw=Math.Max(1,(int)Math.Round(bw*scale)),dh=Math.Max(1,(int)Math.Round(bh*scale));
            Bitmap clean=new Bitmap(source.Width,source.Height,PixelFormat.Format32bppArgb);BitmapData cleanData=clean.LockBits(all,ImageLockMode.WriteOnly,PixelFormat.Format32bppArgb);Marshal.Copy(raw,0,cleanData.Scan0,raw.Length);clean.UnlockBits(cleanData);
            Bitmap result=new Bitmap(size,size,PixelFormat.Format32bppArgb);using(Graphics g=Graphics.FromImage(result)){g.Clear(Color.Transparent);g.CompositingMode=System.Drawing.Drawing2D.CompositingMode.SourceCopy;g.InterpolationMode=System.Drawing.Drawing2D.InterpolationMode.HighQualityBicubic;g.PixelOffsetMode=System.Drawing.Drawing2D.PixelOffsetMode.HighQuality;g.DrawImage(clean,new Rectangle((size-dw)/2,(size-dh)/2,dw,dh),new Rectangle(left,top,bw,bh),GraphicsUnit.Pixel);}clean.Dispose();return result;
        }
    }
    public static byte[] Encode(Bitmap image){
        if(image.Width!=64&&image.Width!=128)throw new ArgumentException("Button must be 64 or 128 pixels.");if(image.Width!=image.Height)throw new ArgumentException("Button must be square.");
        int size=image.Width,blocks=size/4,blockBytes=blocks*blocks*16;BitmapData data=image.LockBits(new Rectangle(0,0,size,size),ImageLockMode.ReadOnly,PixelFormat.Format32bppArgb);int stride=data.Stride;byte[] raw=new byte[Math.Abs(stride)*size];Marshal.Copy(data.Scan0,raw,0,raw.Length);image.UnlockBits(data);
        byte[] output=new byte[128+blockBytes];output[0]=(byte)'D';output[1]=(byte)'D';output[2]=(byte)'S';output[3]=(byte)' ';WriteU32(output,4,124);WriteU32(output,8,0x00081007);WriteU32(output,12,(uint)size);WriteU32(output,16,(uint)size);WriteU32(output,20,(uint)blockBytes);WriteU32(output,76,32);WriteU32(output,80,4);WriteU32(output,84,0x33545844);WriteU32(output,108,0x1000);
        int pos=128;for(int by=0;by<size;by+=4)for(int bx=0;bx<size;bx+=4){RGB[] pix=new RGB[16];byte[] alpha=new byte[16];int n=0;for(int y=0;y<4;y++)for(int x=0;x<4;x++){int p=(by+y)*stride+(bx+x)*4;pix[n]=new RGB(raw[p+2],raw[p+1],raw[p]);alpha[n]=raw[p+3];n++;}ulong abits=0;for(int i=0;i<16;i++)abits|=(ulong)((alpha[i]*15+127)/255)<<(4*i);for(int i=0;i<8;i++)output[pos++]=(byte)(abits>>(8*i));
            RGB hi=pix[0],lo=pix[0];long best=-1;for(int i=0;i<16;i++)for(int j=0;j<16;j++){long dr=pix[i].R-pix[j].R,dg=pix[i].G-pix[j].G,db=pix[i].B-pix[j].B,d=dr*dr+dg*dg+db*db;if(d>best){best=d;hi=pix[i];lo=pix[j];}}if(hi.R+hi.G+hi.B<lo.R+lo.G+lo.B){RGB t=hi;hi=lo;lo=t;}ushort c0=(ushort)RGB565(hi),c1=(ushort)RGB565(lo);if(c0<=c1){ushort t=c0;c0=c1;c1=t;RGB q=hi;hi=lo;lo=q;}RGB p0=Expand565(c0),p1=Expand565(c1);RGB[] pal={p0,p1,new RGB((2*p0.R+p1.R)/3,(2*p0.G+p1.G)/3,(2*p0.B+p1.B)/3),new RGB((p0.R+2*p1.R)/3,(p0.G+2*p1.G)/3,(p0.B+2*p1.B)/3)};uint selectors=0;for(int i=0;i<16;i++){int chosen=0;long bd=long.MaxValue;for(int j=0;j<4;j++){long dr=pix[i].R-pal[j].R,dg=pix[i].G-pal[j].G,db=pix[i].B-pal[j].B,d=dr*dr+dg*dg+db*db;if(d<bd){bd=d;chosen=j;}}selectors|=(uint)chosen<<(2*i);}WriteU16(output,pos,c0);WriteU16(output,pos+2,c1);WriteU32(output,pos+4,selectors);pos+=8;
        }return output;
    }
}
"@
$drawingAssembly = [System.Drawing.Bitmap].Assembly.Location
$drawingPrimitives = [System.Drawing.Color].Assembly.Location
$gdiAssembly = Join-Path (Split-Path $drawingAssembly -Parent) 'System.Private.Windows.GdiPlus.dll'
$coreAssembly = Join-Path (Split-Path $drawingAssembly -Parent) 'System.Private.Windows.Core.dll'
Add-Type -TypeDefinition $cs -ReferencedAssemblies @($drawingAssembly,$gdiAssembly,$coreAssembly,$drawingPrimitives)

$manifestEntries = @()
$csvRows = @()
foreach ($entry in $entries) {
    $sourcePng = Join-Path $modRoot ($entry.source_png -replace '/', '\')
    foreach ($size in @(64,128)) {
        $button = [BonusResourceDds]::MakeButton($sourcePng,$size)
        $preview = Join-Path $previewRoot ("{0}_{1}_preview.png" -f $entry.stem,$size)
        $dds = Join-Path $buttonRoot ("{0}_{1}.dds" -f $entry.stem,$size)
        $button.Save($preview,[System.Drawing.Imaging.ImageFormat]::Png)
        [System.IO.File]::WriteAllBytes($dds,[BonusResourceDds]::Encode($button))
        $button.Dispose()
        $bytes = [System.IO.File]::ReadAllBytes($dds)
        $expected = if ($size -eq 64) { 4224 } else { 16512 }
        if ($bytes.Length -ne $expected -or [Text.Encoding]::ASCII.GetString($bytes,84,4) -ne 'DXT3') { throw "Invalid DXT3 output: $dds" }
        if ([BitConverter]::ToUInt32($bytes,12) -ne $size -or [BitConverter]::ToUInt32($bytes,16) -ne $size) { throw "Invalid DDS dimensions: $dds" }
    }
    $manifestEntries += [pscustomobject]@{ bonus_type=$entry.bonus_type; source_art_type=$entry.source_art_type; art_type=$entry.art_type; stem=$entry.stem; source_png=$entry.source_png; button_64=$entry.button_64; button_128=$entry.button_128 }
    $csvRows += [pscustomobject]@{ BonusType=$entry.bonus_type; SourceArtType=$entry.source_art_type; SourcePNG=$entry.source_png; Button64=$entry.button_64; Button128=$entry.button_128 }
}
$manifest = [pscustomobject]@{ mod='FTTW-R Test'; bonus_type_count=$entries.Count; unique_source_count=$entries.Count; entries=$manifestEntries }
$manifest | ConvertTo-Json -Depth 6 | Set-Content -LiteralPath $manifestPath -Encoding UTF8
$csvRows | Export-Csv -LiteralPath $csvPath -NoTypeInformation -Encoding UTF8
Write-Output "Generated $($entries.Count) original bonus icon pairs: 64x64 and 128x128 transparent DXT3 DDS with PNG previews."
