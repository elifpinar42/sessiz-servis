# Typesets the papers of build_props2.py with System.Drawing (no Pillow needed). Words come from C1 1.1/1.5/4.3 and C4 18.2/19.4; nothing is copied from the reference photographs.
# powershell -File tools/3d/make_documents2.ps1 <out_dir>
param([string]$Out)
Add-Type -AssemblyName System.Drawing
$null=New-Item -ItemType Directory -Force $Out
$rng=New-Object Random 12
function Col($r,$g,$b,$a=255){ [Drawing.Color]::FromArgb($a,$r,$g,$b) }
function New-Paper($w,$h,$r,$g,$b,$age){
  $im=New-Object Drawing.Bitmap $w,$h; $gr=[Drawing.Graphics]::FromImage($im); $gr.SmoothingMode='AntiAlias'; $gr.TextRenderingHint='AntiAliasGridFit'; $gr.Clear((Col $r $g $b))
  for($i=0;$i -lt 70*$age;$i++){ $x=$rng.Next(-80,$w); $y=$rng.Next(-80,$h); $d=$rng.Next(60,360); $p=New-Object Drawing.Drawing2D.GraphicsPath; $p.AddEllipse($x,$y,$d,$d); $br=New-Object Drawing.Drawing2D.PathGradientBrush $p; $br.CenterColor=(Col 120 84 40 ([int](16*$age))); $br.SurroundColors=@((Col 120 84 40 0)); $gr.FillPath($br,$p) }
  for($i=0;$i -lt 46;$i++){ $a=[int]((46-$i)*0.9*$age); $gr.DrawRectangle((New-Object Drawing.Pen (Col 120 82 40 $a),2),$i,$i,$w-2*$i-1,$h-2*$i-1) }
  for($i=0;$i -lt 2600;$i++){ $v=$rng.Next(70,170); $gr.FillRectangle((New-Object Drawing.SolidBrush (Col $v ($v-14) ($v-34) ($rng.Next(10,44)))),$rng.Next($w),$rng.Next($h),$rng.Next(1,4),$rng.Next(1,3)) }
  ,@($im,$gr) }
function Add-Text($g,$t,$f,$sz,$x,$y,$c,$st='Regular',$al='Near',$ang=0){ $ft=New-Object Drawing.Font $f,$sz,([Drawing.FontStyle]$st),([Drawing.GraphicsUnit]::Pixel); $sf=New-Object Drawing.StringFormat; $sf.Alignment=$al; $sf.LineAlignment='Center'; $m=$g.Save(); $g.TranslateTransform($x,$y); $g.RotateTransform($ang); $g.DrawString($t,$ft,(New-Object Drawing.SolidBrush $c),0,0,$sf); $g.Restore($m) }
function Save-Jpg($im,$n){ $q=New-Object Drawing.Imaging.EncoderParameters 1; $q.Param[0]=New-Object Drawing.Imaging.EncoderParameter ([Drawing.Imaging.Encoder]::Quality),([long]92); $im.Save("$Out\$n",([Drawing.Imaging.ImageCodecInfo]::GetImageEncoders()|?{$_.MimeType -eq 'image/jpeg'}),$q) }

