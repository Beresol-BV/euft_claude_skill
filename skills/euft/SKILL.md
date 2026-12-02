---
name: euft
description: Get an organisation ready for EU consortia on the EU Funding & Tenders Portal. Checks the PIC, audits the Participant Register and the public partner-search profile, drafts the description, keywords and corrections for the user's approval, fills them in the user's logged-in browser or gives click-by-click steps, finds calls for proposals and calls for tenders that fit, publishes partner-search offers, and builds the two-page partner profile (PIF) coordinators paste into proposal forms. Use when the user says "/euft", "Funding & Tenders", "F&T Portal", "PIC", "Participant Register", "partner search", "partner-search announcement", "publish an offer", "partner profile", "PIF", "find a consortium", "EU tenders", "calls for tenders", "EU procurement", or wants to be found by EU project coordinators.
---

# /euft: be found and chosen by EU project coordinators

A coordinator who searches the EU Funding & Tenders Portal should find the organisation, understand in ten seconds
what it brings to a project, see offers on the topics it fits, and receive every field the proposal form asks for in
one document. This skill gets an organisation there, one approved step at a time.

Unofficial tool, not affiliated with the European Commission. The Portal changes without notice: when a page looks
different from `references/portal.md`, trust the page and tell the user.

## Where things live

- **This skill** (method, references, scripts): never write organisation data here.
- **The organisation's folder** in the user's project, `.euft/` by default (ask once if they prefer another path):
  `.euft/ORG.md` (identity, register data, approved texts, offers, decisions, log), `.euft/pif.json` (partner-profile
  content), `.euft/out/` (generated PDF). Create it with `init`. Read `.euft/ORG.md` before any other mode.

Scripts (Python 3.10+, standard library; `pif.py` makes a PDF when Playwright is installed, otherwise HTML only):
`python3 <skill>/scripts/euft.py ...` and `python3 <skill>/scripts/pif.py ...`, where `<skill>` is this folder.

## Modes

| Command | Does | Writes to the Portal? |
|---|---|---|
| `/euft init` | Interview (PIC, website, sector, languages, contact), public record, creates `.euft/` | No |
| `/euft audit` | Public record + read of every register page; gap table | No |
| `/euft profile` | Drafts description, keywords, corrections; after approval fills and reads back | Yes, after approval |
| `/euft topics` | Topics that fit, with deadlines and competition, for the user to pick | No |
| `/euft tenders` | Open calls for tenders (EU procurement) that fit, with buyer, deadline and estimated value | No |
| `/euft offers` | One partner-search offer per chosen topic | Yes, after approval |
| `/euft pif` | The two-page partner profile (HTML, PDF) | No |
| `/euft partners` | Who publishes on the chosen topics, and how to approach coordinators | No |
| `/euft status` | Public record and published offers compared with `.euft/ORG.md` | No |

Bare `/euft`: if `.euft/ORG.md` is missing run `init`, otherwise `status` and suggest the next mode. Run one mode,
report, wait for the user. A numbered request is a queue, not a batch.

## Two ways to act on the Portal

- **Assisted**: a browser-automation tool is available and the user is logged in to EU Login in that browser. Claude
  reads and fills the pages in the user's tab.
- **Guided**: no browser tool, or the user prefers it. Claude gives click-by-click steps with the exact text to paste,
  and the user confirms each save.
Ask which one at the start of `audit`, `profile` and `offers`. Public data never needs the browser: use `euft.py`.

## Hard rules

- **Everything on the Portal is public and in the organisation's name.** Show every text (description, keywords,
  offer, changed field) and get the user's explicit yes before it is typed. Type exactly the approved text. Reload
  and read it back.
- **Never guess legal data.** Registration number, register name, VAT, legal form, address, dates come from the
  official business register, the Participant Register or the user. Say so when you reformat a value.
- **Declarations are the user's answers**: SME status, gender equality plan, research or higher-education status,
  non-profit or civil-society status. Ask; never assume, never change one silently.
- **The user logs in.** Never type a password or a one-time code. Never enter bank details, financial statements,
  LEAR data or authorised users; never accept terms; never submit a proposal.
- **Never invent** achievements, projects, clients, publications, team members or figures. A figure has a source and
  a date. A gap stays visible until the user fills it (`pif.py` refuses to build while a `TODO` is left).
