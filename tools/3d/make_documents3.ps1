# Typesets the papers of build_props3.py (chapters 10, 14-18). Words come from C2 10.2, C3 15.1-15.3, C4 16.4/17.1/17.2; where the story gives no words the lines stay unreadable.
# powershell -File tools/3d/make_documents3.ps1 <out_dir>
param([string]$Out)
Add-Type -AssemblyName System.Drawing
$null=New-Item -ItemType Directory -Force $Out
$rng=New-Object Random 31
function Col($r,$g,$b,$a=255){ [Drawing.Color]::FromArgb($a,$r,$g,$b) }
function New-Paper($w,$h,$r,$g,$b,$age){
  $im=New-Object Drawing.Bitmap $w,$h; $gr=[Drawing.Graphics]::FromImage($im); $gr.SmoothingMode='AntiAlias'; $gr.TextRenderingHint='AntiAliasGridFit'; $gr.Clear((Col $r $g $b))
  for($i=0;$i -lt 70*$age;$i++){ $x=$rng.Next(-80,$w); $y=$rng.Next(-80,$h); $d=$rng.Next(60,360); $p=New-Object Drawing.Drawing2D.GraphicsPath; $p.AddEllipse($x,$y,$d,$d); $br=New-Object Drawing.Drawing2D.PathGradientBrush $p; $br.CenterColor=(Col 120 84 40 ([int](16*$age))); $br.SurroundColors=@((Col 120 84 40 0)); $gr.FillPath($br,$p) }
  for($i=0;$i -lt 46;$i++){ $a=[int]((46-$i)*0.9*$age); $gr.DrawRectangle((New-Object Drawing.Pen (Col 120 82 40 $a),2),$i,$i,$w-2*$i-1,$h-2*$i-1) }
  for($i=0;$i -lt 2600;$i++){ $v=$rng.Next(70,170); $gr.FillRectangle((New-Object Drawing.SolidBrush (Col $v ($v-14) ($v-34) ($rng.Next(10,44)))),$rng.Next($w),$rng.Next($h),$rng.Next(1,4),$rng.Next(1,3)) }
  ,@($im,$gr) }
function Add-Text($g,$t,$f,$sz,$x,$y,$c,$st='Regular',$al='Near',$ang=0){ $ft=New-Object Drawing.Font $f,$sz,([Drawing.FontStyle]$st),([Drawing.GraphicsUnit]::Pixel); $sf=New-Object Drawing.StringFormat; $sf.Alignment=$al; $sf.LineAlignment='Center'; $m=$g.Save(); $g.TranslateTransform($x,$y); $g.RotateTransform($ang); $g.DrawString($t,$ft,(New-Object Drawing.SolidBrush $c),0,0,$sf); $g.Restore($m) }
function Save-Jpg($im,$n){ $q=New-Object Drawing.Imaging.EncoderParameters 1; $q.Param[0]=New-Object Drawing.Imaging.EncoderParameter ([Drawing.Imaging.Encoder]::Quality),([long]92); $im.Save("$Out\$n",([Drawing.Imaging.ImageCodecInfo]::GetImageEncoders()|?{$_.MimeType -eq 'image/jpeg'}),$q) }

function Add-Scrawl($g,$x,$y,$w,$c,$k=5){ $a=$x; while($a -lt $x+$w){ $l=$rng.Next(18,64); $pts=@(); for($q=0;$q -le $l;$q+=5){ $pts+=New-Object Drawing.Point ([int]($a+$q)),([int]($y+$rng.Next(-$k,$k+1))) }; if($pts.Count -gt 2){ $g.DrawCurve((New-Object Drawing.Pen $c,2.6),[Drawing.Point[]]$pts) }; $a+=$l+14 } }
function Add-Hand($g,$lines,$x,$y,$dy,$sz,$c){ $k=0; foreach($l in $lines){ if($l -ne ''){ Add-Text $g $l 'Segoe Print' $sz ($x+$rng.Next(-4,5)) ($y+$k*$dy) $c 'Regular' 'Near' ($rng.NextDouble()*1.4-0.7) }; $k++ } }
function New-Ruled($n,$w,$h,$dy,$age,$draw){ $p=New-Paper $w $h 240 234 216 $age; for($y=130;$y -lt $h-50;$y+=$dy){ $p[1].DrawLine((New-Object Drawing.Pen (Col 110 130 160 80),2),40,$y,$w-40,$y) }; & $draw $p[1] $w $h; Save-Jpg $p[0] $n }
$ink=Col 30 42 92 235; $blk=Col 40 38 40 235; $pen=Col 26 26 32 255