# ---- postcard, front: faded blue shop sign "Mavi Sayfa" with a small anchor, shop window below (completed state: the word is readable since 1.5)
$w=1440;$h=960; $p=New-Paper $w $h 232 222 198 1.0; $im=$p[0];$g=$p[1]
$L=58;$T=58;$W2=$w-116;$H2=$h-116
$sky=New-Object Drawing.Drawing2D.LinearGradientBrush (New-Object Drawing.Rectangle $L,$T,$W2,$H2),(Col 196 204 200),(Col 222 212 190),90; $g.FillRectangle($sky,$L,$T,$W2,$H2)
$wall=New-Object Drawing.SolidBrush (Col 214 205 186); $g.FillRectangle($wall,$L,150,$W2,670)
for($y=150;$y -lt 300;$y+=22){ $g.DrawLine((New-Object Drawing.Pen (Col 176 166 146 150),2),$L,$y,$L+$W2,$y); for($x=$L+(($y/22)%2)*26;$x -lt $L+$W2;$x+=52){ $g.DrawLine((New-Object Drawing.Pen (Col 176 166 146 120),2),$x,$y,$x,$y+22) } }
foreach($x in 250,1010){ $g.FillRectangle((New-Object Drawing.SolidBrush (Col 236 230 214)),$x-10,$T,200,132); $g.FillRectangle((New-Object Drawing.SolidBrush (Col 92 104 108)),$x,$T,180,120); $g.DrawLine((New-Object Drawing.Pen (Col 236 230 214),8),$x+90,$T,$x+90,$T+120) }
$blue=New-Object Drawing.Drawing2D.LinearGradientBrush (New-Object Drawing.Rectangle 110,290,1220,170),(Col 78 122 150),(Col 98 138 160),90
$g.FillRectangle((New-Object Drawing.SolidBrush (Col 60 84 98)),100,282,1240,188); $g.FillRectangle($blue,110,290,1220,172)
for($i=0;$i -lt 420;$i++){ $g.FillRectangle((New-Object Drawing.SolidBrush (Col 206 204 190 ($rng.Next(20,110)))),$rng.Next(112,1320),$rng.Next(292,458),$rng.Next(2,26),$rng.Next(1,5)) }
Add-Text $g 'Mavi Sayfa' 'Georgia' 118 760 376 (Col 240 236 220 232) 'Bold' 'Center'
$an=New-Object Drawing.Pen (Col 240 236 220 232),9; $an.StartCap='Round';$an.EndCap='Round'; $cx=232;$cy=376      # anchor
$g.DrawEllipse($an,$cx-11,$cy-62,22,22); $g.DrawLine($an,$cx,$cy-40,$cx,$cy+52); $g.DrawLine($an,$cx-26,$cy-20,$cx+26,$cy-20); $g.DrawArc($an,$cx-46,$cy-38,92,90,20,140); $g.DrawLine($an,$cx-45,$cy+22,$cx-52,$cy+4); $g.DrawLine($an,$cx+45,$cy+22,$cx+52,$cy+4)
$fr=New-Object Drawing.SolidBrush (Col 82 122 146)
foreach($q in @(130,490),@(820,490)){ $x=$q[0]; $g.FillRectangle($fr,$x,480,$q[1],330); $g.FillRectangle((New-Object Drawing.SolidBrush (Col 58 52 46)),$x+18,496,$q[1]-36,270)
  for($r0=0;$r0 -lt 3;$r0++){ $by=566+$r0*84; $bx=$x+26; while($bx -lt $x+$q[1]-50){ $bw=$rng.Next(10,26);$bh=$rng.Next(42,66); $c=@((Col 150 70 54),(Col 196 176 132),(Col 70 96 90),(Col 122 96 66),(Col 84 92 126),(Col 210 202 184))[$rng.Next(6)]; $g.FillRectangle((New-Object Drawing.SolidBrush $c),$bx,$by-$bh,$bw,$bh); $bx+=$bw+$rng.Next(1,7) }; $g.FillRectangle((New-Object Drawing.SolidBrush (Col 112 88 62)),$x+18,$by,$q[1]-36,6) }
  foreach($k in 1,2){ $g.FillRectangle($fr,$x+[int]($q[1]*$k/3)-5,480,10,300) }; $g.FillPolygon((New-Object Drawing.SolidBrush (Col 255 255 255 34)),[Drawing.Point[]]@((New-Object Drawing.Point ($x+60),496),(New-Object Drawing.Point ($x+190),496),(New-Object Drawing.Point ($x+90),766),(New-Object Drawing.Point ($x+18),766))) }
