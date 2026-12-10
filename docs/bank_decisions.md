| Pair | Evidence | Decision |
|---|---|---|
| IDFC Bank / IDFC First Bank | 24 of 24 months both sides, no overlap, renamed 2018 | merge to IDFC First Bank |
| Equitas Bank / Equitas SFB | 'Equitas Bank' only in 2024_11-12 beneficiary, no overlap | merge to Equitas Small Finance Bank |
| India Post Payment / Payments Bank | 24 of 24 months both sides, no overlap | merge to India Post Payments Bank |
| Suryoday / Suryodaya | 'Suryodaya' only in 2024_12, a spelling typo | merge to Suryoday Small Finance Bank |


## Regional Rural Banks (RRBs)

**Rule.** Each NPCI label keeps its own std_name (spelling and case variants merged).
Every label in a merged group shares one successor_name. All analysis groups by
successor_name. Source for the groups: RBI press release 2025-2026/1612
(https://www.rbi.org.in/scripts/BS_PressReleaseDisplay.aspx?prid=61728).

**Why.** NPCI alternates old and new labels (e.g. Baroda U.P. -> UP Gramin -> missing
-> Baroda U.P.), so label dates are not merger dates. successor_name makes the series
continuous.

| Group | Labels in data | successor_name |
|---|---|---|
| Andhra Pradesh | Andhra Pragathi, AP Grameena Vikas, Chaitanya Godavari, Andhra Pradesh Grameena | Andhra Pradesh Grameena Bank |
| Uttar Pradesh | Baroda U.P. (+ Baroda UP Gramin spelling), Uttar Pradesh Gramin | Uttar Pradesh Gramin Bank |
| Rajasthan | Rajasthan Marudhara Gramin, Rajasthan Gramin | Rajasthan Gramin Bank |
| Karnataka | Karnataka Gramin (+ stale label Pragathi Krishna, 2024_11) | Karnataka Grameena Bank |
| Bihar | Dakshin Bihar Gramin | Bihar Gramin Bank |
| Not merged | Kerala, Telangana, Sarva Haryana, Maharashtra Gramin | themselves |

**Extra decisions**
| Pair | Evidence | Decision |
|---|---|---|
| Baroda UP Gramin / Baroda U.P. Bank | 1 benef month (2024_11), no overlap | one std_name |
| Pragathi Krishna / Karnataka Gramin | PKGB ceased 2019; benef 23 + 1 = 24 | one std_name |
| Andhra Vikas / Andhra Pragathi | both present 2024_11-12 = two banks | separate std_name, same successor |

**Limitations**
- Series are not like-for-like across 1 May 2025. A merged entity's volume includes
  its constituents; the top-50 may show only some of them before the merger.
- Andhra group covers 11 of 12 FY2025-26 months (2025_10 missing, both sides).
- UP group covers 11 of 12 FY2025-26 remitter months (2026_01 absent from the NPCI
  file; treated as missing, not zero).
- Do not claim growth across the merger date for any RRB.

## Non-bank members (is_bank = N)

**Rule.** is_bank = Y only for RBI-licensed banks (commercial, small finance, payments,
rural, co-operative). The NPCI top-50 member lists also contain non-bank participants.
These get is_bank = N and bank_type = Non-bank. Bank rankings use is_bank = 'Y'.

| Name | What it is | Evidence | Decision |
|---|---|---|---|
| Axis / HDFC / ICICI Bank Credit Card | credit card line of a bank | 1 remitter month each (2025_08, 2025_09, 2025_09) | N, kept separate, not merged into parent |
| SBI Cards and Payment Services | card issuer, separate legal entity from SBI | 1 month (2025_09) | N |
| One Mobikwik Systems | wallet / fintech | 8 remitter and 24 beneficiary months | N |
| Tri O Tech Solutions | PPI issuer (FamApp), listed in RBI PPI statistics | 24 of 24 months both sides, avg 145.5 Mn remitter | N |

**Effect.** Tri O Tech is in the top 50 in every month, so the banks-only panel has at
most 49 banks per remitter month, fewer in months with the other non-banks. Step E
compares coverage for all members against banks only.

## Late decisions
| Pair | Evidence | Decision |
|---|---|---|
| Citi Bank / Citibank Corporate | beneficiary-only; 14 + 9 = 23 months, handover 2025_12 -> 2026_01, no overlap | merge to Citi Bank (medium confidence; no Q1 impact) |
| North East SFB / slice SFB | NESFB renamed slice Small Finance Bank on 11 Feb 2025 (RBI Second Schedule circular, 21 May 2025) | merge to Slice Small Finance Bank |

Corrected: Citibank Corporate bank_type was Co-operative, now Foreign.