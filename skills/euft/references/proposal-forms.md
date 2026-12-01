# What coordinators need from a partner (Part A, section 3, and Part B)

Source: the F&T IT How-To page "Proposal forms"
(webgate.ec.europa.eu/funding-tenders-opportunities/spaces/IT/pages/8913486) and the Horizon Europe application form,
read in November 2026. Coordinators type these fields for every participant, so the two-page profile (PIF) gives them
in this order. Other programmes (Digital Europe, LIFE, Erasmus+, AGRIP, CERV...) ask for a similar subset.

## Part A, section 3: one block per participant

1. **Organisation data, read from the PIC**: legal name, short name, address, VAT, legal form, registration,
   statuses (SME, research organisation, higher education, public body, non-profit), gender equality plan. Anything
   wrong here is fixed in the Participant Register, not in the proposal.
2. **Departments carrying out the work** (or "same as organisation").
3. **Main contact person**: title, first name, last name, gender, position, e-mail, phone. Gender is a form field:
   never infer it from a name; the person tells.
4. **Researchers involved**: name, gender, nationality, career stage, role in the project, ORCID or other identifier.
   For an organisation without researchers, leave it to the coordinator.
5. **Role of the organisation** (tick-boxes): Research performer; Technology developer; Testing or validation of
   approaches and ideas; Co-definition of research and market needs; Civil society representative; Policymaker or
   regulator, including standardisation body; Research or innovation funder; Teaching application; Education;
   Communication, dissemination and engagement; Provision of research and technology infrastructure; Co-design of its
   research; International cooperation; Other. Pick the three or four that are true and say in one line why.
6. **Up to 5 achievements relevant to the call**: publications, widely used datasets, software, goods, services.
   Tag each (SOFTWARE, DATASET, SERVICE, PUBLICATION).
7. **Up to 5 previous projects or activities** connected to the subject. If the organisation has had no EU-funded
   project, say so plainly and give the closest real activities.
8. **Significant infrastructure or major technical equipment** relevant to the work.
9. Gender equality plan (repeated from the register in some programmes).

## Part B, "capacity of the participants"

One paragraph per partner: who they are, what in their track record proves they can do their tasks, what they do in
this project. The PIF ends with a paste-ready version of about 90 words.

## Questions coordinators ask in their first replies

Prepare the answer to each before the first call; most of them belong on page 2 of the PIF.
- PIC and EU experience. If none, say so, and give the nearest real experience.
- Team and capabilities: who, which skills, how many people.
- Role in the proposal and effort in person-months. A safe line before the work plan exists: "effort is set with the
  coordinator once the work plan exists".
- Form of participation: beneficiary, affiliated entity, associated partner, or subcontracted service.
- Data, software, API access and intellectual property for partners: usually "agreed in the consortium agreement".
- GDPR and the personal data the organisation holds; working and product languages.
- Other partners and the coordinator: say only what is confirmed; never name another organisation without its consent.

## Rules for the PIF

- Two A4 pages. Page 1 presents, page 2 fills forms. Figures with their source and date.
- Never invent achievements, clients, projects, publications or team members. `pif.py` refuses to build while a `TODO`
  is left, and reports each one by field.
- Name a client or partner only with its consent.
- Look at both rendered pages (no overflow, no clipped text) before anyone sends it.
