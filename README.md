# wis-python-course-assignments
My assignments for the Weizmann Python course.

Under **RNA Isolation**, the Direct-zol RNA Miniprep workflow covers samples
already lysed in TRIzol or a compatible reagent. Enter a shared lysate volume
and sample count, choose an elution volume and whether to include the
recommended DNase treatment, then calculate or download the Word protocol.
Quantities are totals without excess; sample lysis is not calculated. Check
the supplied kit manual and safety procedures before use. Phenol-chloroform
is a separate method and is not included in this workflow.

LabProtocol's **cDNA Synthesis** workflow calculates RNA and DDW volumes for
a chosen RNA mass per sample (typically 200–500 ng), bringing each sample to
14 µL. Select random hexamer or poly-dT primers for the 6 µL cDNA mix; the
app includes 0.5 µL RNase inhibitor per reaction after the enzyme. The mix
includes at least two extra reactions and can be exported with the RNA
preparations and thermal cycler program as a Word document.

In LabProtocol, expand **Cell Transfection** to choose a transfection type
on the same page.

Choose **Build a complete experiment** to enter a name, background and aim, and
overall method, then add and reorder configured transfection protocols and
user-written custom steps. Generate each transfection protocol and select
**Add this protocol to the experiment** to include it. Edit a transfection
step from the builder and add the updated protocol again to replace it.
Save an editable JSON experiment file and open it later to continue editing;
the browser-tab draft alone is not permanent. Reopened transfection steps are
recalculated using the current app version and should be reviewed again.
Download the combined Word
document separately. Custom steps are not generated or validated by the app;
review them and confirm compatibility between all steps before use.

Add a **plate layout** experiment step to choose plate formats and quantities
and define separate lists of cell types and treatments. Assign either
independently to selected wells, rows or columns; missing values are marked
as not assigned in the layout and Word document.
Open multiple input fields for each list, fill them in, and use **Add all**
to add the entries together. Filled fields must be added or cleared before
saving an editable file or exporting.
Click individual wells or drag between wells to select or deselect a
rectangular area. Dragging from a selected well removes the area from the
selection; dragging from an unselected well adds it.
Layouts are saved in the editable experiment file and illustrated in its Word
document. They are independent of transfection calculations: check that well
assignments and calculated quantities agree. Individual transfection
protocols no longer create an automatic well layout.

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
