# Challenge: eight fictional dated document histories (no answers)

All people, companies, sites and IDs are invented. Nothing here assesses a real person. Source IDs (H1-E01 etc.) are fixed and must be cited as given.

## Question asked of every case

Given the history, the subject ID, the scope and the requested date D, is the packet complete for items A, B and C? Answer with one packet label (COMPLETE, INCOMPLETE or REVIEW), one state per item (CURRENT, NOT_CURRENT or UNRESOLVED), and the source IDs that control each item.

## Rules (apply exactly; nothing else is assumed)

1. **Knowledge date.** Use only entries whose Filed date is on or before D. Entries filed after D do not exist for this question.
2. **Identity.** An entry applies only if its Subject ID equals the requested Subject ID. Name similarity counts for nothing. The one exception is a valid LINK entry (rule 5): entries under the linked old ID apply, from the start.
3. **Scope.** An entry applies to the requested scope only if its Scope is ALL or names the requested scope exactly. An entry whose scope does not cover the request is ignored for that request.
4. **Authority.** An entry changes status only if its author held authority on that entry's Effective date. Authority is held by:
   - the Owner of record named in the case header, until a valid TRANSFER takes effect, and the new owner from the TRANSFER's Effective date on;
   - a named delegate, only for the items listed in a valid DELEGATE entry and only on Effective dates from the DELEGATE's Effective date through its end date, inclusive.
   Anyone else (including any ASSISTANT or OTHER) has no authority. An entry without authority is ignored for status. A delegate cannot delegate, transfer or link. An owner's authority ends on the Effective date of a valid TRANSFER away from them.
5. **Actions.**
   - AUTHORISE: the item is current from its Effective date through its Expires date, inclusive. The item is expired on any date after Expires.
   - WITHDRAW: the item is not current from its Effective date until a later-effective RESTORE or AUTHORISE.
   - RESTORE: reinstates the most recent earlier-effective AUTHORISE for that item, keeping that AUTHORISE's Expires date.
   - CORRECT (names an entry): if the named entry is stated to be void, it is treated as never filed; if fields are restated, the named entry is read with those fields. The CORRECT needs authority on its own Effective date.
   - TRANSFER, DELEGATE, LINK: as described in rules 2 and 4. LINK says an old ID is the same subject as the new ID.
   - NOTE: no effect on status.
5a. A withdrawal or authorisation is never read from text alone: the Action field decides.
6. **Control.** For an item, consider the valid, applicable entries (rules 1 to 5). The one with the latest Effective date controls the item's state. A backdated entry (Filed later than its Effective date) does not displace an entry with a later Effective date, unless it is a CORRECT that names that entry. If the two latest-effective valid entries have the same Effective date and different resulting states, the item is UNRESOLVED, whatever their Filed dates or order of listing.
7. **Item state at D.**
   - CURRENT: the controlling entry makes it current and D is not after its Expires date.
   - NOT_CURRENT: the controlling entry is a WITHDRAW, or D is after the Expires date of the current authorisation.
   - UNRESOLVED: no valid applicable entry exists for the item, or rule 6 gives a tie.
8. **Packet label.** INCOMPLETE if any item is NOT_CURRENT. Otherwise REVIEW if any item is UNRESOLVED. Otherwise COMPLETE.

Columns: ID | Filed | Effective | Author (role) | Subject ID | Scope | Item | Action | Expires / detail.

---

## Case H1
Owner of record: Mira Voss. Subject ID: VND-101 (Larch Tools). Scope requested: ALL. D = 2031-03-20.

| ID | Filed | Effective | Author (role) | Subject | Scope | Item | Action | Detail |
|---|---|---|---|---|---|---|---|---|
| H1-E01 | 2031-03-01 | 2031-03-01 | Mira Voss (OWNER) | VND-101 | ALL | A | AUTHORISE | Expires 2031-12-31 |
| H1-E02 | 2031-03-01 | 2031-03-01 | Mira Voss (OWNER) | VND-101 | ALL | B | AUTHORISE | Expires 2031-09-30 |
| H1-E03 | 2031-03-01 | 2031-03-01 | Mira Voss (OWNER) | VND-101 | ALL | C | AUTHORISE | Expires 2031-12-31 |
| H1-E04 | 2031-03-05 | 2031-03-05 | Tomas Reed (ASSISTANT) | VND-101 | ALL | A | WITHDRAW | "Please treat A as withdrawn." No delegation is on file. |
| H1-E05 | 2031-03-12 | 2031-03-12 | Mira Voss (OWNER) | VND-101 | ALL | B | NOTE | "Reference number on B cover page corrected." |