# "Hocam" notebook, A5, both pages (C4 16.4)
New-Ruled 'hocam_sol.jpg' 840 1190 84 0.9 { param($g,$w,$h) Add-Hand $g @('3 Eyl:','H. onayladı,','grup 1 (4 kişi).','','17 Eyl:','grup 1 —','M. sonlandırıldı.','Kayıtları düzenle.') 70 172 84 50 $ink }
New-Ruled 'hocam_sag.jpg' 840 1190 84 0.9 { param($g,$w,$h) Add-Hand $g @('29 Eki:','D. sonlandırıldı.','','Hocam: ''kimse','sormayacak.''') 70 172 84 50 $ink }
# sticky note
$p=New-Paper 640 640 246 224 112 0.35; Add-Hand $p[1] @('Başhemşireyi','suçlamak kolay.','Peki emirleri','kim verdi?') 52 150 112 56 $ink; Save-Jpg $p[0] 'postit.jpg'
# discharge forms: blank template, a pre-dated one and Mine's (C2 10.2, C4 16.4)
function New-Form($n,$vals){ $p=New-Paper 1050 1485 246 245 240 0.25; $g=$p[1]; $ln=New-Object Drawing.Pen (Col 60 60 66 200),2
  Add-Text $g 'TABURCU FORMU' 'Arial' 54 525 120 $blk 'Bold' 'Center'; $g.DrawLine($ln,70,180,980,180); $y=270
  foreach($f in 'Hasta','Tarih','Durum','Not','Düzenleyen'){ Add-Text $g $f 'Arial' 32 80 $y $blk 'Bold'; $g.DrawRectangle($ln,320,$y-44,650,88); if($vals -and $vals[$f]){ Add-Text $g $vals[$f] 'Segoe Print' 44 345 $y $ink }; $y+=130 }
  foreach($k in 0..5){ $yy=980+$k*56; $g.DrawLine($ln,80,$yy,970,$yy) }; Add-Text $g 'İmza' 'Arial' 30 690 1350 $blk; $g.DrawLine($ln,770,1365,970,1365)
  if($vals -and $vals['Not']){ Add-Text $g 'N. Demirtaş' 'Segoe Script' 46 720 1325 $ink 'Regular' 'Near' -4 }
  Add-Scrawl $g 80 1440 150 (Col 90 90 90 150) 2; Save-Jpg $p[0] $n }
