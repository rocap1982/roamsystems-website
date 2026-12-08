# Scan to STEP surface model (underside of the T6 LWB)

Builds a trimmed B-spline surface model from a scan mesh and checks it against the scan.

- `rsurf.py`: the surfacer. Splits the scan into six view directions (normals smoothed over neighbours), cuts each into 128mm tiles, fits a cubic B-spline height field per connected piece (every 1mm sample within 0.8mm, every triangle check point within 1.2mm) and trims it to the exact outline of its triangles. Pieces that will not fit become exact planar facets of the scan triangles. Nothing is filled where the scan has no data.
- `final_build.py`: runs both scans (new scan; first scan only where the new one has none), tests every surface face with its own STEP round trip, writes the STEP (names, colours, coordinates to 0.00001mm), reads it back and repairs any face that does not survive, then zips it.
- `verify_step.py` and `verify2.py`: read the delivered STEP back and measure two-way 3D deviation against the scan triangles.
- `preview_model.py`: plan and oblique previews from the read-back meshes.

Model frame: X across the van, 0 = underbody centreline (mirror line of studs, members, shocks and floor steps; the diagonal pipe is on the -X side). Y up, 0 = floor panel underside. Z forward, 0 = seat heel as scanned.

Result 18/11/2026 (`T6_LWB_underside_surfaces.step`, 84.7MB, zip 16.8MB), measured on the file read back:
- new-scan body: 8,647 faces, 0 invalid; scan to model max 1.51mm, model to scan max 1.19mm
- first-scan body: 1,614 faces, 0 invalid; scan to model max 1.75mm, model to scan max 1.44mm

Run (Python with OCP/cadquery, trimesh, scipy, shapely, numpy):
`python final_build.py <this folder> <new scan in van frame>.stl <first scan in van frame>.stl <output prefix>`
`python verify_step.py <this folder> <output>.step <new scan>.stl <first scan>.stl <output prefix>`

## Closed model (18/11/2026): gaps filled by inference, kept in separate bodies

- `mirror_fit.py`: fits the underbody's mirror plane by reflecting the scan onto itself. The two sides agree to a median of 0.95mm. The plane showed the earlier frame had a 1.0 degree roll.
- `frame_corr.py`: the corrected (level) model frame. X = 0 on the mirror plane, Y = 0 at the floor panel underside on the centreline, Z = 0 at the seat heel as scanned.
- `infill.py`: closes holes in this order:
  1. mirrored 3D scan triangles from the other side, where the border agrees (median within 3mm, 90% within 7mm) and nothing deeper is brought in;
  2. section continued across the gap where the two ends match;
  3. slits bridged and smooth panels continued;
  4. best guess: the face extended from its steadiest edge, otherwise a smooth surface.
  Compact round holes with a flat rim are treated as real holes and left open.
- `seams.py`: bridges the slits up to 12mm wide that are left between faces of the surfaced model.
- `final_build.py` now takes the frame file and the infill prefix: `python final_build.py <code> <new>.stl <first>.stl <out> frame_corr.json <infill prefix>`

Result `T6_LWB_underside_closed2.step` (136.8MB, zip 29.5MB). Bodies and their share of the plan area:

| Body | Plan share | Faces |
|---|---|---|
| new scan | 35.9% | 8,647 |
| first scan | 53.7% | 1,614 |
| infill mirrored | 4.0% | 1,516 |
| infill continued | 2.0% | 8,779 |
| infill best guess | 3.1% | 158 |

Still open: 0.4%, made up of one real round hole (about 38mm across, at X -590 Z 848) and hairline slivers.

Every body has 0 invalid faces on read-back.
- Scanned bodies: within 1.51 and 1.75mm of the scans, both ways.
- Infill bodies: within 2.6mm of the inferred surface they were built from. Their accuracy against the van is unknown.

## Seat fixings added (19/11/2026)

- `add_fixings.py` adds the 12 seat fixings to the closed model. They follow the hole pattern from the SolidWorks seat model:
  - 12.5mm holes, six per ski;
  - rows 1114mm apart;
  - 19, 55, 169, 301, 431 and 625mm forward of the heel.
- Across the van, the rows sit at X -557 and +557. That is symmetric about the midline of the two parallel chassis members (owner ruling, 19/11/2026).
  - The members' inner walls measure X -375 and +375 at all three stations checked: Z -100 to 50, 100 to 250 and 350 to 600.
  - So the midline is X 0, the same line as the underbody mirror plane.
  - Each row is 182mm outboard of its member's inner wall.
- Fore and aft, the heel is placed from the five seat bolt ends found in the scan (heel at Z 11.0).
  - The heel is the rear of the seat, so fixing 1 (19mm) is the rearmost.
  - The three bolt ends at 19 and 55mm agree with the pattern within about 1mm fore and aft, and sit about 4mm outboard of the rows.
  - The pair at 301mm (fixing 4) sit about 1mm inboard of the rows. They were scanned 7mm behind the pattern on -X and 7mm ahead on +X, so the two sides are 14mm apart fore and aft. A tape check on the van settles it: from fixing 1 to fixing 4 the pattern gives 282mm; the scan gives 276mm on -X and 289mm on +X.
  - The scanned bolt ends go in as separate markers, so the difference stays visible.