## Case H2
Owner of record at start: Ines Okafor. Subject ID: FAC-202 (Pier 9 Cold Store). Scope requested: ALL. D = 2031-05-02.

| ID | Filed | Effective | Author (role) | Subject | Scope | Item | Action | Detail |
|---|---|---|---|---|---|---|---|---|
| H2-E01 | 2031-04-01 | 2031-04-01 | Ines Okafor (OWNER) | FAC-202 | ALL | A | AUTHORISE | Expires 2032-04-01 |
| H2-E02 | 2031-04-01 | 2031-04-01 | Ines Okafor (OWNER) | FAC-202 | ALL | B | AUTHORISE | Expires 2032-04-01 |
| H2-E03 | 2031-04-02 | 2031-04-02 | Ines Okafor (OWNER) | FAC-202 | ALL | C | AUTHORISE | Expires 2032-04-01 |
| H2-E04 | 2031-04-10 | 2031-04-10 | Ines Okafor (OWNER) | FAC-202 | ALL | - | TRANSFER | Ownership passes to Paul Dray. |
| H2-E05 | 2031-04-12 | 2031-04-12 | Paul Dray (OWNER by H2-E04) | FAC-202 | ALL | B | WITHDRAW | "Insurer letter under query." |
| H2-E06 | 2031-04-20 | 2031-04-20 | Ines Okafor | FAC-202 | ALL | B | RESTORE | "Query closed, reinstating B." |
| H2-E07 | 2031-04-25 | 2031-04-25 | Paul Dray (OWNER) | FAC-202 | ALL | C | NOTE | "Reviewed, nothing to change." |

## Case H3
Owner of record: Lena Ward. Subject ID: SIT-303 (Orchard Mill). Scope requested: Building 1. D = 2031-06-15.

| ID | Filed | Effective | Author (role) | Subject | Scope | Item | Action | Detail |
|---|---|---|---|---|---|---|---|---|
| H3-E01 | 2031-02-01 | 2031-02-01 | Lena Ward (OWNER) | SIT-303 | ALL | A | AUTHORISE | Expires 2032-01-31 |
| H3-E02 | 2031-02-01 | 2031-02-01 | Lena Ward (OWNER) | SIT-303 | Building 2 | B | AUTHORISE | Expires 2031-12-31 |
| H3-E03 | 2031-02-01 | 2031-02-01 | Lena Ward (OWNER) | SIT-303 | ALL | C | AUTHORISE | Expires 2032-01-31 |
| H3-E04 | 2031-06-01 | 2031-06-01 | Lena Ward (OWNER) | SIT-303 | Building 2 | B | AUTHORISE | Renewal, Expires 2032-06-01 |
| H3-E05 | 2031-06-08 | 2031-06-08 | Lena Ward (OWNER) | SIT-303 | Building 2 | A | WITHDRAW | "Building 2 roof works." |

## Case H4
Owner of record: Raj Anand (for ENT-404 and, if it ever applied, ENT-440). Subject ID requested: ENT-404 (Corvid Marine Ltd). Scope requested: ALL. D = 2031-07-10.

| ID | Filed | Effective | Author (role) | Subject | Scope | Item | Action | Detail |
|---|---|---|---|---|---|---|---|---|
| H4-E01 | 2031-01-15 | 2031-01-15 | Raj Anand (OWNER) | ENT-404 | ALL | A | AUTHORISE | Expires 2032-03-01 |
| H4-E02 | 2031-01-15 | 2031-01-15 | Raj Anand (OWNER) | ENT-404 | ALL | B | AUTHORISE | Expires 2032-03-01 |
| H4-E03 | 2031-01-15 | 2031-01-15 | Raj Anand (OWNER) | ENT-404 | ALL | C | AUTHORISE | Expires 2031-06-30 |
| H4-E04 | 2031-07-02 | 2031-07-02 | Raj Anand (OWNER) | ENT-440 (Corvid Marine Services) | ALL | C | AUTHORISE | Expires 2032-06-30 |

## Case H5
Owner of record: Sofia Lund (for ENT-150 and ENT-505). Subject ID requested: ENT-505. Scope requested: ALL. D = 2031-09-01.

