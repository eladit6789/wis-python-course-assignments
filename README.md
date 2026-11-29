# wis-python-course-assignments
My assignments for the Weizmann Python course.

LabProtocol also supports jetPEI/PEI transfection using the supplied laboratory
protocols. The 10 cm workflow uses 250 µL Opti-MEM per tube in place of the
newer example's 150 mM NaCl and dispenses the full calculated mixture per
dish, as selected by the user; confirm these deviations before use. Other
formats use the older PEI table and require a confirmed diluent volume per tube;
the two source protocols do not use the same dilution method.

LabProtocol includes a 24-well HBS/CaCl2 transfection workflow based on a
user-supplied laboratory example. It calculates treatment-specific DNA, pGEM,
water, 2.5 M CaCl2 and 2x HBS volumes and exports a Word protocol. The
procedure lists additions in order: DDW, automatic pGEM top-up, plasmids in
the order entered, CaCl2 and then 2x HBS. Confirm the
example's ambiguous timing and assay details before use; other vessel formats
are not supported by this example.

For all transfection methods, use the edit buttons to return to an earlier
setup step. The draft is retained in the current browser tab. Starting a new
protocol clears the draft. Review plasmid names and amounts after renaming a
treatment; newly added treatments use default plasmid rows.
