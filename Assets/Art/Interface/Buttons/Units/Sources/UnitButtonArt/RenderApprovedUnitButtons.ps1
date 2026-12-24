param()
$ErrorActionPreference = 'Stop'
$sourceRoot = 'C:\Users\johnn\Documents\ChatGPT\FTTW\UnitButtonArt\Concepts'
$buttonRoot = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..\UnitButtonArt'))
$previewRoot = Join-Path $PSScriptRoot 'Previews'
New-Item -ItemType Directory -Force -Path $buttonRoot,$previewRoot | Out-Null
$concepts = @(
    @('UNIT_WORKER','UNIT_WORKER_Concept_v4.png'),
    @('UNIT_AID_WORKER','UNIT_AID_WORKER_Concept_v2.png'),
    @('UNIT_SURVIVALISM_FORAGER','UNIT_SURVIVALISM_FORAGER_Concept_v1.png'),
    @('UNIT_SKAVENGER','UNIT_SKAVENGER_Concept_v1.png'),
    @('UNIT_SETTLER','UNIT_SETTLER_Concept_v2.png'),
    @('UNIT_SPY','UNIT_SPY_Concept_v1.png'),
    @('UNIT_ARMED_SURVIVOR','UNIT_ARMED_SURVIVOR_Concept_v1.png'),
    @('UNIT_CROSSBOW_ARMED_SURVIVOR','UNIT_CROSSBOW_ARMED_SURVIVOR_Concept_v4.png'),
    @('UNIT_WORKBOAT','UNIT_WORKBOAT_Concept_v1.png'),
    @('UNIT_ARTIST','UNIT_ARTIST_Concept_v1.png'),
    @('UNIT_SCIENTIST','UNIT_SCIENTIST_Concept_v2.png'),
    @('UNIT_SCOUT','UNIT_SCOUT_Concept_v1.png'),
    @('UNIT_DEATHCLAW','UNIT_DEATHCLAW_Concept_v1.png'),
    @('UNIT_FIELD_COMMANDER','UNIT_FIELD_COMMANDER_Concept_v1.png'),
    @('UNIT_TOWN_MILITIA','UNIT_TOWN_MILITIA_Concept_v1.png'),
    @('UNIT_TOWN_MILITIA_REGIMENT','UNIT_TOWN_MILITIA_REGIMENT_Concept_v2.png'),
    @('UNIT_TOWN_GUARD_REGIMENT_METAL_ARMOR','UNIT_TOWN_GUARD_REGIMENT_METAL_ARMOR_Concept_v1.png'),
    @('UNIT_TOWN_GUARD_REGIMENT_COMBAT_ARMOR','UNIT_TOWN_GUARD_REGIMENT_COMBAT_ARMOR_Concept_v1.png'),
    @('UNIT_CITY_GUARD','UNIT_CITY_GUARD_Concept_v1.png'),
    @('UNIT_GIANT_ANT','UNIT_GIANT_ANT_Concept_v1.png'),
    @('UNIT_SURVIVOR','UNIT_SURVIVOR_Concept_v1.png'),
    @('UNIT_WANDERER','UNIT_WANDERER_Concept_v2.png'),
    @('UNIT_MOLE_RAT','UNIT_MOLE_RAT_Concept_v1.png'),
    @('UNIT_RAD_SCORPION','UNIT_RAD_SCORPION_Concept_v2.png'),
    @('UNIT_APC_GUARD','UNIT_APC_GUARD_Concept_v3.png'),
    @('UNIT_APC_RANGED','UNIT_APC_RANGED_Concept_v1.png'),
    @('UNIT_APC_MELEE','UNIT_APC_MELEE_Concept_v1.png'),
    @('UNIT_SLAVER','UNIT_SLAVER_Concept_v1.png'),
    @('UNIT_SLAVE','UNIT_SLAVE_Concept_v1.png'),
    @('UNIT_CHAIN_GANG','UNIT_CHAIN_GANG_Concept_v2.png'),
    @('UNIT_TOWN_GUARD','UNIT_TOWN_GUARD_Concept_v1.png'),
    @('UNIT_TOWN_GUARD_METAL_ARMOR','UNIT_TOWN_GUARD_METAL_ARMOR_Concept_v1.png'),
    @('UNIT_TOWN_GUARD_COMBAT_ARMOR','UNIT_TOWN_GUARD_COMBAT_ARMOR_Concept_v1.png'),
    @('UNIT_EXECUTIVE_GUN_RUNNERS','UNIT_EXECUTIVE_GUN_RUNNERS_Concept_v1.png'),
    @('UNIT_TANK','UNIT_TANK_Concept_v1.png'),
    @('UNIT_TACTICAL_NUKE','UNIT_TACTICAL_NUKE_Concept_v1.png'),
    @('UNIT_IMMIGRANT','UNIT_IMMIGRANT_Concept_v1.png'),
    @('UNIT_T51B_POWER_ARMOR','UNIT_T51B_POWER_ARMOR_Concept_v4.png'),
    @('UNIT_T51B_POWER_ARMOR_WITH_MINIGUN','UNIT_T51B_POWER_ARMOR_WITH_MINIGUN_Concept_v1.png'),
    @('UNIT_T51B_POWER_ARMOR_WITH_PLASMA_GUN','UNIT_T51B_POWER_ARMOR_WITH_PLASMA_GUN_Concept_v1.png'),
    @('UNIT_T51B_POWER_ARMOR_WITH_POWER_WEAPONS','UNIT_T51B_POWER_ARMOR_WITH_POWER_WEAPONS_Concept_v3.png'),
    @('UNIT_ADVANCED_POWER_ARMOR','UNIT_ADVANCED_POWER_ARMOR_Concept_v2.png'),
    @('UNIT_ADVANCED_POWER_ARMOR_WITH_POWER_WEAPON','UNIT_ADVANCED_POWER_ARMOR_WITH_POWER_WEAPON_Concept_v1.png'),
    @('UNIT_ADVANCED_POWER_ARMOR_WITH_MINIGUN','UNIT_ADVANCED_POWER_ARMOR_WITH_MINIGUN_Concept_v1.png'),
    @('UNIT_ADVANCED_POWER_ARMOR_WITH_GAUSS_MINIGUN','UNIT_ADVANCED_POWER_ARMOR_WITH_GAUSS_MINIGUN_Concept_v1.png'),
    @('UNIT_ADVANCED_POWER_ARMOR_WITH_PLASMA_RIFLE','UNIT_ADVANCED_POWER_ARMOR_WITH_PLASMA_RIFLE_Concept_v1.png'),
    @('UNIT_STEALTH_POWER_ARMOR','UNIT_STEALTH_POWER_ARMOR_Concept_v1.png'),
    @('UNIT_HEAVY_MACHINE_GUNNER','UNIT_HEAVY_MACHINE_GUNNER_Concept_v1.png'),
    @('UNIT_HEAVY_GATLING_GUNNER','UNIT_HEAVY_GATLING_GUNNER_Concept_v1.png')
)
if ($concepts.Count -ne 49) { throw "Expected 49 approved concepts, found $($concepts.Count)." }
foreach ($entry in $concepts) {
    $unit = $entry[0]
    $source = Join-Path $sourceRoot $entry[1]
    if (-not (Test-Path -LiteralPath $source -PathType Leaf)) { throw "Missing approved source: $source" }
    $existingSizes = 0
    foreach ($size in @(64,128)) {
        $dds = Join-Path $buttonRoot ("{0}_{1}.dds" -f $unit,$size)
        $png = Join-Path $previewRoot ("{0}_{1}_preview.png" -f $unit,$size)
        $hasDds = Test-Path -LiteralPath $dds -PathType Leaf
        $hasPng = Test-Path -LiteralPath $png -PathType Leaf
        if ($hasDds -ne $hasPng) { throw "Incomplete existing output for $unit at $size px." }
        if ($hasDds) { $existingSizes++ }
    }
    if ($existingSizes -notin @(0,2)) { throw "Existing outputs are incomplete for $unit." }
}
$cs = @"
using System;
using System.Collections.Generic;
using System.Drawing;
using System.Drawing.Imaging;
using System.IO;
using System.Runtime.InteropServices;
public static class UnitButtonDds {
    private struct RGB { public int R, G, B; public RGB(int r,int g,int b){R=r;G=g;B=b;} }
    public static Bitmap MakeButton(string path, int size) {
        using (Bitmap loaded = new Bitmap(path)) {
        using (Bitmap source = new Bitmap(loaded.Width, loaded.Height, PixelFormat.Format32bppArgb)) {
            using (Graphics g = Graphics.FromImage(source)) { g.Clear(Color.Transparent); g.CompositingMode = System.Drawing.Drawing2D.CompositingMode.SourceCopy; g.DrawImage(loaded,0,0,loaded.Width,loaded.Height); }
            Rectangle all = new Rectangle(0,0,source.Width,source.Height);
            BitmapData data = source.LockBits(all,ImageLockMode.ReadOnly,PixelFormat.Format32bppArgb);
            int stride = data.Stride; byte[] raw = new byte[Math.Abs(stride)*source.Height]; Marshal.Copy(data.Scan0,raw,0,raw.Length); source.UnlockBits(data);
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
foreach ($entry in $concepts) {
    $unit = $entry[0]
    $source = Join-Path $sourceRoot $entry[1]
    foreach ($size in @(64,128)) {
        $existingDds = Join-Path $buttonRoot ("{0}_{1}.dds" -f $unit,$size)
        $existingPng = Join-Path $previewRoot ("{0}_{1}_preview.png" -f $unit,$size)
        if ((Test-Path -LiteralPath $existingDds -PathType Leaf) -and (Test-Path -LiteralPath $existingPng -PathType Leaf)) { continue }
        $button = [UnitButtonDds]::MakeButton($source,$size)
        $png = Join-Path $previewRoot ("{0}_{1}_preview.png" -f $unit,$size)
        $dds = Join-Path $buttonRoot ("{0}_{1}.dds" -f $unit,$size)
        $button.Save($png,[System.Drawing.Imaging.ImageFormat]::Png)
        [System.IO.File]::WriteAllBytes($dds,[UnitButtonDds]::Encode($button))
        $button.Dispose()
    }
}
Write-Output ("Verified {0} approved unit button sets: 64px and 128px DXT3 DDS plus PNG previews." -f $concepts.Count)
