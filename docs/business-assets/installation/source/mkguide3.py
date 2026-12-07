"""ROAM rear seat installation guide, Revision B DRAFT, ON HOLD 7 December 2026: NOT FOR ISSUE.

Built from mkguide2.py (Revision A, text approved 13/11/2026, back to draft
15/11/2026). Every clause that differs from Revision A is listed, with the
reason, in the change table written by this script (second output file).
Nothing here is approved wording until the owner signs it off.

Run: python mkguide3.py <guide.docx> <changes.docx>
"""
import os, sys
from docx import Document
from docx.shared import Pt, Mm
from docx.enum.text import WD_ALIGN_PARAGRAPH

HERE = os.path.dirname(os.path.abspath(__file__))
FIG = os.path.join(HERE, '..', 'figures') + os.sep

d = Document()
s = d.sections[0]; s.left_margin = s.right_margin = Mm(20); s.top_margin = s.bottom_margin = Mm(18)
st = d.styles['Normal']; st.font.name = 'Calibri'; st.font.size = Pt(10.5)
def para(text, bold=False, italic=False):
    p = d.add_paragraph(); r = p.add_run(text); r.bold = bold; r.italic = italic; return p
def bullets(items):
    for it in items: d.add_paragraph(it, style='List Bullet')
def steps(items):
    for i, it in enumerate(items, 1):
        p = d.add_paragraph(); p.paragraph_format.left_indent = Mm(10); p.paragraph_format.first_line_indent = Mm(-6)
        p.add_run(f'{i}.  {it}')
def fig(name, width, caption):
    d.add_picture(FIG + name, width=Mm(width))
    d.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = d.add_paragraph(); r = p.add_run(caption); r.italic = True; r.font.size = Pt(9); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
def quote(text):
    p = d.add_paragraph(); p.paragraph_format.left_indent = Mm(8); r = p.add_run('“' + text + '”'); r.italic = True; return p

d.add_heading('ROAM Systems rear seat system: installation guide', 0)
para('Generic guide for experienced vehicle converters. Revision B DRAFT, ON HOLD 7 December 2026: NOT FOR ISSUE. The seat position and underfloor plates are being redesigned around an underbody spreader. Not to be issued until approved by Romark Engineering Limited. Figures given for the VW Transporter T6 come from one T6 LWB measured by ROAM Systems; a trial installation has not yet been carried out. Replaces Revision A (draft, not issued) and the installation guide dated May 2025.', bold=True)
para('ROAM Systems is a trading name of Romark Engineering Limited. sales@roamsystems.co.uk')

d.add_heading('1. Who this guide is for', 1)
para('ROAM Systems recommends that this seat is installed by a competent, experienced vehicle converter. This is a generic guide. The seat fits a range of vans and every vehicle is different underneath, so the installer must assess the vehicle in front of them and decide how the guidance applies.')
para('Read the whole guide before drilling. If any step cannot be carried out as written, do not use the seat for travel and contact ROAM Systems before going further.')

d.add_heading('2. What has been tested', 1)
para('The rear belted travel seat has been independently tested by the Vehicle Occupant Safety Centre. The seat belt anchorages were pull tested to the M1 load requirements of ECE Regulation 14.09 (test VO00269) and the ISOFIX anchorages were tested to ECE Regulation No. 145 (test VO00270).')
para('Both were static pull tests with the seat fixed to a steel test structure with 12 M12 bolts. They were not carried out in a vehicle and they are not crash tests. The tests do not assess the vehicle floor, the installation, or the clearance between a seated occupant and the vehicle interior. Those are the installer\'s responsibility.')
para('The side bench sections are untested, have no seat belts and are for stationary use only.')

