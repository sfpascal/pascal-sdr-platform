$ErrorActionPreference = "Stop"
$template = "C:\ProgramData\SolidWorks\SOLIDWORKS 2019\templates\gb_part.prtdot"
$build = "C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform\hardware\kicad\lib\pascal.3dshapes\_sw_build"
$sld = Join-Path $build "GPPO_JHD12_EdgeNotch.SLDPRT"
$step = "C:\Users\ThinkPad\Desktop\PascalSDR\pascal-sdr-platform\hardware\kicad\lib\pascal.3dshapes\RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm.step"
$log = Join-Path $build "sw_ps.log"
function Log($m){ Add-Content -Path $log -Value $m; Write-Output $m }
"" | Set-Content $log
Log "start $(Get-Date)"

# Prefer attaching to the already-running SW instance (avoid second license dialog)
$swApp = $null
$attachIds = @("SldWorks.Application.27", "SldWorks.Application")
foreach ($id in $attachIds) {
  try {
    Log "GetActiveObject $id"
    $swApp = [System.Runtime.InteropServices.Marshal]::GetActiveObject($id)
    Log "attached via GetActiveObject $id"
    break
  } catch {
    Log "GetActiveObject fail $id : $($_.Exception.Message)"
  }
}
if (-not $swApp) {
  foreach ($id in $attachIds) {
    try {
      Log "GetObject $id"
      $swApp = [System.Runtime.InteropServices.Marshal]::BindToMoniker("!$id")
      Log "attached via BindToMoniker $id"
      break
    } catch {
      Log "BindToMoniker fail $id : $($_.Exception.Message)"
    }
  }
}
if (-not $swApp) {
  foreach ($id in $attachIds) {
    try {
      Log "Get-Object cmdlet $id"
      $swApp = Get-Object -ComObject $id
      Log "attached via Get-Object $id"
      break
    } catch {
      Log "Get-Object fail $id : $($_.Exception.Message)"
    }
  }
}
if (-not $swApp) {
  Log "WARNING: no running instance attached; CreateObject may spawn second SW / license UI"
  foreach ($id in $attachIds) {
    try {
      Log "CreateObject $id"
      $swApp = New-Object -ComObject $id
      Log "created $id"
      break
    } catch {
      Log "CreateObject fail $id : $($_.Exception.Message)"
    }
  }
}
if (-not $swApp) { throw "no SW COM" }

# Wait for startup
for ($i=0; $i -lt 60; $i++) {
  try {
    $swApp.Visible = $true
    $rev = $swApp.RevisionNumber()
    Log "Visible ok rev=$rev after ${i}s"
    break
  } catch {
    Log "wait $i : $($_.Exception.Message)"
    Start-Sleep 2
  }
}
try { $swApp.UserControl = $true } catch { Log "UserControl: $($_.Exception.Message)" }

# Frame/startup complete?
Start-Sleep 3
$Part = $null
try {
  $Part = $swApp.NewDocument($template, 0, 0.0, 0.0)
} catch {
  Log "NewDocument err $($_.Exception.Message)"
}
if (-not $Part) {
  # Try NewPart
  try { $Part = $swApp.NewPart() ; Log "NewPart ok" } catch { Log "NewPart $($_.Exception.Message)" }
}
if (-not $Part) { throw "cannot create part" }
Log "part ok $($Part.GetType().FullName)"

# --- Geometry in meters; KiCad model coords: X+/-1.5, Y -4.2..+1.4, Z+/-1.5 ---
# Sketch on Right Plane? Use Front Plane + Extrude then coordinate note.
# Top Plane sketch (X horizontal, Z vertical in sketch -> model X/Z), extrude along +/-Y.

function Select-Plane([string]$name) {
  $ok = $Part.Extension.SelectByID2($name, "PLANE", 0,0,0, $false, 0, $null, 0)
  Log "select $name = $ok"
  return $ok
}

Select-Plane "Top Plane" | Out-Null
$Part.SketchManager.InsertSketch($true)
[void]$Part.SketchManager.CreateCornerRectangle(-0.0015, 0.0015, 0, 0.0015, -0.0015, 0)
$Part.SketchManager.InsertSketch($true)
Log "body sketch"

