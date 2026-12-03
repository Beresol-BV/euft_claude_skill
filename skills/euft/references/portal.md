# EU Funding & Tenders Portal: pages, fields, limits and traps

Observed in late 2026 while setting up real organisations. Portal base:
`https://ec.europa.eu/info/funding-tenders/opportunities/portal`. The Portal changes without notice: if a page differs
from this file, trust the page and tell the user.

## Who can do what

- **Self-registrant**: whoever registered the organisation (there can be several). Can edit Organisation Data and Legal
  Information while the status is **Declared**. The user logs in to EU Login; Claude never types a password or a code.
- **LEAR** (Legal Entity Appointed Representative): nominated only **once validation has started**, normally when a
  proposal is selected for funding. Before that, the "Add LEAR" button does not exist.
- **Declared** (API `validationStatus` 31042521) = self-registered, not validated. Enough to be named in a proposal
  and to publish partner-search offers. **Validated** comes from the Central Validation Service, which asks for
  documents (registration extract, VAT proof, LEAR forms) during grant preparation.

## Pages (replace PIC)

| Page | URL | What is there |
|---|---|---|
| My organisations | `/screen/myarea/organisations/PIC/details` | Entry point after login |
| Organisation Data | `/participant/PIC/organisation-data` | Legal name, Business name, Address, Postal code, P.O. box, City, Registration country, Phone, Fax, Website, Official language. "Edit Organisation Data" |
| Legal Information | `/participant/PIC/legal-information` | Legal entity status, Legal entity type, Legal form, VAT number, Legal register, Registration number, Registration date, Legal entity qualification (profit or not), civil society organisation, International organisation, Research organisation, Secondary/Higher education establishment, **Gender equality plan**, Certifications. "Edit Legal Information" |
| Authorised users / LEAR | `/participant/PIC/authorised-users` | Self-registrants; LEAR explanation. Read only for Claude |
| Bank Accounts | `/participant/PIC/bank-account` | Only at grant preparation. **Claude never enters bank data** |
| Financial capacity | `/participant/PIC/financial-information` | Only when asked. The user does it |
| SME | `/dsfacts/PIC/sme` | SME self-assessment wizard and the status of the declaration |
| Additional organisation data | `/dsfacts/PIC/dsf` | Extra declarations |
| Messages | `/participant/PIC/messages` | Portal notices: read them in the audit |
| Archived documents | `/participant/PIC/documents` | Uploaded supporting documents |
| **Public profile** | `/screen/how-to-participate/org-details/PIC` | What coordinators see: description, keywords, published offers. A logged-in self-registrant sees **Edit** for description and keywords |
| Cascade call (a funded project's own call) | `/screen/opportunities/competitive-calls-cs/<callccm2Id>` | The `url` in the search index uses `ccm2Id` instead and opens an empty page |
| Topic | `/screen/opportunities/topic-details/<topic id in lowercase>` | Uppercase ids redirect (in JavaScript) to "Page not found", even though a plain HTTP request returns 200 |
| Topic announcements | `/screen/how-to-participate/topic-announcements/<ccm2Id>` | The partner-search list of a topic, with **Add** for a new offer. `euft.py topic ID` prints the ccm2Id and this link |

## Fields and limits

- **Public description: 1,024 characters.** Plain text. Written for a coordinator scanning dozens of profiles: what
  the organisation is, what it delivers inside a consortium, current figures with a source, the programmes and
  clusters it targets, the contact e-mail.
- **Keywords: about 12, each up to 80 characters**, added one by one; stored as tags and returned by the public
  search API within minutes. Mix domain terms, services and programme words.
- **Partner-search offer: short description up to 500 characters**, type "Expertise offer" (or "Expertise request"
  when looking for partners). Who (name, website, city, type), what it brings to *this* topic, the role sought
  ("Looking to join a consortium as partner." or "as coordinator"), contact e-mail.
- **Legal register and Registration number**: from the official business register (for example Spain: Registro
  Mercantil and sheet number; Netherlands: Kamer van Koophandel (KvK) Handelsregister and the 8-digit KvK number;
  Belgium: Crossroads Bank for Enterprises (KBO/BCE) and the enterprise number). If you add a prefix or change the
  format, say so to the user.
- **VAT number**: the public record shows when it is missing; fill it from the user's VAT registration.
- **Gender equality plan**: an official declaration. In Horizon Europe a GEP is an eligibility condition only for
  public bodies, research organisations and higher education establishments from Member States and associated
  countries; for a private company "No" does not affect eligibility. Ask; never leave a wrong "Yes" or "No".
- **Phone and website**: check them; registrations often carry an old phone or `http://` instead of `https://`.

## How edits behave

- Organisation Data and Legal Information open an edit dialog. A changed declaration opens a confirmation step; then
  the form is submitted. While the status is Declared, supporting documents are usually not requested. Reload and
  read every changed field back.
- The public description and keywords are saved from the public profile's Edit. Reload and read back; `euft.py org
  PIC` shows the keywords in the public record within minutes.

## Publishing a partner-search offer (the trap)

1. Open the topic page (lowercase id) or directly the topic-announcements link from `euft.py topic ID`.
2. In "Partner search announcements", **View / Edit**, then **Add**.
3. The form sits under a blocking overlay (`eui-block-content--blocked`). **Wait about 20 seconds** until it lifts.
   In assisted mode, check with
   `document.querySelectorAll('eui-block-content.eui-block-content--blocked').length` (0 = ready).
   **Reloading the add URL directly keeps it blocked**: always arrive through the list's Add button.
4. Select the organisation, choose "Expertise offer", paste the approved text, save.
5. **Wait for the confirmation before navigating away.** An offer can be published even if the page is left early:
   check the public profile or `euft.py offers PIC` before any retry, or a duplicate is posted.
6. If the form stays blocked after two tries, stop and switch that topic to guided mode (the user adds it by hand).

## Public search API (no login)

`scripts/euft.py` wraps it. The parts `query`, `languages` and `sort` go as multipart **JSON files**; plain form fields
answer "internal error". `apiKey=SEDIA` for calls and topics (status 31094501 forthcoming, 31094502 open, 31094503
closed; the index keeps stale topics marked open, so filter by deadline). `type` 0 = calls for tenders, 1, 2 and 8 =
topics and other funding. In December 2026 about nine in ten tenders marked open or forthcoming were past or undated:
trust `deadlineDate`, or `cftEXARegistrationDeadline` for small contracts announced in advance. `apiKey=SEDIA_PERSON` for organisations
(`type ORGANISATION`, by `pic`) and announcements (`type ANNOUNCEMENT`, by `topics` or `pic`). The public description
of an organisation is not in the API: read it on the profile page.
