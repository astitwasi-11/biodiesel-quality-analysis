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