$g.FillRectangle($fr,640,480,160,340); $g.FillRectangle((New-Object Drawing.SolidBrush (Col 50 62 66)),664,504,112,190); $g.FillEllipse((New-Object Drawing.SolidBrush (Col 206 176 96)),770,706,16,16)
$g.FillRectangle((New-Object Drawing.SolidBrush (Col 150 144 130)),$L,820,$W2,$H2-762); for($x=$L;$x -lt $L+$W2;$x+=96){ $g.DrawLine((New-Object Drawing.Pen (Col 118 112 100 150),3),$x,820,$x-34,$T+$H2) }
$g.FillRectangle((New-Object Drawing.SolidBrush (Col 236 214 168 58)),$L,$T,$W2,$H2)                                                   # faded, yellowed print
foreach($c in @(0,0,210,150),@(1440,960,1250,830),@(1440,330,1180,0)){ $g.DrawLine((New-Object Drawing.Pen (Col 250 244 226 120),3),$c[0],$c[1],$c[2],$c[3]) }
Save-Jpg $im 'kartpostal_on.jpg'
# ---- postcard, back: the handwritten quotation (C1 4.3), place name, no signature
$p=New-Paper $w $h 234 225 203 1.1; $im=$p[0];$g=$p[1]; $ln=New-Object Drawing.Pen (Col 120 104 84 170),3
$g.DrawLine($ln,800,150,800,860); foreach($y in 470,560,650,740){ $g.DrawLine($ln,870,$y,1350,$y) }; $g.DrawRectangle($ln,1190,90,150,190)
$ink=Col 42 54 92 225; $i=0
foreach($t in 'Denizin tuzu kitabın','sayfasına siner. İnsan','okuduğunu hatırlamaz,','ama kokusunu hatırlar.'){ Add-Text $g $t 'Segoe Print' 54 84 (270+$i*104) $ink 'Regular' 'Near' ($rng.NextDouble()*1.6-1.4); $i++ }
Add-Text $g 'Taşlıkoy' 'Segoe Print' 62 900 622 $ink
for($i=0;$i -lt 130;$i++){ $g.DrawLine((New-Object Drawing.Pen (Col 236 228 206 ($rng.Next(90,190))),$rng.Next(2,7)),420+$rng.Next(0,210),742+$rng.Next(0,54),460+$rng.Next(0,250),742+$rng.Next(0,54)) }
Save-Jpg $im 'kartpostal_arka.jpg'

# ---- approval ledger: only what C4 18.2 says is readable (numbers, H.E., seals); the dates are smudged because the source gives none
function New-Ledger($n,$rows){
  $w=1024;$h=1448; $p=New-Paper $w $h 236 228 206 0.8; $im=$p[0];$g=$p[1]; $ln=New-Object Drawing.Pen (Col 110 96 120 150),2
  Add-Text $g 'ONAY DEFTERİ' 'Courier New' 50 512 92 (Col 48 42 40) 'Bold' 'Center'
  for($y=170;$y -lt 1400;$y+=82){ $g.DrawLine($ln,60,$y,964,$y) }; foreach($x in 60,330,600,790,964){ $g.DrawLine($ln,$x,170,$x,1400) }
  $k=0; foreach($r in $rows){ $y=170+82*($k*3+1)+41; Add-Text $g $r 'Segoe Print' 52 72 $y (Col 24 30 66 255) 'Bold'
    for($i=0;$i -lt 30;$i++){ $x=360+$i*7; $g.DrawLine((New-Object Drawing.Pen (Col 34 42 78 ($rng.Next(40,110))),5),$x,$y-12+$rng.Next(0,20),$x+$rng.Next(4,12),$y-12+$rng.Next(0,20)) }
    Add-Text $g 'H.E.' 'Segoe Script' 62 640 ($y-4) (Col 26 34 84 240) 'Bold' 'Near' -7
    $m=$g.Save(); $g.TranslateTransform(872,$y+18); $g.RotateTransform($rng.Next(-22,22)); $s1=New-Object Drawing.Pen (Col 128 30 44 150),6; $g.DrawEllipse($s1,-66,-66,132,132); $s2=New-Object Drawing.Pen (Col 128 30 44 130),3; $g.DrawEllipse($s2,-50,-50,100,100); Add-Text $g 'H.E.' 'Arial' 34 0 0 (Col 128 30 44 150) 'Bold' 'Center'; $g.Restore($m); $k++ }
  Save-Jpg $im $n }
New-Ledger 'onay_sol.jpg' @('SS-0231','SS-0303')
New-Ledger 'onay_sag.jpg' @('SS-0417','SS-0534')
# ---- photograph, back side
$p=New-Paper 1440 960 232 226 212 1.0; $im=$p[0];$g=$p[1]; Add-Text $g 'İlk grup.' 'Segoe Print' 96 520 470 (Col 50 52 70 225) 'Regular' 'Center' -4; Save-Jpg $im 'foto_arka.jpg'
"documents -> $Out"