d.add_heading('3. The frame and the fitting kit', 1)
para('The rear seat frame sits on two ski bases, one left and one right, running front to back. Each ski has 6 fixing holes, 12 in total. In this guide the holes in each ski are numbered 1 to 6 from the heel (the rear end of the ski) forwards. Hole centres from the heel: 19, 55, 169, 301, 431 and 625mm. The two rows of holes are 1114mm apart, centre to centre.')
para('Holes 1 to 4 in each ski (the rear 8) must always be used. Holes 5 and 6 in each ski (the front 4) must be used wherever they can be reached. See section 7.')
fig('fig1_overview.png', 168, 'Figure 1. The three frames: rear seat, small pod and slide-out pod. From the ROAM Systems product drawings.')
fig('fig2_rear_seat.png', 120, 'Figure 2. Rear seat frame, showing the ski bases, the heel and the M12 fixing holes.')
para('Check the kit before starting:')
bullets([
    '12 x M12 bolts, grade 8.8 minimum, supplied in a range of lengths. Check the grade marking on the head.',
    'M12 washers and M12 nyloc nuts for each bolt',
    '12 x steel underfloor spreader plates, one for each bolt, at least 100 x 100 x 4mm, with radiused edges',
    '2 x 4mm steel chassis plates, one left-hand and one right-hand, for the rear fixings where they meet the rear chassis section',
    '2 x "not for use when travelling" labels, one for each side bench',
    'Copies of test summaries VO00269 and VO00270, and a handover record',
])
para('If any part is missing, stop and contact ROAM Systems. Do not substitute smaller or fewer fixings. If a hole needs a longer bolt than those supplied, use an M12 bolt of grade 8.8 or better.')

d.add_heading('4. Base construction', 1)
para('Suggested base: 12mm ply with insulation between the floor strengthening ribs. Ensure a flat, one-level floor. Install the seat over the finished floor.')

d.add_heading('5. Getting the seat into the vehicle', 1)
steps([
    'Refer to Figures 1 and 2 for the layout of the frames, components and fixings.',
    'With the interior empty, load the rear seat sideways through the rear doors.',
    'Rotate the seat through the side sliding door so that it faces forward.',
    'Move the seat to the rear of the van.',
    'Remove the spare wheel and cage, the underbody plastic trims and panels, and the exhaust heat shield, as needed to see and reach the underside.',
])

d.add_heading('6. Choosing the seat position', 1)
para('The seat position is measured from a straight edge laid between the two ski heels to the lip of the van. The position is chosen by the installer with the vehicle owner. It is a trade-off between structure, floor space and head clearance.')
para('Fit the seat central across the van and square to it. The two rows of fixings must be symmetric about the chassis members that run front to back under the rear floor. Check this underneath before drilling: each row must be the same distance from the chassis member on its side.')
fig('fig3_plan.png', 165, 'Figure 3. Seat position, seen from above. From the ROAM Systems product drawings.')
fig('fig4_side_view_revB.png', 150, 'Figure 4. Seat position, head clearance and seat belt reel gap. Schematic, not to scale.')
para('The distances below are reference figures from one VW Transporter T6 LWB. On any vehicle, the checks in this section decide the position, not the distances.', italic=True)
bullets([
    'Rear limit, 80mm: the seat must not be set further back than 80mm. It may only be set this far back if the seat belt reels are at least 20mm clear of the rear window and the rear doors close without clashing.',
    '80mm to 115mm: as a guide, suits children and occupants up to approximately 1.68m (5ft 6in). Towards the rear of the range the fixings are closest to the rear chassis section, and there is the most floor space in front of the seat. Head clearance to the D pillar is at its least.',
    'Beyond 115mm: needed where taller occupants will travel in the seat. Moving the seat forward gives more head clearance from the D pillar. As a guide, around 215mm is needed for occupants taller than approximately 1.68m (5ft 6in). It reduces the floor space in front of the seat, and the rear fixings may no longer pass through the rear chassis section.',
    'Moving the seat forward does not give more clearance to the roof. In the VW T6 LWB measured by ROAM Systems, a roof rib above the seat was the lowest part of the roof over a seated adult\'s head. With the seat anywhere from 80mm to 215mm, the calculated clearance to it for an average-height adult man was about 50 to 60mm, slightly less towards the front of that range. Taller occupants will have less, whatever the position.',
    'There is no fixed forward limit. The seat may be set further forward than 215mm, provided the fixings are secured on the underside as set out in section 7.',
])
para('Head clearance check. This must be done before drilling:', bold=True)
steps([
    'Place the seat at the intended position, central and square to the van.',
    'Seat the tallest person who will travel in the seat, upright, in each belted position.',
    'Check that their head is clear of the D pillar, the roof, any roof rib and any fittings, and that there is nothing hard or sharp within reach of the head.',
    'If the head is not clear of the D pillar, move the seat forward and check again. If it is not clear of the roof or a roof rib, moving the seat forward may not help: the roof can be lower further forward.',
    'If clearance cannot be achieved at a position where the fixings can be secured as set out in section 7, the seat must not be used for travel by that person. Tell the vehicle owner in writing.',
])
para('Other checks at the chosen position:')
bullets([
    'The seat belt reels must be at least 20mm clear of the rear door window areas at any position. Check this with the rear doors or tailgate closed.',
    'Check for interference with blinds and curtains.',
    'Double check that the rear doors close without clashing.',
])

