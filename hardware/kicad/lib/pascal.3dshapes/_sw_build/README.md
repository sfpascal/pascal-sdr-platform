# GPPO SolidWorks build

Native STEP for `RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm.step` is produced with **SolidWorks Premium 2019** already open.

## Working path (2026-11-03)

PowerShell COM (`New-Object` / `Marshal.GetActiveObject`) hits `TYPE_E_ELEMENTNOTFOUND` against SW2019 on this machine. Use **cscript + VBS GetObject** instead:

```bat
cscript //nologo build_gppo_run.vbs "C:\ProgramData\SolidWorks\SOLIDWORKS 2019\templates\gb_part.prtdot" "%CD%\GPPO_JHD12_EdgeNotch.SLDPRT" "%CD%\..\RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm.step"
cscript //nologo export_step.vbs "%CD%\GPPO_JHD12_EdgeNotch.SLDPRT" "%CD%\..\RF_GPPO_Gwave_GPPO-JHD12_EdgeNotch_3.15x4.2mm.step"
```

Attaches to the running SW instance (no second license dialog). Last successful export: AP203 STEP ~16 KB + SLDPRT ~65 KB.