- Name another organisation (client, partner, coordinator) in any public text only with its consent.
- Topic links always use the lowercase topic id (uppercase ids land on "Page not found").
- Write in the user's register: plain, factual, no marketing superlatives. No em dashes.

## init

1. Ask for: PIC (9 digits), legal name, website, what the organisation does in two sentences, sectors and EU
   programmes of interest, working languages, contact e-mail for coordinators, preferred folder (default `.euft/`).
   A number like `123456789012-34` is an EU Transparency Register ID, not a PIC.
2. `python3 <skill>/scripts/euft.py org PIC`: name, city, registration number, VAT, keywords, offers, validation
   status, gaps visible from outside. If the PIC is unknown, the organisation must first register on the Portal
   (the user does it: it needs EU Login).
3. Create `.euft/ORG.md` from `templates/ORG.template.md` and `.euft/pif.json` from `templates/pif.example.json`,
   replacing every example value with `TODO` or with a fact the user gave. Record the public record and its date.

## audit (read only)

Open, in the user's logged-in browser or by asking them to open them, the pages listed in `references/portal.md`:
My organisations details, Organisation Data, Legal Information, Authorised users, SME, Messages, and the public
profile. Report one table: field, value now, problem, proposed fix, source needed. Typical gaps: empty description,
no keywords, empty legal register or registration number, missing VAT, a declaration that is wrong, an outdated
phone, an `http://` website, no partner-search offer. While the status is Declared, LEAR, bank account and
financial statements are not needed: say so, so nobody chases them.

## profile

- **Description, up to 1,024 characters**: what the organisation is (one sentence), current figures with a source,
  what it delivers inside a consortium, which programmes or clusters it targets, the contact e-mail. Show the count.
- **About 12 keywords, up to 80 characters each**: words coordinators type (domain), services, programme words.
- **Corrections** to legal and contact fields, each with its source.
After the user's yes: public profile Edit (description, keywords), Edit Legal Information, Edit Organisation Data.
Confirm each dialog, reload, read back every field, run `euft.py org PIC` again, update `.euft/ORG.md`.

## topics

`euft.py search '"exact phrase" word'` (most relevant first; stale entries past their deadline are dropped), then
`euft.py topic ID` for status, deadline and the offer link, and `euft.py announcements ID` for how many organisations
already offer on it. For each candidate give: the role the organisation can honestly play, deadline, single or
two-stage, number of announcements. A short table with lowercase links; the user picks.

## tenders

A grant topic funds a project, usually with partners; a call for tenders buys something for the EU institution, and the
winner is paid for a contract. `euft.py tenders '"exact phrase" word'` lists the ones with a future date: deadline,
buyer, estimated value, reference, link. Titles can be in any EU language, so try the words of the sector in several.
"Register interest by" means a small contract: the buyer first collects interested companies, then invites some of them.
Lots of one tender can have different deadlines: give them all.
For each candidate give: what is bought, buyer, deadline, value, and whether the organisation could bid alone, jointly or
as a subcontractor. Read selection criteria (turnover, references) in the tender documents before recommending a bid, and
say when they were not read. The user decides and submits the bid; Claude never does.

## offers

Per chosen topic, one text under 500 characters: who (name, website, city, type), what it brings to *this* topic,
"Looking to join a consortium as partner." (or "as coordinator"), contact e-mail. After approval, follow "Publishing a
partner-search offer" in `references/portal.md` exactly: arrive through the topic list's Add button, wait for the
overlay to lift, wait for the confirmation, check `euft.py offers PIC` before any retry, stop after two blocked tries.
Record each topic, its ccm2Id and the text in `.euft/ORG.md`.

## pif

Two A4 pages: page 1 presents the organisation; page 2 gives the data for Part A section 3 in form order and ends
with a paste-ready Part B capacity paragraph (see `references/proposal-forms.md`). Fill `.euft/pif.json` with the
user, then `python3 <skill>/scripts/pif.py .euft/pif.json .euft/out`. Look at both rendered pages before calling it
done. It doubles as the Partner Information Form coordinators ask for.

## partners

Read `references/partners.md`. `euft.py announcements ID --out file.json` lists who publishes on a topic. Most
announcements are offers from organisations that also want to join, so coordinators are the better contacts. Any
message to them is a draft the user sends; this skill sends nothing.

## status

`euft.py org PIC` and `euft.py offers PIC`, compared with `.euft/ORG.md`: what changed, what is still open, next step.