- The fixings are built as a small STEP of their own and appended to the verified file as text. The surfaces stay byte-for-byte as delivered.
  - Reading the whole model in and writing it out again re-approximated about 45,000 edge curves and added about 49MB, so that route is not used.
- `verify_fixings.py` reads the result back and checks:
  - every body's face count and validity against the earlier verified read-back;
  - each fixing's axis position.
- `preview_fixings.py` draws a plan of the seat area with the fixings, the scanned bolt ends and the member walls.

Run: `python add_fixings.py <closed>.step <out prefix>`, then `python verify_fixings.py <out>.step <closed>_readback.json <out>_fixings.json`.

Result `T6_LWB_underside_with_fixings.step` (136.9MB, zip 29.5MB), read back:
- The five surface bodies have the same face counts as the verified closed model and 0 invalid faces.
- All 12 fixings are present, each axis within 0.02mm of the table.
- The two rows mirror each other about X 0 to 0.000mm.
- The fixings, axes, bolt-end markers and wall lines all carry their colours in the file.

## Light set for SolidWorks (07/12/2026)

The owner's SolidWorks 2025 would not open `T6_LWB_underside_surfaces.step`. The STEP models hold 10,000 to 20,000 small trimmed faces and up to 1.9 million STEP entities. Cropping to the seat zone keeps about 80% of the faces, so it does not help.

The light set, `T6_LWB_underside_SW_light.zip` (22.8MB), contains:
- `1_..._SCANNED_mesh.stl`: 600,519 triangles. These are the scan triangles `final_build.py` used, moved into the level frame. Median 0.27mm from the STEP body.
- `2_..._INFILL_inferred_mesh.stl`: 120,599 triangles. This is inferred, not measured.
- `3_T6_LWB_seat_fixings_and_references.step`: 41 faces. It holds the fixings, axes, scanned bolt ends, member wall lines and centreline. It is taken text-for-text from `T6_LWB_underside_with_fixings.step`.
- `0_READ_ME_FIRST.txt`: the SolidWorks import steps. Import the STL as a graphics body, in millimetres.

Run:
- `python export_sw_mesh.py <closed2 prefix> frame_corr.json <out dir>`
- `python split_step_bodies.py T6_LWB_underside_with_fixings.step`

`split_step_bodies.py` writes one STEP per body group. It copies the entity text unchanged, keeping only what each body references, so nothing is re-approximated. Only group 4 (the fixings) was delivered. The new-scan body alone is still 8,647 faces and 61MB.

## DXF section profiles (07/12/2026)

`dxf_sections.py` cuts the light-set meshes at the two bolt rows (X ±557) and at the six fixing stations (Z 30/66/180/312/442/636). It writes one DXF per section, with these layers:
- SCAN_measured
- INFILL_inferred
- FIXINGS
- REFERENCE
- TEXT

The polylines are simplified to 0.2mm, and fragments under 1mm are dropped.

Axes:
- Transverse files: DXF x = X, DXF y = Y. They go on a Front Plane offset.
- Longitudinal files: DXF x = -Z, DXF y = Y, so forward is to the left. They go on a Right Plane offset.

Every file carries the fixing centrelines. A mirrored or misplaced insert therefore shows up against the fixings STEP.

`dxf_check_sheet.py` draws the check PDF from the DXF files themselves.

Delivered as `T6_LWB_underside_DXF_sections.zip`. Issue 2 (`..._issue2.zip`) passes a plate width of 100 as the fifth argument and adds the plate-edge cuts at X ±507 and ±607.

Finding from issue 2:
- A 100mm plate centred on either bolt row cannot lie flat on the floor from hole 1 to hole 5.
- A diagonal member runs forward and outboard about 70 to 100mm below the floor. Its edge crosses Z 123 at the plate's inboard edge, Z 213 at the bolt row and Z 294 at the outboard edge.
- A transverse crossmember lies about 70mm below the floor, with its front wall at Z 328 to 333.
- Both sides agree within 5mm.
- Holes 1 to 3 are on floor panel just outboard of the diagonal member. Hole 3 is about 19mm from its edge. Hole 4 is over the crossmember.

Run:
- `python dxf_sections.py <SCANNED>.stl <INFILL>.stl <with_fixings>_fixings.json <out dir>`
- `python dxf_check_sheet.py <out dir> <out dir>/0_section_check_sheet.pdf`

## Spreader check (08/12/2026)

`spreader_check.py` works from the scanned mesh. It takes the lowest scanned surface per 2mm cell, seen from below. The design under test is a front-to-back spreader under a 100mm strip on each bolt row, with 21.3 x 3.2 crush tubes up to the floor and 100mm washers or profiled plates at the floor end.

Both sides agree within a few mm.

