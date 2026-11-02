Option Explicit
' Build Gwave GPPO-JHD12 EdgeNotch approx solid from datasheet dims (mm->m).
' KiCad model space (Y flipped vs footprint): mate at +Y, into-board -Y.
' Body X[-1.5,1.5] Y[-4.2,1.4] Z[-1.5,1.5]; pin to Y=-5.6 dia 0.3
Dim swApp, Part, boolstatus, longstatus, longwarnings
Dim skSegment, myFeature, swModelDocExt
Dim templatePath, sldPath, stepPath, matDB, matName
Dim errors, warnings

templatePath = WScript.Arguments.Item(0)
sldPath = WScript.Arguments.Item(1)
stepPath = WScript.Arguments.Item(2)

On Error Resume Next
Set swApp = GetObject(, "SldWorks.Application")
If Err.Number <> 0 Then
  Err.Clear
  Set swApp = CreateObject("SldWorks.Application")
End If
On Error GoTo 0

If swApp Is Nothing Then
  WScript.Echo "ERROR: cannot create SldWorks.Application"
  WScript.Quit 1
End If

swApp.Visible = True
swApp.UserControl = True

' New part from template
Set Part = swApp.NewDocument(templatePath, 0, 0, 0)
If Part Is Nothing Then
  WScript.Echo "ERROR: NewDocument failed for " & templatePath
  WScript.Quit 2
End If

' Units already mm in Chinese gb template often — use meters in API regardless
' --- Main body: 3 x 3 cross-section extruded along Y from +1.4 to -4.2 (length 5.6) ---
boolstatus = Part.Extension.SelectByID2("Front Plane", "PLANE", 0, 0, 0, False, 0, Nothing, 0)
Part.SketchManager.InsertSketch True
' Sketch on Front (XY in SW default? Front is XY with Z out — actually Front Plane is XMZ with Y depth for extrude)
' Use Top Plane so extrusion goes in Y for our coordinate intent... 
' Simpler: sketch rectangle on Right plane and extrude — easiest path:
' Sketch on Front Plane: rectangle in X-Y of sketch (= X-Z of model if Front), extrude Boss along model Y.
' Default Front Plane sketch: horizontal=X, vertical=Y of sketch maps to model Y up. Extrude is +Z.
' We'll build in SW coords then note mapping for KiCad.
' Strategy: model in SW with:
'   SW X = KiCad X
'   SW Y = KiCad Z (height)
'   SW Z = KiCad -Y  (so +SW Z = into board in footprint = KiCad -Y after flip... )
' Actually matching existing box STEP which used KiCad model coords directly:
'   X[-1.5,1.5], Y[-4.2,1.4], Z[-1.5,1.5]
' Create body aligned to that so KiCad offset (0,0,0) works.

Part.ClearSelection2 True
boolstatus = Part.Extension.SelectByID2("Top Plane", "PLANE", 0, 0, 0, False, 0, Nothing, 0)
Part.SketchManager.InsertSketch True
' On Top Plane: sketch X-Y map to model X-Z. We want extrusion in model Y.
' Top Plane: horizontal=X, vertical=Z of model? Top is X-Z, extrude +Y.
' Rectangle for body cross-section at mid: X +/-1.5, Z +/-1.5
Set skSegment = Part.SketchManager.CreateCornerRectangle(-0.0015, 0.0015, 0, 0.0015, -0.0015, 0)
Part.SketchManager.InsertSketch True
' Extrude from Y=-4.2e-3 to Y=+1.4e-3 => start offset mid, both directions
' FeatureExtrude uses meters. Midpoint Y = (-4.2+1.4)/2 = -1.4 mm = -0.0014
' Total depth 5.6 mm. Use Extrude with end condition offset.
boolstatus = Part.Extension.SelectByID2("Sketch1", "SKETCH", 0, 0, 0, False, 0, Nothing, 0)
' Extrusion: MidPlane 5.6mm then translate? Easier: extrude Blind 5.6mm in +Y then move body.
' CreateCornerRectangle on Top, extrude Blind 0.0056 along +Y, then move by Y=-0.0042
Set myFeature = Part.FeatureManager.FeatureExtrusion2(True, False, False, 0, 0, 0.0056, 0.0056, False, False, False, False, 0, 0, False, False, False, False, True, True, True, 0, 0, False)
' Move/translate body so Y spans -4.2e-3 .. +1.4e-3: currently 0..+5.6e-3, need shift by -4.2e-3
boolstatus = Part.Extension.SelectByID2("Boss-Extrude1", "BODYFEATURE", 0, 0, 0, False, 1, Nothing, 0)
Dim swMove
' Use InsertMoveCopyBody2: Translate X Y Z in meters
Dim emptyVar
emptyVar = Empty
longstatus = Part.FeatureManager.InsertMoveCopyBody2(0, -0.0042, 0, 0, 0, 0, 0, 0, 0, 0, False, 1)

' --- Center pin: cylinder dia 0.3 along Y from -4.2 to -5.6 (length 1.4) ---
Part.ClearSelection2 True
boolstatus = Part.Extension.SelectByID2("Top Plane", "PLANE", 0, 0, 0, False, 0, Nothing, 0)
Part.SketchManager.InsertSketch True
Part.SketchManager.CreateCircleByRadius(0, 0, 0, 0.00015) ' r=0.15mm on Top (X-Z)
Part.SketchManager.InsertSketch True
boolstatus = Part.Extension.SelectByID2("Sketch2", "SKETCH", 0, 0, 0, False, 0, Nothing, 0)
Set myFeature = Part.FeatureManager.FeatureExtrusion2(True, False, False, 0, 0, 0.0014, 0.0014, False, False, False, False, 0, 0, False, False, False, False, True, True, True, 0, 0, False)
' Pin currently Y=0..-1.4 or 0..+1.4 depending on direction. Force direction into -Y:
' If extrude went +Y, move to start at -4.2: shift -0.0042 and maybe reverse.
boolstatus = Part.Extension.SelectByID2("Boss-Extrude2", "BODYFEATURE", 0, 0, 0, False, 1, Nothing, 0)
longstatus = Part.FeatureManager.InsertMoveCopyBody2(0, -0.0056, 0, 0, 0, 0, 0, 0, 0, 0, False, 1)

' Merge bodies if separate
Part.ClearSelection2 True

' --- Material Brass ---
matDB = "solidworks materials.sldmat"
matName = "Brass"
boolstatus = Part.SetMaterialPropertyName2("Default", matDB, matName)
If boolstatus = False Then
  ' try Chinese DB path / Free-Cutting Brass
  boolstatus = Part.SetMaterialPropertyName2("Default", matDB, "Free-Cutting Brass, UNS C36000")
End If
WScript.Echo "SetMaterial=" & boolstatus

' Save SLDPRT
errors = 0
warnings = 0
boolstatus = Part.SaveAs3(sldPath, 0, 2)
WScript.Echo "Save SLDPRT=" & boolstatus & " path=" & sldPath

' Export STEP AP214
' swSaveAsCurrentVersion=0, options silent
Set swModelDocExt = Part.Extension
errors = 0
warnings = 0
boolstatus = swModelDocExt.SaveAs(stepPath, 0, 1, Nothing, errors, warnings)
WScript.Echo "Save STEP=" & boolstatus & " err=" & errors & " warn=" & warnings & " path=" & stepPath

WScript.Echo "DONE"