# Integrated Process Development, Simulation and Digital Quality Analysis of Biodiesel Production from Waste Cooking Oil

A local academic engineering application for transesterification stoichiometry, measured quality entry, an interactive process schematic, sensitivity plots and PDF reporting. It is a simplified batch model, not an industrial simulator or product certification tool.

## Run locally

Python 3.10+ is recommended.

```powershell
cd biodiesel-lab
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000. API docs are at `/docs`.

## Model and assumptions

The configurable representative triglyceride is triolein (MW 885.45 g/mol); methyl oleate is used as representative FAME (296.49 g/mol) and glycerol MW is 92.094 g/mol. Reaction: triglyceride + 3 methanol → 3 FAME + glycerol. Oil volumes use user-entered density; oil mass inputs are accepted directly. Methanol volume uses 791.8 kg/m³ at 20°C as a fixed conversion approximation. Purity reduces available methanol. An explicit experimental conversion is required for an estimated operating batch; absent it, only a stoichiometric ceiling is calculated. The ceiling assumes complete reaction solely as a theoretical upper bound, not as a prediction. A limited methanol supply caps conversion. Practical separation losses, side reactions, equilibrium, FFA neutralization, catalyst kinetics and heat/mass transfer are not modelled.

Mass balance is closed on reacted triolein/methanol and unreacted oil/methanol. Catalyst, water, soap and wash streams are excluded from that reaction-only basis and shown as separately fed/omitted streams. A laboratory actual product amount is compared to the calculated ceiling; without a conversion input it does not establish reaction conversion because recovery losses are unknown.

Sensitivity graphs are explicitly illustrative normalized response scenarios, not correlations or experimental predictions. No quality value is inferred from feed quantities. Quality status is assessed only for laboratory values entered by the user. Standards are separate and selectable. The ASTM summary uses ASTM D6751-24 selected limits (public AFDC summary); EN values show selected EN 14214:2012+A2:2019 values. IS 15607:2022 is listed as a standard edition but its full limits are not reproduced because the normative document is not publicly available here; consult BIS for the full controlled specification. Standards can change; verify applicable editions before engineering or commercial use.

## Test and example

Run `python -m unittest discover -s tests -v`. Example API payload is in `examples/sample_case.json`; its explicit 90% conversion is user-supplied example data, not a default assumption in the calculation engine.

## Sources for standard edition/selected limits

- [ASTM D6751-24 current edition](https://store.astm.org/standards/d6751)
- [AFDC selected ASTM D6751 limits](https://afdc.energy.gov/fuels/biodiesel-specifications)
- [BIS LIMS: IS 15607:2022](https://lims.bis.gov.in/home_lab_scope/2160/)
- [BIS standards overview](https://bis.gov.in/wp-content/uploads/2022/04/IndianStandardsforpetroleumproducts.pdf)
- [IEA-AMF fuel properties and EN 14214 comparison](https://iea-amf.org/content/fuel_information/fatty_acid_esters/fuel_properties)
---

## 5. Application Workflow

The application follows a sequential workflow in which raw material specifications are provided first, followed by reaction calculations, quality evaluation and process analysis.

The general workflow is:

```text
Raw Material Selection
        |
        v
Feedstock and Reactant Input
        |
        v
Operating Condition Specification
        |
        v
Stoichiometric Calculations
        |
        v
Material Balance Evaluation
        |
        v
Biodiesel Production Estimation
        |
        v
Quality Parameter Assessment
        |
        v
Interactive Process Representation
        |
        v
Graphical and Sensitivity Analysis
        |
        v
Technical Report Generation
```

Each stage uses the available input data and calculation results from the preceding stages.

## 6. Output Interpretation

The application generates different categories of engineering results. Each result should be interpreted according to its calculation method and data source.

| Output category | Description |
|---|---|
| Raw material data | User-provided feedstock and reactant quantities |
| Stoichiometric results | Reaction-based theoretical calculations |
| Production estimates | Biodiesel and glycerol quantities based on specified conversion |
| Material balance | Distribution of reacted and unreacted components |
| Quality assessment | Evaluation of laboratory-entered fuel properties |
| Standard comparison | Comparison against selected specification limits |
| Process representation | Simplified visualization of production stages |
| Graphical analysis | Material distribution and illustrative sensitivity scenarios |

The application distinguishes between theoretical results, estimated results, experimental measurements and reference specifications to avoid misleading interpretation.

## 7. Data Handling and Reproducibility

The calculation engine uses structured input data to maintain consistency throughout the analysis.

The example dataset provided in the `examples` directory can be used to examine the expected input structure and calculation workflow.

The standards information is maintained separately in a JSON configuration file, allowing reference limits to be reviewed and updated without modifying the main calculation engine.

For reproducibility:

- Use consistent measurement units.
- Record the feedstock characteristics.
- Specify the reaction operating conditions.
- Provide experimental conversion only when supported by experimental information.
- Record actual biodiesel production separately from theoretical estimates.
- Enter laboratory measurements with their corresponding units and test methods.
- Identify the selected reference standard and edition.

The same input conditions should produce consistent calculation results, subject to the assumptions of the model.

## 8. Software Architecture

The application is organized into separate modules to maintain a clear distinction between engineering calculations, application routing, frontend presentation and reference data.

The backend is responsible for processing inputs and performing the calculation operations, while the frontend provides the interface for data entry and result visualization.

The main architectural components are:

**Calculation Layer**

Handles reaction stoichiometry, material balance, limiting reactant determination and biodiesel production estimation.

**Application Layer**

Provides the application interface, request handling and integration between the calculation engine and frontend.

**Reference Data Layer**

Maintains the configurable biodiesel quality specifications and standard comparison information.

**Presentation Layer**

Displays calculated results, quality assessments, process diagrams, charts and analytical summaries.

**Testing Layer**

Provides automated checks for important calculation functions and expected engineering behavior.

This modular arrangement allows individual components to be maintained and improved independently.

## 9. Validation and Engineering Considerations

The calculation engine includes unit handling, input validation and material balance checks to improve the reliability of numerical results.

The following considerations are important when interpreting application outputs:

- Stoichiometric production represents a theoretical reaction limit.
- Estimated production depends on the explicitly supplied conversion.
- Actual recovered biodiesel can differ from the calculated reaction product because of separation and purification losses.
- The representative triolein model does not fully describe the composition of every waste cooking oil feedstock.
- Quality compliance cannot be established without appropriate laboratory measurements.
- Illustrative sensitivity plots should not be interpreted as experimentally validated reaction kinetics.
- A simplified process schematic does not represent a complete industrial-scale simulation.

The application is intended for academic analysis, preliminary engineering calculations and educational process studies.

## 10. Repository and Project Access

**GitHub Repository:**

https://github.com/astitwasi-11/biodiesel-quality-analysis

The repository contains the application source code, calculation engine, reference specification data, example inputs and automated test files.

The project can be cloned and executed locally by following the installation instructions provided above.

## 11. Scope for Further Development

The existing application establishes a foundation for integrating biodiesel production calculations, process representation and digital quality analysis.

Further development may include:

- Incorporation of actual waste cooking oil fatty acid composition.
- Experimental determination of reaction conversion.
- Development of validated transesterification kinetic models.
- Improved estimation of separation and purification losses.
- Detailed modelling of methanol recovery.
- Experimental validation of sensitivity analysis.
- Integration of additional biodiesel quality test methods.
- Comparison of calculated production with experimentally recovered biodiesel.
- Development of statistical models using independently validated experimental datasets.

These extensions would improve the physical representation of the production process and strengthen the relationship between theoretical calculations and experimental observations.

---

**End of Project Documentation**