d.add_heading('7. Floor structure and fixing rules', 1)
p = d.add_paragraph(); r = p.add_run('Where the strength comes from. '); r.bold = True
p.add_run('The M12 grade 8.8 bolts are not the weak point of the installation. In the tests the seat held the M1 loads when fixed with 12 M12 bolts to a steel structure. In a vehicle, what decides whether the seat stays in place is the floor and how the load is spread into the vehicle structure: where each fixing lands, what it bears on underneath, and the plate under it. Give the floor, the chassis fixings and the spreader plates the most attention.')
para('Before drilling, go underneath and establish where every one of the 12 holes (6 in each ski) will come out at the chosen position. The rules below follow the DVSA guidance reproduced in Appendix A.')
bullets([
    'Holes 1 to 4 in each ski (the rear 8) must always be used. If any of them cannot be fixed as set out in this section, do not leave it out: move the seat, or stop and contact ROAM Systems.',
    'Use holes 5 and 6 in each ski (the front 4) wherever they can be reached. If one cannot be reached at the chosen position, record which one, and why, on the handover record. The seat was tested with all 12 holes bolted.',
    'Fix into structure wherever the position allows. Towards the rear of the range the rear holes pass through the rear chassis section; the holes forward of them pass through the thin floor section. As the seat is moved forward, fewer fixings meet the chassis section.',
    'Every fixing used must be secured on the underside with a plate. Where the rear fixings meet the rear chassis section, use the left-hand and right-hand chassis plates. At every other fixing use one of the 12 spreader plates, fitted with its radiused edges towards the floor.',
    'Factory captive nuts: where a chassis plate sits over a factory captive nut in the van, the plate must clear the nut. Do not remove the captive nut. If the hole in the plate does not clear the nut, open the hole up to 20mm round, no larger. There must still be solid plate all round the M12 bolt hole.',
    'Where a bolt is within 50mm of a chassis member, fold the spreader plate so the fold sits snugly against the member. Do not cut the plate down.',
    'Holes over the rear shock absorbers: on the VW T6 LWB measured by ROAM Systems, hole 6 on each side sits above a rear shock absorber. It can be drilled: there is a void above the shock with room for a spreader plate. Before drilling, check that the plate, the bolt end and the nut will be clear of the shock absorber and its mount.',
    'Do not fix the seat only to flat, unsupported floor panel. Where fixings do not meet structure, the load must be spread into structure.',
    'Do not use self-tapping screws or rivnuts for any seat fixing.',
    'Anti-crush tubes are not supplied. On the VW Transporter T6 the internal walls of the rear chassis section leave no room for them. Where a bolt passes through a hollow section that does allow one, fit an anti-crush tube.',
    'The installer is responsible for confirming that the vehicle structure at every fixing point is sound and suitable. If the floor or chassis at any fixing is corroded, damaged, or cannot be fixed to as set out here, stop.',
    'Make sure no hole will damage any component attached to the van, including brake lines, fuel lines, wiring and the exhaust. On the VW T6 LWB measured by ROAM Systems, the exhaust runs close under hole 2 on one side.',
])

fig('fig5_fixing_section.png', 140, 'Figure 5. Section through one fixing. Schematic, not to scale.')
fig('fig6_folded_plate.png', 130, 'Figure 6. Spreader plate folded against a chassis member. Schematic, not to scale.')
d.add_heading('8. Drilling', 1)
steps([
    'Mark all hole positions through the fixing holes in the skis.',
    'Drill using a long series 13mm drill bit (clearance for M12). A 250mm long bit is needed where a hole passes through the rear chassis section.',
    'Drill each hole on the line that brings it out where you established underneath. The pressings under the floor are not square, so some holes may need to run slightly out of square to the floor.',
    'Before drilling above the exhaust or any other component, move it or protect it. A 250mm bit can reach it.',
])

d.add_heading('9. Bolting down', 1)
steps([
    'Fit the M12 bolts with washers, the underfloor plates and nyloc nuts: holes 1 to 4 in each ski, and holes 5 and 6 wherever they can be reached.',
    'Choose the bolt length for each hole. After tightening, each bolt must pass fully through its nyloc nut with at least two full threads showing.',
    'Tighten each fixing until the ski, the floor and the plate are fully seated and the joint is solid. Do not tighten to the point where the ply, the floor or the chassis section starts to distort. Take particular care with bolts through the hollow chassis section.',
    'Check every fixing again once they are all tight.',
])