New-Form 'taburcu_bos.jpg' $null
New-Form 'taburcu_eylul.jpg' @{'Tarih'='18 Eylül'}
New-Form 'taburcu_mine.jpg' @{'Hasta'='Mine';'Tarih'='18 Eylül';'Durum'='taburcu';'Not'='yakını yok';'Düzenleyen'='Nuray Demirtaş'}
# hidden index card (A6, typed)
$p=New-Paper 1050 744 232 222 192 0.9; $g=$p[1]; foreach($y in 200,300,400,500,600){ $g.DrawLine((New-Object Drawing.Pen (Col 150 90 90 90),2),40,$y,1010,$y) }; $k=0; foreach($l in '17 Eylül','SS-0231','kayıt dışı','Sessiz Servis  —  △'){ Add-Text $g $l 'Courier New' 62 80 (165+$k*100) $blk 'Bold'; $k++ }; Save-Jpg $p[0] 'mine_indeks.jpg'
# SK budget page + payment order (C4 17.1): the other rows carry no readable words
$p=New-Paper 1050 1485 248 247 243 0.2; $g=$p[1]; $ln=New-Object Drawing.Pen (Col 70 70 76 190),2; Add-Text $g 'BÜTÇE KALEMLERİ' 'Arial' 50 525 110 $blk 'Bold' 'Center'
for($k=0;$k -lt 18;$k++){ $y=200+$k*58; if($k -eq 11){ $g.FillRectangle((New-Object Drawing.SolidBrush (Col 250 226 70 210)),70,$y,910,58) }; $g.DrawRectangle($ln,70,$y,910,58); if($k -eq 11){ Add-Text $g 'SK' 'Arial' 38 90 ($y+30) $blk 'Bold'; Add-Text $g 'Onay: H.E.' 'Arial' 32 640 ($y+30) $blk } else { Add-Scrawl $g 90 ($y+30) ($rng.Next(130,330)) (Col 90 90 96 170) 2; Add-Scrawl $g 660 ($y+30) 190 (Col 90 90 96 150) 2 } }; foreach($x in 440,620){ $g.DrawLine($ln,$x,200,$x,1244) }
Add-Text $g 'İmza' 'Arial' 30 90 1370 $blk; Add-Text $g 'Cemal' 'Segoe Script' 58 190 1355 $ink 'Regular' 'Near' -5; Save-Jpg $p[0] 'butce_sk.jpg'
$p=New-Paper 1050 1485 244 240 226 0.3; $g=$p[1]; Add-Text $g 'ÖDEME EMRİ' 'Arial' 54 525 120 $blk 'Bold' 'Center'; $k=0; foreach($f in 'Kalem:  SK','Onay:  H.E.'){ Add-Text $g $f 'Arial' 44 90 (270+$k*120) $blk 'Bold'; $k++ }; for($k=0;$k -lt 7;$k++){ Add-Scrawl $g 90 (560+$k*80) 840 (Col 90 90 96 140) 2 }; Add-Text $g 'H.E.' 'Segoe Script' 84 680 1290 $ink 'Bold' 'Near' -7; Save-Jpg $p[0] 'odeme_emri.jpg'
# framed approval (C4 17.2): border as in the reference, words as in the story
$p=New-Paper 1500 1100 238 228 200 0.9; $g=$p[1]; $b=New-Object Drawing.Pen (Col 120 104 66 220),5; $g.DrawRectangle($b,60,60,1380,980); $b2=New-Object Drawing.Pen (Col 120 104 66 160),2; $g.DrawRectangle($b2,82,82,1336,936); for($x=92;$x -lt 1400;$x+=34){ foreach($y in 68,1020){ $g.DrawArc($b2,$x,$y,26,16,0,300) } }; for($y=92;$y -lt 1000;$y+=34){ foreach($x in 64,1416){ $g.DrawArc($b2,$x,$y,16,26,0,300) } }
Add-Text $g 'SÜKÛN PROTOKOLÜ' 'Georgia' 92 750 260 (Col 48 42 34) 'Bold' 'Center'; for($k=0;$k -lt 6;$k++){ Add-Scrawl $g 260 (420+$k*52) 960 (Col 90 80 62 150) 2 }; Add-Text $g 'Onay: 12 Mart 2009' 'Georgia' 68 750 800 (Col 48 42 34) 'Bold' 'Center'
$s1=New-Object Drawing.Pen (Col 150 34 40 170),6; $g.DrawEllipse($s1,1130,830,140,140); $g.DrawEllipse($s1,1150,850,100,100); Add-Text $g 'H.E.' 'Segoe Script' 66 300 905 $ink 'Bold' 'Near' -6; Save-Jpg $p[0] 'cerceve.jpg'
# colour legend behind the kitchen door (C3 15.1)
$p=New-Paper 1050 744 240 236 224 0.5; $g=$p[1]; $k=0; foreach($q in @('Mavi','SS',(Col 34 66 160)),@('Sarı','gözlem',(Col 168 130 20)),@('Yeşil','kontrol',(Col 30 110 62))){ Add-Text $g $q[0] 'Segoe Print' 92 110 (180+$k*190) $q[2]; Add-Text $g ("— "+$q[1]) 'Segoe Print' 92 470 (180+$k*190) $blk; $k++ }; Save-Jpg $p[0] 'efsane.jpg'
# kitchen delivery ledger: numbers and colour marks; the legend itself is torn out (C3 15.1)
foreach($sd in 'sol','sag'){ $p=New-Paper 1024 1448 238 230 210 0.9; $g=$p[1]; $ln=New-Object Drawing.Pen (Col 110 96 120 150),2; for($y=90;$y -lt 1400;$y+=62){ $g.DrawLine($ln,50,$y,974,$y) }; foreach($x in 50,260,470,974){ $g.DrawLine($ln,$x,90,$x,1392) }
  for($k=0;$k -lt 21;$k++){ $y=121+$k*62; Add-Text $g ("{0}" -f ($k%3+1)) 'Segoe Print' 34 330 $y $ink; Add-Scrawl $g 70 $y 130 $ink 3; for($q=0;$q -lt 3;$q++){ $cs=@((Col 46 96 190 225),(Col 224 186 52 225),(Col 66 150 90 225)); $c=$cs[$rng.Next(3)]; $g.FillRectangle((New-Object Drawing.SolidBrush $c),(500+$q*150),($y-17),96,34) } }
  if($sd -eq 'sag'){ $tp=@(620,0),@(660,70),@(740,58),@(800,130),@(900,120),@(1024,210),@(1024,0)|%{ New-Object Drawing.Point $_[0],$_[1] }; $g.FillPolygon((New-Object Drawing.SolidBrush (Col 196 180 148)),[Drawing.Point[]]$tp) }; Save-Jpg $p[0] "mutfak_$sd.jpg" }