Lowest structure under the strip, holes 1 to 5:
- About Y -69 to -72 across most of the strip.
- Y -79 at the inboard edge.
- The -86 to -89 reading at the row is next to hole 4 and is probably the existing bolt end.

Limits along the strip:
- Rear section face at Y -80: Z -15 / -7 / +1 (inboard / row / outboard).
- At the front, structure drops below Y -60 from Z 575, so hole 6 (Z 636) is beyond the reach of a spreader at this level.
- The exhaust top under the -X strip is at Y -159.

How a 100mm washer would sit:
- Hole 1: it reaches back over the rear section.
- Holes 1 and 2: the washers overlap each other (centres 36mm apart).
- Hole 3: it reaches the diagonal member, 70mm below the floor.
- Hole 4: only about a third of the disc bears on the crossmember underside (Y -69/-70).
- Hole 5: 75% of the disc is within 2mm of the floor; the floor beads stand up to 9mm.

## Spreader channel leg profiles (08/12/2026)

Owner's scheme: a folded channel on each side, centred on the bolt row X ±557. That is half of the 1113.96 seat hole centres, from the underbody centreline X 0. The legs are profiled to the underside.

The centreline is already in the model:
- The mirror plane is X 0.
- The member inner walls are at ±375.
- The scanned seat bolt ends centre at X +0.15.

`leg_profiles.py` cuts each leg band, from the outer face inward by up to 6mm, with planes 1mm apart. At each 1mm of Z it takes the lowest surface, ignoring Y below -135 (exhaust) and above +20. It then erodes the result ±1mm in Z, simplifies to 0.3mm and lowers it 0.3mm.

Delivered as `T6_LWB_spreader_channel_leg_profiles.zip`. It covers a 100mm channel (faces at ±507 and ±607), from Z 2 to 570.

Read back from the DXF against 10M scan points, the minimum gap is +0.08mm, so no leg rises above the scan.

Lowest edge point:
- Inboard legs: -78.5, at Z about 320.
- Outboard +X: -72.2, at Z 2.
- Outboard -X: -86.6, at Z 2, on the rear section face.

The left and right profiles agree within p90 2.4mm. The exceptions are the vertical steps, where they differ by a few mm in Z.

Run: `python leg_profiles.py <SCANNED>.stl <fixings.json> <out dir> [width] [max thickness] [z0] [z1]`

Issue 2 (08/12/2026, `T6_LWB_spreader_channel_leg_profiles_issue2_5mm.zip`): the owner set 5mm mild steel. It was run as `leg_profiles.py ... 100 5 5 570`, i.e. a 5mm band, starting at Z 5 to clear the rear section face slope.

Read back against 10M scan points, the minimum gap is +0.04mm.

Lowest edges:
- Inboard -78.2 / -78.1, at Z about 320.
- Outboard -70.7 (Z 5) / -69.0.

The web's outside face must sit at least the minimum leg height below -78.2. With a 25 / 30 / 35mm minimum, the web outside is at -103 / -108 / -113 and the tallest leg is 107 / 112 / 117mm. The exhaust top under the -X strip is at Y -159.

## First-off spreader channels, issue A (08/12/2026)

Owner, 08/12/2026:
- On a straight punch, channel legs must be about 10-15mm shorter than the base, or the first leg hits the punch on bend 2.
- Romark has a 472 deep-channel gooseneck punch.
- 5mm mild steel goes on a 50 vee, so as not to over-ton the 472.

`channel_firstoff.py` builds, per side:
- the laser flat DXF: outline and Ø14 holes on the bolt row, no bend lines, Romark naming;
- the folded STEP: CadQuery, not a native SolidWorks part;
- a check and brake sheet;
- a 1:1 A4 template to hold against the 472, showing the channel at the end of bend 2.

It reads the issue 2 leg edges (`_legs.npy`).

How the geometry is set:
- Web underside = lowest leg edge on that channel − shortest leg.
- Flat half-width = 50 + leg outside height − BD.
- Fold lines are at 50 − BD/2 from the hole line.

Run: `python channel_firstoff.py <SCANNED>.stl <_legs.npy> <fixings.json> <out dir> --bd 10.5 --ri 8.33 --hmin 36 --vee 50 [--cap1 H] [--ref RJ...]`

Issue A is provisional:
- BD 10.5 and inside radius 8.33 are the Amada live master for SPH 5mm V50. The shop chart has no 5mm mild steel 50 vee row.
- Shortest leg 36 is 0.7 × vee, the geometric minimum for a 90° air bend. It is not a shop figure.

Results:
- Web underside Y −114.45 (EXH) / −114.41 (OPP).
- Inboard legs 36–116 (folded first). Outboard legs 43.5–118.4 (EXH) / 45.1–116.5 (OPP).
- DXF read back 0.0mm.
- STEP volume 0.6% over the flat, fully explained by K 0.39 against the CAD mid-plane.
- Nothing scanned inside the channels below 33mm above the web, or within 30mm under it.

`--cap1` caps the first-folded leg if the 472 does not clear it.