d.add_heading('10. Pods, bed frame and labels', 1)
bullets([
    'Small pod: place through the side door and attach to the rear seat using 2 M6 x 40mm dome head bolts. Fix the 2 floor brackets to the 12mm flooring ply using 16mm woodscrews.',
    'Slide-out pod: place through the side door and attach to the rear seat using 4 M6 x 40mm dome head bolts. Fix the 2 floor brackets to the 12mm flooring ply using 16mm woodscrews.',
    'With all three seat frames installed, check the operation of the lift-up seat. Ensure the shoot bolt aligns with the slotted pin hole.',
    'On the slide-out pod, release the catches and pull out the bed frame. Check the slot on the underside of the bed frame aligns with the bed catch mechanism on the small pod. The catch should secure the bed frame from closing.',
    'Fit one "not for use when travelling" label to each side bench, where anyone sitting there can see it.',
])

d.add_heading('11. Record and handover', 1)
para('Complete the handover record and give a copy to the vehicle owner, with the copies of the test summaries:')
bullets([
    'Vehicle registration, model and wheelbase',
    'Seat position used: distance from the ski heels to the lip of the van, in mm (not less than 80)',
    'Confirmation that the seat is central across the van',
    'Height of the tallest occupant checked for head clearance',
    'Confirmation that holes 1 to 4 in each ski are fixed with their plates, and which of holes 5 and 6 are fixed. For any front hole not fixed, the reason.',
    'Installer name, signature and date',
    'Space for the 500 mile fixing check: date, mileage, checked by',
])
para('Tell the vehicle owner that:')
bullets([
    'all the seat fixings must be checked for tightness after the first 500 miles;',
    'the side bench sections are for stationary use only;',
    'anyone taller than the occupant checked must not travel in the seat until head clearance has been checked for them.',
])

d.add_page_break()
d.add_heading('Appendix A. DVSA guidance referred to in this guide', 1)
para('The extracts below are quoted from the DVSA IVA M1 Inspection Manual (July 2025), sections 12, 15 and 19. This is the manual DVSA examiners use when a vehicle is presented for Individual Vehicle Approval. It is reproduced here as a benchmark for the installer. It is not a statement that an installation made with this kit will pass IVA.')
def item(title, quotes, note=None):
    para(title, bold=True)
    for q in quotes: quote(q)
    if note: para(note)
item('Use every fixing hole', ['ALL the mounting holes provided in each pedestal for securing the seat to the vehicle or tracking must be utilized.'],
     'This guide requires holes 1 to 4 in each ski and asks for holes 5 and 6 wherever they can be reached (section 7). Where a front hole is not used, the installation does not follow this point.')
item('Bolt grade', ['Bolts used in structural areas should be of grade 8.8 or better. Such bolts will be marked 8.8 or 12.9 on the hexagonal head'])
item('Loads on the fixings', ['On pedestals about 350mm high the upward load on the rear seat legs might well be in the region of 6 tonnes (three tonnes per seat pedestal).', 'In view of the extremely high loads, it is important that a thorough assessment of the load path from each anchorage to the vehicle structure is made.'])
item('Double seats with integral belts', ['Double seats fitted with integral three-point belts and two or three pedestals impart significantly higher loads into the vehicle floor than a single seat imparts. As a result, it is extremely difficult to restrain such a seat using simple reinforcements alone. Documentary evidence that the installation can satisfy the Directive requirements in-vehicle should be sought.'],
     'The ROAM rear seat is a double seat with integral three-point belts on two ski bases with six fixings each. The ROAM tests were carried out on a steel test structure, not in a vehicle.')
item('Spreader plates', ['load spreading plates at least 100 x 100 x 4mm thick.', 'spreader plates between the rear leg securing nuts and the underside of the vehicle floor.', 'Where the rear mounting bolts are located within 50mm of a chassis member, the plate may be folded (not reduced in size) to clear the obstruction and the fold should abut snugly against the chassis member.', 'Where spreader plates are fitted to seat or seat belt mountings they must be of adequate size and radiused to a minimum of 2.5mm, the radius must be presented towards the floor of the vehicle to avoid tearing the floor in the event of a frontal impact.'],
     'The plate size quoted is DVSA\'s figure for a typical fixed single seat.')