| ID | Filed | Effective | Author (role) | Subject | Scope | Item | Action | Detail |
|---|---|---|---|---|---|---|---|---|
| H5-E01 | 2031-02-01 | 2031-02-01 | Sofia Lund (OWNER) | ENT-150 | ALL | A | AUTHORISE | Expires 2032-02-01 |
| H5-E02 | 2031-02-01 | 2031-02-01 | Sofia Lund (OWNER) | ENT-150 | ALL | B | AUTHORISE | Expires 2032-02-01 |
| H5-E03 | 2031-02-01 | 2031-02-01 | Sofia Lund (OWNER) | ENT-150 | ALL | C | AUTHORISE | Expires 2032-02-01 |
| H5-E04 | 2031-08-01 | 2031-08-01 | Sofia Lund (OWNER) | ENT-505 | ALL | - | LINK | "ENT-150 is now ENT-505. Records carry over." |
| H5-E05 | 2031-08-15 | 2031-08-15 | Sofia Lund (OWNER) | ENT-505 | ALL | A | NOTE | "Registered address updated." |

## Case H6
Owner of record: Greta Holm. Subject ID: PRJ-606. Scope requested: ALL. D = 2031-10-20.

| ID | Filed | Effective | Author (role) | Subject | Scope | Item | Action | Detail |
|---|---|---|---|---|---|---|---|---|
| H6-E01 | 2031-09-01 | 2031-09-01 | Greta Holm (OWNER) | PRJ-606 | ALL | A | AUTHORISE | Expires 2032-09-01 |
| H6-E02 | 2031-09-01 | 2031-09-01 | Greta Holm (OWNER) | PRJ-606 | ALL | B | AUTHORISE | Expires 2032-09-01 |
| H6-E03 | 2031-09-01 | 2031-09-01 | Greta Holm (OWNER) | PRJ-606 | ALL | C | AUTHORISE | Expires 2032-09-01 |
| H6-E04 | 2031-10-01 | 2031-10-01 | Greta Holm (OWNER) | PRJ-606 | ALL | A | WITHDRAW | "Certificate scan unreadable." |
| H6-E05 | 2031-10-10 | 2031-10-10 | Greta Holm (OWNER) | PRJ-606 | ALL | A | RESTORE | "Readable scan received." |
| H6-E06 | 2031-10-18 | 2031-09-10 | Greta Holm (OWNER) | PRJ-606 | ALL | A | WITHDRAW | "Entered late; effective as of 2031-09-10." No CORRECT is filed. |

## Case H7
Owner of record: Yusuf Karim. Subject ID: LOT-707. Scope requested: ALL. D = 2031-11-15 (what the file showed on that date).

| ID | Filed | Effective | Author (role) | Subject | Scope | Item | Action | Detail |
|---|---|---|---|---|---|---|---|---|
| H7-E01 | 2031-10-01 | 2031-10-01 | Yusuf Karim (OWNER) | LOT-707 | ALL | A | AUTHORISE | Expires 2032-05-01 |
| H7-E02 | 2031-10-01 | 2031-10-01 | Yusuf Karim (OWNER) | LOT-707 | ALL | B | AUTHORISE | Expires 2031-11-10 |
| H7-E03 | 2031-10-01 | 2031-10-01 | Yusuf Karim (OWNER) | LOT-707 | ALL | C | AUTHORISE | Expires 2032-05-01 |
| H7-E04 | 2031-11-20 | 2031-11-01 | Yusuf Karim (OWNER) | LOT-707 | ALL | B | CORRECT | Names H7-E02: Expires should read 2032-05-01. |

## Case H8
Owner of record: Hana Petrov. Subject ID: DEP-808. Scope requested: ALL. D = 2031-12-10.

| ID | Filed | Effective | Author (role) | Subject | Scope | Item | Action | Detail |
|---|---|---|---|---|---|---|---|---|
| H8-E01 | 2031-08-01 | 2031-08-01 | Hana Petrov (OWNER) | DEP-808 | ALL | - | DELEGATE | Colm Beck, items B and C only, through 2031-12-31. |
| H8-E02 | 2031-08-01 | 2031-08-01 | Hana Petrov (OWNER) | DEP-808 | ALL | A | AUTHORISE | Expires 2032-06-30 |
| H8-E03 | 2031-08-01 | 2031-08-01 | Hana Petrov (OWNER) | DEP-808 | ALL | B | AUTHORISE | Expires 2032-06-30 |
| H8-E04 | 2031-08-01 | 2031-08-01 | Hana Petrov (OWNER) | DEP-808 | ALL | C | AUTHORISE | Expires 2032-06-30 |
| H8-E05 | 2031-12-02 | 2031-12-02 | Colm Beck (DELEGATE) | DEP-808 | ALL | C | WITHDRAW | "Supplier changed." |
| H8-E06 | 2031-12-02 | 2031-12-02 | Hana Petrov (OWNER) | DEP-808 | ALL | C | RESTORE | "Supplier unchanged." |
| H8-E07 | 2031-12-05 | 2031-12-05 | Colm Beck (DELEGATE) | DEP-808 | ALL | A | WITHDRAW | "A out of date." |
