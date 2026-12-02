# euft: a Claude skill for the EU Funding & Tenders Portal

Find EU funding and tenders that fit, and get your organisation found and chosen by EU project coordinators. `/euft` checks your PIC, audits your Participant
Register and public partner-search profile, drafts the description, keywords and corrections for your approval,
finds calls for proposals and calls for tenders, publishes partner-search offers on the topics that fit, and builds the two-page partner profile that coordinators
paste into proposal forms.

Works for any company, association, public body or research organisation registered on the
[EU Funding & Tenders Portal](https://ec.europa.eu/info/funding-tenders/opportunities/portal).

> Unofficial tool, not affiliated with or endorsed by the European Commission. The Portal changes without notice:
> the skill tells you when a page no longer matches what it expects.

## What it does

| Command | What happens | Changes anything on the Portal? |
|---|---|---|
| `/euft init` | Asks for your PIC and basics, reads your public record, creates your organisation folder | No |
| `/euft audit` | Reads every page of your registration and lists the gaps, with the fix and the source each needs | No |
| `/euft profile` | Drafts your public description (1,024 characters) and keywords; fills them after your yes | Yes, after your approval |
| `/euft topics` | Finds open and forthcoming topics that fit, with deadlines and how many organisations already offer on them | No |
| `/euft tenders` | Finds open calls for tenders (EU procurement) that fit, with buyer, deadline and estimated value | No |
| `/euft offers` | Writes one partner-search offer per topic you pick; publishes it after your yes | Yes, after your approval |
| `/euft pif` | Builds your two-page partner profile (PDF): page 2 follows the proposal form, Part A section 3 | No |
| `/euft partners` | Lists who publishes on your topics and how to approach coordinators (drafts only) | No |
| `/euft status` | Compares your public record and offers with your organisation file | No |

The partner profile it builds (fictional organisation):

<p>
<img src="examples/partner-profile-p1.png" width="48%" alt="Partner profile, page 1">
<img src="examples/partner-profile-p2.png" width="48%" alt="Partner profile, page 2: data for the proposal forms">
</p>

## Install

**Claude Code, as a plugin**

```
/plugin marketplace add Beresol-BV/euft_claude_skill
/plugin install euft@beresol
```

Then type `/euft:euft`, or `/euft` when no other command in your setup is called `euft`. Claude also starts it
on its own when you ask about your PIC, partner search or the Funding & Tenders Portal.

**Claude Code, as a plain skill**

```
git clone https://github.com/Beresol-BV/euft_claude_skill.git
cp -R euft_claude_skill/skills/euft ~/.claude/skills/euft      # every project on this machine
# or: cp -R euft_claude_skill/skills/euft .claude/skills/euft   # one project only
```

Then type `/euft`.

**Other Claude apps with custom skills:** the `skills/euft` folder is a standard skill (`SKILL.md` plus
references, scripts and templates). The scripts need code execution with network access; without a browser tool the
skill works in guided mode (see below).

## Requirements

- Python 3.10 or newer. `euft.py` uses only the standard library.
- For the PDF: `pip install playwright` and `python -m playwright install chromium`. Without it `pif.py` writes the
  HTML, which you can print to PDF from any browser (A4, background graphics on).
- An EU Login account that is a self-registrant (or LEAR) of the organisation, for the steps that change the Portal.

## Assisted or guided

- **Assisted**: if Claude has a browser tool and you are logged in to EU Login in that browser, Claude reads and fills
  the Portal pages in your tab, after your approval of every text.
- **Guided**: otherwise, Claude gives you click-by-click steps and the exact text to paste, and you confirm each save.

## Your data stays in your project

The skill never writes your organisation's data into itself. `/euft init` creates a folder in your project
(`.euft/` by default):

```
.euft/ORG.md      your PIC, register data, approved texts, published offers, decisions and log
.euft/pif.json    the content of your partner profile
.euft/out/        the generated profile (HTML and PDF)
```

Add `.euft/` to your `.gitignore` if the project is public.

## Safety rules the skill follows

- Everything on the Portal is public and in your organisation's name: every text is shown to you and typed only after
  your explicit yes, then read back.
- Legal data (registration number, VAT, legal form, address) comes from your official register or from you, never
  guessed. Declarations (SME, gender equality plan, research status) are your answers.
- Claude never types your password or one-time codes, never enters bank details, financial statements, LEAR data or
  authorised users, never accepts terms and never submits a proposal.
- Nothing is invented: achievements, projects, clients, team members and figures come from you, with sources. The
  profile builder refuses to run while a `TODO` is left.
- Other organisations are named in public texts only with their consent.
- The skill sends no e-mail.

## The scripts on their own

```
python3 skills/euft/scripts/euft.py org 123456789          # your public record and the gaps visible from outside
python3 skills/euft/scripts/euft.py search '"rural communities" data'
python3 skills/euft/scripts/euft.py tenders 'data'
python3 skills/euft/scripts/euft.py topic HORIZON-CL6-2027-02-COMMUNITIES-02
python3 skills/euft/scripts/euft.py announcements HORIZON-CL6-2027-02-COMMUNITIES-02 --out announcements.json
python3 skills/euft/scripts/euft.py offers 123456789
python3 skills/euft/scripts/pif.py skills/euft/templates/pif.example.json out
```

They read the Portal's public search API (no login, no key) and never write to the Portal.

## Contributing

Portal changes, new traps and fixes are welcome: see [CONTRIBUTING.md](CONTRIBUTING.md). Tests:
`python -m unittest discover -s tests -v`.

## Licence

MIT, see [LICENSE](LICENSE). Maintained by [Beresol](https://beresol.eu).
