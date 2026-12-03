# Generate the 15 local PNG graphics with Windows' built-in System.Drawing.
param([Parameter(Mandatory=$true)][string]$OutputDirectory)
$ErrorActionPreference='Stop'
Add-Type -AssemblyName System.Drawing
New-Item -ItemType Directory -Path $OutputDirectory -Force | Out-Null
function C([string]$hex){[Drawing.ColorTranslator]::FromHtml($hex)}
$white=C '#eff4fa';$muted=C '#99aec6';$blue=C '#6fa6f6';$gold=C '#e5bb67'
function Canvas {
    $b=[Drawing.Bitmap]::new(1920,1080,[Drawing.Imaging.PixelFormat]::Format32bppArgb)
    $g=[Drawing.Graphics]::FromImage($b)
    $g.SmoothingMode=[Drawing.Drawing2D.SmoothingMode]::AntiAlias
    $g.InterpolationMode=[Drawing.Drawing2D.InterpolationMode]::HighQualityBicubic
    $g.TextRenderingHint=[Drawing.Text.TextRenderingHint]::AntiAliasGridFit
    [pscustomobject]@{Bitmap=$b;Graphics=$g}
}
function Rect($g,$color,[int]$x,[int]$y,[int]$w,[int]$h){$b=[Drawing.SolidBrush]::new($color);try{$g.FillRectangle($b,$x,$y,$w,$h)}finally{$b.Dispose()}}
function Line($g,$color,[int]$x1,[int]$y1,[int]$x2,[int]$y2,[int]$w=1){$p=[Drawing.Pen]::new($color,[single]$w);try{$g.DrawLine($p,$x1,$y1,$x2,$y2)}finally{$p.Dispose()}}
function Label($g,[string]$text,[int]$x,[int]$y,[int]$size,$color,[bool]$bold=$false){
    $style=[Drawing.FontStyle]::Regular;if($bold){$style=[Drawing.FontStyle]::Bold}
    $f=[Drawing.Font]::new('Segoe UI',[single]$size,$style,[Drawing.GraphicsUnit]::Pixel)
    $b=[Drawing.SolidBrush]::new($color)
    try{$g.DrawString($text,$f,$b,[single]$x,[single]$y)}finally{$f.Dispose();$b.Dispose()}
}
function Matte($g){
    $g.Clear((C '#050912'));$p=[Drawing.Drawing2D.GraphicsPath]::new();$p.AddEllipse(130,-370,2500,1700)
    $b=[Drawing.Drawing2D.PathGradientBrush]::new($p)
    try{$b.CenterColor=C '#0f1a30';$b.CenterPoint=[Drawing.PointF]::new(1380,480);$b.SurroundColors=[Drawing.Color[]]@((C '#050912'));$g.FillPath($b,$p)}finally{$b.Dispose();$p.Dispose()}
}
function Sun($g,$image,[int]$x,[int]$y,[int]$size,[bool]$faded=$false){
    $state=$g.Save();$clip=[Drawing.Drawing2D.GraphicsPath]::new();$clip.AddEllipse($x,$y,$size,$size);$g.SetClip($clip)
    $dest=[Drawing.Rectangle]::new($x,$y,$size,$size)
    try{
        if($faded){$a=[Drawing.Imaging.ImageAttributes]::new();$m=[Drawing.Imaging.ColorMatrix]::new();$m.Matrix33=.87;$a.SetColorMatrix($m);try{$g.DrawImage($image,$dest,0,0,$image.Width,$image.Height,[Drawing.GraphicsUnit]::Pixel,$a)}finally{$a.Dispose()}}
        else{$g.DrawImage($image,$dest)}
    }finally{$g.Restore($state);$clip.Dispose()}
}
function Save-Canvas($c,[string]$name){try{$c.Bitmap.Save((Join-Path $OutputDirectory $name),[Drawing.Imaging.ImageFormat]::Png)}finally{$c.Graphics.Dispose();$c.Bitmap.Dispose()}}
$colour=[Drawing.Image]::FromFile((Join-Path $PSScriptRoot 'Art\solar-color.jpg'))
$mono=[Drawing.Image]::FromFile((Join-Path $PSScriptRoot 'Art\solar-mono.jpg'))
try{
    $c=Canvas;Matte $c.Graphics;Save-Canvas $c 'background_1920x1080.png'
    $c=Canvas;$g=$c.Graphics;$g.Clear([Drawing.Color]::Transparent)
    Rect $g (C '#080e1a') 0 0 1920 52
    Line $g (C '#3d5982') 0 52 1919 52
    Line $g $gold 0 52 460 52 2;Line $g $blue 1600 52 1919 52 2
    Sun $g $colour 12 1 50;Label $g 'MrCalzon02' 70 8 27 $white $true
    Line $g (C '#3c526f') 278 13 278 39
    Label $g 'MODS  /  GAMES  /  BUILDS' 296 17 13 $muted $true
    Save-Canvas $c 'overlay_base_1920x1080.png'
    $spec=Get-Content -LiteralPath (Join-Path $PSScriptRoot 'Art\layout.json') -Raw -Encoding UTF8|ConvertFrom-Json
    foreach($s in $spec.statuses){
        $c=Canvas;$g=$c.Graphics;$g.Clear([Drawing.Color]::Transparent)
        Rect $g (C '#385277') 1650 8 255 37;Rect $g (C '#0d1727') 1651 9 253 35
        $b=[Drawing.SolidBrush]::new((C $s[2]));try{$g.FillEllipse($b,1665,20,11,11)}finally{$b.Dispose()}
        Label $g $s[1] 1687 13 18 $white $true
        Save-Canvas $c ('status_'+$s[0]+'.png')
    }
    foreach($s in $spec.screens){
        $c=Canvas;$g=$c.Graphics;Matte $g;$photo=$mono;if($s[3]){$photo=$colour}
        Sun $g $photo 915 55 1000 $true
        Line $g $gold 96 344 172 344 4;Label $g 'MRCALZON02  /  STREAM' 93 367 20 $blue $true
        $size=68;if($s[1].Length -ge 15){$size=57}
        Label $g $s[1] 85 405 $size $white $true;Label $g $s[2] 91 515 25 $muted
        Line $g (C '#30425e') 96 960 820 960;Label $g 'GAMES   /   MODS   /   PROJECTS' 93 974 16 $muted $true
        Save-Canvas $c ('screen_'+$s[0]+'.png')
    }
}finally{$colour.Dispose();$mono.Dispose()}
