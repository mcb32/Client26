# CO2_2026 ProS3D KiCad Start V0.1a

Date: 2026-09-06
Target: KiCad 10 legacy import
Board: Unexpected Maker ProS3D PS3D-01

## Correction versus V0.1

The V0.1 schematic contained empty top-level lines. The KiCad legacy schematic parser treats these as an unrecognized token. V0.1a removes all empty schematic lines.

A matching legacy cache library is also included because KiCad 10 expects a cache library when loading a legacy .sch project.

## Files

- CO2_2026_PROS3D_PIN_ASSIGNMENT_V0_1a.sch
- CO2_2026_PROS3D_PIN_ASSIGNMENT_V0_1a-cache.lib
- CO2_2026_PROS3D.lib
- sym-lib-table
- CO2_2026_PROS3D_PIN_MATRIX_V0_1.csv

## KiCad 10 procedure

1. Extract the complete ZIP into one directory.
2. Open CO2_2026_PROS3D_PIN_ASSIGNMENT_V0_1a.sch from that directory.
3. Do not copy only the .sch file to another directory. The legacy cache library and local symbol library must remain beside it for the first import.
4. After successful opening, use File -> Save As and save the project in the native .kicad_sch format.
5. Use the resulting .kicad_sch file for all further work.

## Status

This is still a logical pin-assignment schematic. No final PCB footprint is assigned. The physical ProS3D header geometry and critical GPIO functions must be verified on the ordered boards before PCB release.