item('Slotted plates', ['Suitable arrangements must be in place (e.g., oversized washers) to prevent the nut or the head of the bolt from pulling through the slot in the plate.'])
item('Hollow sections', ['Seat or tracking mounting bolts that pass through hollow section reinforcing members should be fitted with “anti-crush tubes”.'])
item('Obstructions', ['In cases where a fastener lies above a box section, heat shield, fuel tank or other obstruction, it must pass into an object of similar strength to the other reinforcing members.'],
     'DVSA says this about seat tracking. The same principle is applied in this guide to the seat fixings.')
item('Fixings that are not acceptable', ['“Self-tapping” screws and “riv-nuts” are not considered as being of equivalent strength (unless documentary evidence can be provided).'])
item('Causes for concern', ['Seats mounted on flat panels, non-structural areas of vehicle floor or open channel section material.', 'Lack of load spreading plates.'])
item('Seats for stationary use only (motor caravans)', ['Any seats which are not for use when travelling on a public road must be clearly identified to users by means of a pictogram or a sign with appropriate text.'])
item('Head impact zone', ['“Head Impact Zone” is the area contactable by a spherical head 165mm in diameter, the top of which is adjustable between 736mm and 840mm above the seat reference point', 'In the case of a Motor caravan, Ambulance, Hearse or wheelchair accessible vehicle this section will only apply to the areas determined to be within the head impact zone for any “designated seating position in the rear of the vehicle”.'],
     'Fittings within the head impact zone must have radiused or blunted edges.')
para('Source: Driver and Vehicle Standards Agency, IVA M1 Inspection Manual, July 2025. © Crown copyright 2025. Contains public sector information licensed under the Open Government Licence v3.0. https://www.gov.uk/government/publications/iva-manual-for-vehicle-category-m1', italic=True)
d.save(sys.argv[1])