# tray label (C3 15.1)
$p=New-Paper 700 400 92 150 206 0.15; Add-Text $p[1] 'N.D.' 'Segoe Script' 110 60 130 (Col 24 34 70) 'Bold'; Add-Text $p[1] 'onay: H.E.' 'Segoe Script' 80 60 290 (Col 24 34 70); Save-Jpg $p[0] 'tepsi_etiket.jpg'
# case file SS-0534 (C3 15.3)
$p=New-Paper 1050 1485 244 240 228 0.3; $g=$p[1]; Add-Text $g 'SS-0534' 'Courier New' 76 90 150 $blk 'Bold'; $k=0; foreach($l in 'Yol: yemek.','Başlangıç: 9 Aralık.','Planlanan süre: 6 gün.','Not: ''yüksek hassasiyet'' —','Başhekim talebi.'){ Add-Text $g $l 'Courier New' 46 90 (330+$k*120) $blk 'Bold'; $k++ }; Save-Jpg $p[0] 'ss0534.jpg'
# labels of the thin locked cabinet (C3 15.3)
$p=New-Paper 1200 620 244 242 234 0.4; $g=$p[1]; Add-Text $g 'ŞAFAK' 'Arial' 190 600 200 $blk 'Bold' 'Center'; Add-Text $g 'karşıt ajan — stok: 4 ampul' 'Arial' 62 600 390 $blk 'Regular' 'Center'; Add-Text $g 'Başhekim' 'Arial' 72 600 500 $blk 'Bold' 'Center'; Save-Jpg $p[0] 'safak_etiket.jpg'
$p=New-Paper 1000 620 240 234 214 0.5; Add-Hand $p[1] @('Ş: yalnızca erken evrede','etkili. 72 saatten sonra','etkisiz.  — H.E.') 70 150 150 66 $ink; Save-Jpg $p[0] 'safak_not.jpg'
# Sıla's notebook: the Mine pages (C2 10.2)
New-Ruled 'sila_sol.jpg' 840 1190 84 0.5 { param($g,$w,$h) Add-Hand $g @('16 Eylül, 19.00','Mine çorbasını','bitirmedi. Elleri','üşüyordu.','','17 Eylül sabah','yatağı boş.','Çarşaf yeni.') 64 172 84 48 $ink }
New-Ruled 'sila_sag.jpg' 840 1190 84 0.5 { param($g,$w,$h) Add-Hand $g @('Mine — 17 Eylül — △') 64 172 84 48 $ink }
foreach($sd in 'sol','sag'){ New-Ruled "gunluk_$sd.jpg" 840 1190 60 0.8 { param($g,$w,$h) for($k=0;$k -lt 15;$k++){ Add-Scrawl $g 60 (165+$k*60) ($rng.Next(420,690)) $blk 7 } } }      # Barış's diary stays unreadable: the game shows its words on screen
# Defne's bridge, scratched into plaster, and her pencil line (C3 15.2): transparent PNG
$im=New-Object Drawing.Bitmap 1600,1200,([Drawing.Imaging.PixelFormat]::Format32bppArgb); $g=[Drawing.Graphics]::FromImage($im); $g.SmoothingMode='AntiAlias'; $g.TextRenderingHint='AntiAlias'
function Add-Scratch($pts){ foreach($o in @(4,4,(Col 250 248 240 120)),@(0,0,(Col 30 24 18 255))){ $q=@(); foreach($v in $pts){ $q+=New-Object Drawing.PointF ([single]($v.X+$o[0]+$rng.NextDouble()*3)),([single]($v.Y+$o[1]+$rng.NextDouble()*3)) }; $g.DrawCurve((New-Object Drawing.Pen $o[2],9),[Drawing.PointF[]]$q) } }
function Pt($x,$y){ New-Object Drawing.PointF ([single]$x),([single]$y) }
$pi=[math]::PI
foreach($b0 in 470,400){ Add-Scratch @(0..20|%{ Pt (200+$_*60) ($b0-130*[math]::Sin($pi*$_/20)) }) }
foreach($a in 0,26,52){ Add-Scratch @(0..16|%{ Pt (800-(330-$a)*[math]::Cos($pi*$_/16)) (700-(300-$a)*[math]::Sin($pi*$_/16)) }) }
foreach($k in 0..10){ $x=200+$k*120; $y=470-130*[math]::Sin($pi*$k/10); Add-Scratch @((Pt $x $y),(Pt $x ($y-35)),(Pt $x ($y-72))) }
foreach($k in 0..13){ $a=$pi*($k+0.5)/14; $c=[math]::Cos($a); $n=[math]::Sin($a); Add-Scratch @((Pt (800-330*$c) (700-300*$n)),(Pt (800-305*$c) (700-277*$n)),(Pt (800-280*$c) (700-250*$n))) }
foreach($k in 0..3){ Add-Scratch @(0..12|%{ Pt (360+$_*72) (720+$k*24+8*[math]::Sin($_*1.3+$k)) }) }
Add-Scratch @((Pt 200 470),(Pt 206 580),(Pt 210 700)); Add-Scratch @((Pt 1400 470),(Pt 1394 580),(Pt 1390 700))
Add-Text $g 'Defne' 'Segoe Script' 96 1150 860 (Col 30 24 18 255); Add-Text $g 'Beni bulan, Sıla''ya söylesin:' 'Segoe Print' 88 130 985 $pen; Add-Text $g 'köprü hâlâ duruyor.' 'Segoe Print' 88 130 1105 $pen; $im.Save("$Out\kopru.png")
"documents -> $Out"
# note on the bed of room 212 (C3 13.1)
$p=New-Paper 1050 744 240 236 222 0.3; Add-Hand $p[1] @('Odanız','temizlenmiştir.') 120 230 130 88 $ink; Add-Text $p[1] '— N.D.' 'Segoe Script' 84 640 590 $ink 'Regular' 'Near' -4; Save-Jpg $p[0] 'not_nd.jpg'
