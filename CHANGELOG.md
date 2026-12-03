# Changelog

## 0.2.1 (December 2026)

`euft.py search`: calls opened by funded projects (cascade funding) now show their own title and a working link, and two
calls by the same project are no longer merged into one.

## 0.2.0 (December 2026)

Calls for tenders: new `/euft tenders` mode and `euft.py tenders` command (EU procurement on the Portal, with buyer,
deadline, estimated value and link). Past and undated entries that the Portal still marks as open are dropped.

## 0.1.0 (December 2026)

First public version: `/euft` skill with the modes init, audit, profile, topics, offers, pif, partners and status;
`euft.py` (Funding & Tenders Portal public search API) and `pif.py` (two-page partner profile); references on the
Portal's pages, fields and limits, the proposal forms, and finding coordinators; offline tests.