# ---------------- change table for owner approval ----------------
CHANGES = [
 ('Cover', 'Revision A DRAFT, 15 November 2026. NOT FOR ISSUE: fixings, spreader plates and position figures are to be confirmed on a vehicle.',
  'Revision B DRAFT, ON HOLD 7 December 2026: NOT FOR ISSUE. Not to be issued until approved by Romark. T6 figures come from one T6 LWB; a trial installation has not yet been carried out.',
  'Tells the installer plainly what the figures rest on. DECIDE: keep or remove the "no trial installation" sentence.'),
 ('3', 'Each ski has 6 fixing holes, 12 in total. All 12 must be used.',
  'Holes numbered 1 to 6 from the heel; centres 19, 55, 169, 301, 431, 625mm; rows 1114mm apart. Rear 8 (holes 1–4) always; front 4 (holes 5–6) wherever reachable.',
  'Owner ruling 15/11: all 12 where reachable, rear 8 mandatory. Hole centres from the SolidWorks model. CHECK: rear 8 = holes 1–4 each side (front 4 = 2 per side through the 2mm sheet).'),
 ('6', '(not covered)', 'Fit the seat central and square; rows symmetric about the chassis members; check underneath that each row is the same distance from its member.',
  'Owner ruling 19/11: seat central, symmetric about the members.'),
 ('6 and figure 4', 'Height bands (80–115mm up to about 1.68m; about 215mm for taller) based on the D pillar. Figure 4: "Move the seat forward for more head clearance".',
  'Height bands and D-pillar wording KEPT as Revision A. New bullet: moving forward does not give more clearance to the roof; in the measured T6 LWB a roof rib is the low point, average adult man about 50–60mm clear anywhere from 80 to 215mm, slightly less further forward; taller occupants less whatever the position. Figure 4: roof rib added; arrow note now "more clearance from the D pillar, not necessarily from the roof". Figure 3 unchanged.',
  'Owner roof measurements 17/11 (rib 1374mm above the floor): average man 59/55/50/49mm at 80/115/150/215mm. The D pillar still matters at the rear positions (Evolution Vans: 5ft 8in occupant hit it), so it adds the roof limit rather than replacing the D-pillar guidance.'),
 ('6, check step 4', 'If it is not clear, move the seat forward and check again.',
  'If not clear of the D pillar, move the seat forward and check again. If not clear of the roof or a roof rib, moving forward may not help: the roof can be lower further forward.', 'Same reason as above.'),
 ('7', 'Use all 12 fixing holes. Do not leave a fixing out because of an obstruction underneath.',
  'Rear 8 must always be used (never left out: move the seat or stop). Front 4 wherever reachable; any not fixed is recorded on the handover with the reason. "The seat was tested with all 12 holes bolted."',
  'Owner ruling 15/11. DECIDE: keep the sentence that the test used all 12 (true, and the installer should know it).'),
 ('7', '(not covered)', 'Factory captive nuts: plate must clear the nut; never remove the nut; if it does not clear, open the hole to 20mm round, no larger; solid plate must remain all round the bolt hole.',
  'Owner rulings 17/11 (raised by Evolution Vans). Worded to cover both earlier kits and new plates.'),
 ('7', '(not covered)', 'T6 LWB: hole 6 on each side sits above a rear shock absorber; it can be drilled into the void; check plate, bolt end and nut clear the shock and its mount.',
  'Owner correction 17/11 (L6 drillable). The 19/11 scan with the seat central puts both front fixings over the shocks. CHECK: the right side has the same void as the left.'),
 ('7', 'Underfloor plates: 12 spreader plates plus LH/RH chassis plates.', 'Unchanged.',
  'WITHDRAWN 07/12 (was INTERIM, approved 07/12). The bolt-row scan sections show per-bolt plates would leave holes 1, 2, 3 and 5 on floor panel. Your 17/11 layout (one underbody spreader per side for holes 1–5, own plate at hole 6) is now the basis of the redesign.'),
 ('7', 'Make sure no hole will damage ... the exhaust.', 'Adds: on the measured T6 LWB the exhaust runs close under hole 2 on one side.',
  'Underbody scan 19/11: exhaust underside about 210–225mm below the floor, directly under hole 2 on the exhaust side.'),
 ('8', 'Keep the drill bit perpendicular to the floor.',
  'Drill each hole on the line that brings it out where established underneath; the pressings are not square, so some holes may run slightly out of square. Move or protect the exhaust before drilling above it: a 250mm bit can reach it.',
  'Owner, 13/11: "I dont say square as the pressing underneath are not square". Revision A contradicted this. Exhaust step follows from the scan.'),
 ('9, 11', 'Fit all 12 bolts; confirm all 12 fitted; check all 12 after 500 miles.',
  'Fit holes 1–4 each side and 5–6 where reachable; handover records central fitting, which holes are fixed and why any front hole is not; "all the seat fixings" checked at 500 miles.', 'Follows from the 15/11 ruling.'),
 ('Appendix A', 'DVSA: "ALL the mounting holes ... must be utilized." (no note)',
  'Note added: this guide asks for the front 4 wherever reachable; where a front hole is not used, the installation does not follow this point.',
  'Your 15/11 ruling departs from the DVSA benchmark the guide quotes; the guide should not hide it. DECIDE: keep the note, or require all 12 again.'),
 ('Not changed', 'Section 2 (tests), bolts, plate sizes, drilling 13mm, two threads through the nut, labels, pods.', '', 'Test wording left exactly as approved.'),
]
c = Document()
cs = c.sections[0]; cs.left_margin = cs.right_margin = Mm(12); cs.top_margin = cs.bottom_margin = Mm(12)
from docx.enum.section import WD_ORIENT
cs.orientation = WD_ORIENT.LANDSCAPE; cs.page_width, cs.page_height = Mm(297), Mm(210)
c.styles['Normal'].font.name = 'Calibri'; c.styles['Normal'].font.size = Pt(9)
c.add_heading('Installation guide Revision B: changes from Revision A, for owner approval', 1)
p = c.add_paragraph(); r = p.add_run('ON HOLD (owner, 7 December 2026). The bolt-row scan sections show no seat hole reaches the rear chassis section on the measured T6 LWB, and per-bolt plates would put holes 1, 2, 3 and 5 on each side on floor panel. Revision B will not be issued. The seat position and underfloor plates are to be redesigned around the underbody spreader, and the guide will then state one position.'); r.bold = True
c.add_paragraph('7 December 2026. Revision B keeps every Revision A clause except those listed. Items marked DECIDE or CHECK are kept for the redesign.')
t = c.add_table(rows=1, cols=4); t.style = 'Table Grid'
for cell, h in zip(t.rows[0].cells, ('Section', 'Revision A', 'Revision B', 'Why / decision')):
    cell.text = ''; r = cell.paragraphs[0].add_run(h); r.bold = True
for row in CHANGES:
    cells = t.add_row().cells
    for cell, txt in zip(cells, row): cell.text = txt
t.autofit = False
for col, w in zip(t.columns, (22, 85, 95, 71)): col.width = Mm(w)
for row in t.rows:
    for cell, w in zip(row.cells, (22, 85, 95, 71)): cell.width = Mm(w)
c.save(sys.argv[2])
print('guide + changes written')