# Midplane extrude total 5.6mm centered would be nice; use Blind + move
[void]$Part.Extension.SelectByID2("Sketch1", "SKETCH", 0,0,0, $false, 0, $null, 0)
$feat = $Part.FeatureManager.FeatureExtrusion2($true,$false,$false,0,0,0.0056,0.0056,$false,$false,$false,$false,1.0/180*3.14159,1.0/180*3.14159,$false,$false,$false,$false,$true,$true,$true,0,0,$false)
Log "body extrude $($null -ne $feat)"

# Translate solid bodies by Y=-4.2mm so span -4.2..+1.4
$Part.ClearSelection2($true)
$raw = $Part.GetBodies2(0, $false)
$arr = @($raw)
Log "body count $($arr.Count)"
foreach ($b in $arr) {
  if ($null -ne $b) { [void]$b.Select2($true, 1) }
}
$mv = $Part.FeatureManager.InsertMoveCopyBody2(0, -0.0042, 0, 0,0,0, 0,0,0, 0, $false, 1)
Log "body move $mv"

# Pin
$Part.ClearSelection2($true)
Select-Plane "Top Plane" | Out-Null
$Part.SketchManager.InsertSketch($true)
[void]$Part.SketchManager.CreateCircleByRadius(0, 0, 0, 0.00015)
$Part.SketchManager.InsertSketch($true)
[void]$Part.Extension.SelectByID2("Sketch2", "SKETCH", 0,0,0, $false, 0, $null, 0)
# Flip direction true -> -Y from origin length 1.4mm -> Y=0..-1.4, then move -4.2 -> -4.2..-5.6
$feat2 = $Part.FeatureManager.FeatureExtrusion2($true,$false,$true,0,0,0.0014,0.0014,$false,$false,$false,$false,0,0,$false,$false,$false,$false,$true,$true,$true,0,0,$false)
Log "pin extrude $($null -ne $feat2)"

$Part.ClearSelection2($true)
# Select bodies again and move only? Moving all would shift body too.
# Instead: undo approach — create pin sketch on a plane at Y=-4.2
# For now move last feature body via selecting Boss-Extrude2
[void]$Part.Extension.SelectByID2("Boss-Extrude2", "SOLIDBODY", 0,0,0, $false, 1, $null, 0)
# Fallback: select by feature name bodies
$raw2 = $Part.GetBodies2(0, $false)
$arr2 = @($raw2)
Log "bodies now $($arr2.Count)"
# If 2 bodies, select the smaller/pin one - approximate by volume
# Simple approach: move copy only Boss-Extrude2 feature's body using SelectByID2 with feature
$Part.ClearSelection2($true)
$okSel = $Part.Extension.SelectByID2("Boss-Extrude2", "BODYFEATURE", 0,0,0, $false, 1, $null, 0)
Log "sel pin feat $okSel"
$mv2 = $Part.FeatureManager.InsertMoveCopyBody2(0, -0.0042, 0, 0,0,0, 0,0,0, 0, $false, 1)
Log "pin move $mv2"

# Material
$matOk = $false
foreach ($name in @("Brass", "Free-Cutting Brass, UNS C36000")) {
  try {
    $matOk = $Part.SetMaterialPropertyName2("Default", "solidworks materials.sldmat", $name)
    Log "material $name = $matOk"
    if ($matOk) { break }
  } catch { Log "material $name err $($_.Exception.Message)" }
}

# Save
$err = 0; $warn = 0
$ok1 = $Part.SaveAs3($sld, 0, 2)
Log "save sld=$ok1"
$ok2 = $Part.Extension.SaveAs($step, 0, 1, $null, [ref]$err, [ref]$warn)
Log "save step=$ok2 err=$err warn=$warn"
Get-Item $sld, $step -ErrorAction SilentlyContinue | ForEach-Object { Log ("FILE " + $_.Name + " " + $_.Length) }
Log "DONE $(Get-Date)"
