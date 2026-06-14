# Reconciliation Root Cause Analysis

This analysis uses the current `outputs/reconciliation_diagnostics.csv` ordering and inspects the top 10 failed reconciliations against the real evidence snippets and source PDF registry. No business logic or matching rules were changed.

## 1. GAIL CCF CAYMAN SECURITIES LTD / US225436AA21

Source PDF(s):
- data/extracted/Courtney/005.01_BestÑtigung Goldman Sachs Courtney Master Fund per 19. MÑrz 2023.pdf
- data/extracted/Courtney/n_Beilage 22.2_BestÑtigung Goldman Sachs Courtney Star V Partners LLC vom 17. April 2023-1.pdf
- data/extracted/Courtney/n_Beilage 446.2 BestÑtigung Goldman Sachs Courtney MAP 204 Segregated Portfolio vom 17. April 2023-1.pdf (best evidence source)

Evidence snippet used:
```text
on GSCO’s and GSI’s book and reco rds for the accounts of the applicab le Fund on the dates indicated: Account Number Account Name Business Date SD Quantity ISIN 069133809 LSE SPC-FI54 SEGREGATED PORTFOLIO REF: COURTNEY 19.03.23 1,600,000 US225436AA21 069133809 LSE SPC-FI54 SEGREGATED PORTFOLIO REF: COURTNEY 19.03.23 465,000 US22546DAB29 Please note that, to the extent financing was extended against any of the Securities during any of the applicable time periods, standard collateral arr
```

Summary holding:
- claimant: GAIL CCF CAYMAN SECURITIES LTD
- normalized claimant: GAIL CCF CAYMAN SECURITIES LTD
- isin: US225436AA21
- amount: 2290000
- client_name: ABIGAIL
- fee_entity: ABIGAIL INVESTORS LP ACTING ON BEHALF OF CLIENT MANAGED FUNDS
- source_row: 12

Why it failed:
- The best evidence candidate comes from investor folder `Courtney` and was attributed to claimant `Courtney`. There are 12 evidence record(s) with the same ISIN, but none identify the summary claimant `GAIL CCF CAYMAN SECURITIES LTD`. The current strict matcher therefore stops before amount comparison. Current best-candidate amount difference: 690000.

Information required to connect the evidence to the claimant:
- A subfund-level or legal-entity identifier tying the Courtney evidence for ISIN US225436AA21 to the specific summary claimant GAIL CCF CAYMAN SECURITIES LTD. In practice this could be an explicit claimant/subfund name, an account-to-claimant mapping, or another deterministic portfolio key.

Where that information exists today:
- PDF text: No. The snippet shows security, amount, date/account/report metadata, but it does not name the summary claimant.
- investor folder metadata: No. The folder metadata only gives the top-level investor folder `Courtney`, not the target claimant `GAIL CCF CAYMAN SECURITIES LTD`.
- extracted evidence fields: No. The extracted evidence claimant is `Courtney` via `inherited_from_investor_folder`, which is still not the target claimant `GAIL CCF CAYMAN SECURITIES LTD`.
- nowhere in the current dataset: Yes. No field in the current evidence-side dataset provides the missing subfund/legal-entity routing key. The summary workbook names the claimant, but nothing in the evidence connects this snippet to that exact claimant.

## 2. GAIL CONTINGENT CREDIT FUND LP / US225401AJ72

Source PDF(s):
- data/extracted/Bridget/003.02-16_Mitteilung Abschreiber Bridget ISIN vom 24. MÑrz 2023.pdf
- data/extracted/Bridget/Beilage 15_Mitteilungen Abschreiber Goldman Sachs vom 24. MÑrz 2023.pdf
- data/extracted/Bridget/Beilage 16_Mitteilungen Abschreiber Goldman Sachs vom 24. MÑrz 2023.pdf (best evidence source)

Evidence snippet used:
```text
dman Sachs Asset Servicing Department <AssetSvcNotifications@ny.email.gs.com> Thursday, March 23, 2023 11:49 PM Payment Notification: LIQUIDATION : CREDIT SUISSE GROUP AG HYBRID PERPETUAL USD PVT 144A PVT JRSUB LIEN CPN 07/16/18 7.5% ISIN: US225401AJ72 To help prot ect your priva cy, Payment Notification The following payment(s) has been released for the account(s) listed below due to an Asset Servicing event. Please contact your GS representative if you have additional questions about t
```

Summary holding:
- claimant: GAIL CONTINGENT CREDIT FUND LP
- normalized claimant: GAIL CONTINGENT CREDIT FUND LP
- isin: US225401AJ72
- amount: 1159000
- client_name: ABIGAIL
- fee_entity: ABIGAIL INVESTORS LP ACTING ON BEHALF OF CLIENT MANAGED FUNDS
- source_row: 13

Why it failed:
- The best evidence candidate comes from investor folder `Bridget` and was attributed to claimant `Bridget`. There are 6 evidence record(s) with the same ISIN, but none identify the summary claimant `GAIL CONTINGENT CREDIT FUND LP`. The current strict matcher therefore stops before amount comparison. Current best-candidate amount difference: [not available].

Information required to connect the evidence to the claimant:
- A subfund-level or legal-entity identifier tying the Bridget evidence for ISIN US225401AJ72 to the specific summary claimant GAIL CONTINGENT CREDIT FUND LP. In practice this could be an explicit claimant/subfund name, an account-to-claimant mapping, or another deterministic portfolio key.

Where that information exists today:
- PDF text: No. The snippet shows security, amount, date/account/report metadata, but it does not name the summary claimant.
- investor folder metadata: No. The folder metadata only gives the top-level investor folder `Bridget`, not the target claimant `GAIL CONTINGENT CREDIT FUND LP`.
- extracted evidence fields: No. The extracted evidence claimant is `Bridget` via `inherited_from_investor_folder`, which is still not the target claimant `GAIL CONTINGENT CREDIT FUND LP`.
- nowhere in the current dataset: Yes. No field in the current evidence-side dataset provides the missing subfund/legal-entity routing key. The summary workbook names the claimant, but nothing in the evidence connects this snippet to that exact claimant.

## 3. GAIL CSC CAYMAN SECURITIES LTD / US225436AA21

Source PDF(s):
- data/extracted/Courtney/005.01_BestÑtigung Goldman Sachs Courtney Master Fund per 19. MÑrz 2023.pdf
- data/extracted/Courtney/n_Beilage 22.2_BestÑtigung Goldman Sachs Courtney Star V Partners LLC vom 17. April 2023-1.pdf
- data/extracted/Courtney/n_Beilage 446.2 BestÑtigung Goldman Sachs Courtney MAP 204 Segregated Portfolio vom 17. April 2023-1.pdf (best evidence source)

Evidence snippet used:
```text
on GSCO’s and GSI’s book and reco rds for the accounts of the applicab le Fund on the dates indicated: Account Number Account Name Business Date SD Quantity ISIN 069133809 LSE SPC-FI54 SEGREGATED PORTFOLIO REF: COURTNEY 19.03.23 1,600,000 US225436AA21 069133809 LSE SPC-FI54 SEGREGATED PORTFOLIO REF: COURTNEY 19.03.23 465,000 US22546DAB29 Please note that, to the extent financing was extended against any of the Securities during any of the applicable time periods, standard collateral arr
```

Summary holding:
- claimant: GAIL CSC CAYMAN SECURITIES LTD
- normalized claimant: GAIL CSC CAYMAN SECURITIES LTD
- isin: US225436AA21
- amount: 3436000
- client_name: ABIGAIL
- fee_entity: ABIGAIL INVESTORS LP ACTING ON BEHALF OF CLIENT MANAGED FUNDS
- source_row: 14

Why it failed:
- The best evidence candidate comes from investor folder `Courtney` and was attributed to claimant `Courtney`. There are 12 evidence record(s) with the same ISIN, but none identify the summary claimant `GAIL CSC CAYMAN SECURITIES LTD`. The current strict matcher therefore stops before amount comparison. Current best-candidate amount difference: 1836000.

Information required to connect the evidence to the claimant:
- A subfund-level or legal-entity identifier tying the Courtney evidence for ISIN US225436AA21 to the specific summary claimant GAIL CSC CAYMAN SECURITIES LTD. In practice this could be an explicit claimant/subfund name, an account-to-claimant mapping, or another deterministic portfolio key.

Where that information exists today:
- PDF text: No. The snippet shows security, amount, date/account/report metadata, but it does not name the summary claimant.
- investor folder metadata: No. The folder metadata only gives the top-level investor folder `Courtney`, not the target claimant `GAIL CSC CAYMAN SECURITIES LTD`.
- extracted evidence fields: No. The extracted evidence claimant is `Courtney` via `inherited_from_investor_folder`, which is still not the target claimant `GAIL CSC CAYMAN SECURITIES LTD`.
- nowhere in the current dataset: Yes. No field in the current evidence-side dataset provides the missing subfund/legal-entity routing key. The summary workbook names the claimant, but nothing in the evidence connects this snippet to that exact claimant.

## 4. GAIL GCF CAYMAN SECURITIES LTD / US225436AA21

Source PDF(s):
- data/extracted/Courtney/005.01_BestÑtigung Goldman Sachs Courtney Master Fund per 19. MÑrz 2023.pdf
- data/extracted/Courtney/n_Beilage 22.2_BestÑtigung Goldman Sachs Courtney Star V Partners LLC vom 17. April 2023-1.pdf
- data/extracted/Courtney/n_Beilage 446.2 BestÑtigung Goldman Sachs Courtney MAP 204 Segregated Portfolio vom 17. April 2023-1.pdf (best evidence source)

Evidence snippet used:
```text
on GSCO’s and GSI’s book and reco rds for the accounts of the applicab le Fund on the dates indicated: Account Number Account Name Business Date SD Quantity ISIN 069133809 LSE SPC-FI54 SEGREGATED PORTFOLIO REF: COURTNEY 19.03.23 1,600,000 US225436AA21 069133809 LSE SPC-FI54 SEGREGATED PORTFOLIO REF: COURTNEY 19.03.23 465,000 US22546DAB29 Please note that, to the extent financing was extended against any of the Securities during any of the applicable time periods, standard collateral arr
```

Summary holding:
- claimant: GAIL GCF CAYMAN SECURITIES LTD
- normalized claimant: GAIL GCF CAYMAN SECURITIES LTD
- isin: US225436AA21
- amount: 1985000
- client_name: ABIGAIL
- fee_entity: ABIGAIL INVESTORS LP ACTING ON BEHALF OF CLIENT MANAGED FUNDS
- source_row: 15

Why it failed:
- The best evidence candidate comes from investor folder `Courtney` and was attributed to claimant `Courtney`. There are 12 evidence record(s) with the same ISIN, but none identify the summary claimant `GAIL GCF CAYMAN SECURITIES LTD`. The current strict matcher therefore stops before amount comparison. Current best-candidate amount difference: 385000.

Information required to connect the evidence to the claimant:
- A subfund-level or legal-entity identifier tying the Courtney evidence for ISIN US225436AA21 to the specific summary claimant GAIL GCF CAYMAN SECURITIES LTD. In practice this could be an explicit claimant/subfund name, an account-to-claimant mapping, or another deterministic portfolio key.

Where that information exists today:
- PDF text: No. The snippet shows security, amount, date/account/report metadata, but it does not name the summary claimant.
- investor folder metadata: No. The folder metadata only gives the top-level investor folder `Courtney`, not the target claimant `GAIL GCF CAYMAN SECURITIES LTD`.
- extracted evidence fields: No. The extracted evidence claimant is `Courtney` via `inherited_from_investor_folder`, which is still not the target claimant `GAIL GCF CAYMAN SECURITIES LTD`.
- nowhere in the current dataset: Yes. No field in the current evidence-side dataset provides the missing subfund/legal-entity routing key. The summary workbook names the claimant, but nothing in the evidence connects this snippet to that exact claimant.

## 5. GAIL GCF CAYMAN SECURITIES LTD / US225401AJ72

Source PDF(s):
- data/extracted/Bridget/003.02-16_Mitteilung Abschreiber Bridget ISIN vom 24. MÑrz 2023.pdf
- data/extracted/Bridget/Beilage 15_Mitteilungen Abschreiber Goldman Sachs vom 24. MÑrz 2023.pdf
- data/extracted/Bridget/Beilage 16_Mitteilungen Abschreiber Goldman Sachs vom 24. MÑrz 2023.pdf (best evidence source)

Evidence snippet used:
```text
dman Sachs Asset Servicing Department <AssetSvcNotifications@ny.email.gs.com> Thursday, March 23, 2023 11:49 PM Payment Notification: LIQUIDATION : CREDIT SUISSE GROUP AG HYBRID PERPETUAL USD PVT 144A PVT JRSUB LIEN CPN 07/16/18 7.5% ISIN: US225401AJ72 To help prot ect your priva cy, Payment Notification The following payment(s) has been released for the account(s) listed below due to an Asset Servicing event. Please contact your GS representative if you have additional questions about t
```

Summary holding:
- claimant: GAIL GCF CAYMAN SECURITIES LTD
- normalized claimant: GAIL GCF CAYMAN SECURITIES LTD
- isin: US225401AJ72
- amount: 1005000
- client_name: ABIGAIL
- fee_entity: ABIGAIL INVESTORS LP ACTING ON BEHALF OF CLIENT MANAGED FUNDS
- source_row: 15

Why it failed:
- The best evidence candidate comes from investor folder `Bridget` and was attributed to claimant `Bridget`. There are 6 evidence record(s) with the same ISIN, but none identify the summary claimant `GAIL GCF CAYMAN SECURITIES LTD`. The current strict matcher therefore stops before amount comparison. Current best-candidate amount difference: [not available].

Information required to connect the evidence to the claimant:
- A subfund-level or legal-entity identifier tying the Bridget evidence for ISIN US225401AJ72 to the specific summary claimant GAIL GCF CAYMAN SECURITIES LTD. In practice this could be an explicit claimant/subfund name, an account-to-claimant mapping, or another deterministic portfolio key.

Where that information exists today:
- PDF text: No. The snippet shows security, amount, date/account/report metadata, but it does not name the summary claimant.
- investor folder metadata: No. The folder metadata only gives the top-level investor folder `Bridget`, not the target claimant `GAIL GCF CAYMAN SECURITIES LTD`.
- extracted evidence fields: No. The extracted evidence claimant is `Bridget` via `inherited_from_investor_folder`, which is still not the target claimant `GAIL GCF CAYMAN SECURITIES LTD`.
- nowhere in the current dataset: Yes. No field in the current evidence-side dataset provides the missing subfund/legal-entity routing key. The summary workbook names the claimant, but nothing in the evidence connects this snippet to that exact claimant.

## 6. CENTRE STREET GAILPARTNERSHIP LP / US225401AJ72

Source PDF(s):
- data/extracted/Bridget/003.02-16_Mitteilung Abschreiber Bridget ISIN vom 24. MÑrz 2023.pdf
- data/extracted/Bridget/Beilage 15_Mitteilungen Abschreiber Goldman Sachs vom 24. MÑrz 2023.pdf
- data/extracted/Bridget/Beilage 16_Mitteilungen Abschreiber Goldman Sachs vom 24. MÑrz 2023.pdf (best evidence source)

Evidence snippet used:
```text
dman Sachs Asset Servicing Department <AssetSvcNotifications@ny.email.gs.com> Thursday, March 23, 2023 11:49 PM Payment Notification: LIQUIDATION : CREDIT SUISSE GROUP AG HYBRID PERPETUAL USD PVT 144A PVT JRSUB LIEN CPN 07/16/18 7.5% ISIN: US225401AJ72 To help prot ect your priva cy, Payment Notification The following payment(s) has been released for the account(s) listed below due to an Asset Servicing event. Please contact your GS representative if you have additional questions about t
```

Summary holding:
- claimant: CENTRE STREET GAILPARTNERSHIP LP
- normalized claimant: CENTRE STREET GAILPARTNERSHIP LP
- isin: US225401AJ72
- amount: 1740000
- client_name: ABIGAIL
- fee_entity: ABIGAIL INVESTORS LP ACTING ON BEHALF OF CLIENT MANAGED FUNDS
- source_row: 16

Why it failed:
- The best evidence candidate comes from investor folder `Bridget` and was attributed to claimant `Bridget`. There are 6 evidence record(s) with the same ISIN, but none identify the summary claimant `CENTRE STREET GAILPARTNERSHIP LP`. The current strict matcher therefore stops before amount comparison. Current best-candidate amount difference: [not available].

Information required to connect the evidence to the claimant:
- A subfund-level or legal-entity identifier tying the Bridget evidence for ISIN US225401AJ72 to the specific summary claimant CENTRE STREET GAILPARTNERSHIP LP. In practice this could be an explicit claimant/subfund name, an account-to-claimant mapping, or another deterministic portfolio key.

Where that information exists today:
- PDF text: No. The snippet shows security, amount, date/account/report metadata, but it does not name the summary claimant.
- investor folder metadata: No. The folder metadata only gives the top-level investor folder `Bridget`, not the target claimant `CENTRE STREET GAILPARTNERSHIP LP`.
- extracted evidence fields: No. The extracted evidence claimant is `Bridget` via `inherited_from_investor_folder`, which is still not the target claimant `CENTRE STREET GAILPARTNERSHIP LP`.
- nowhere in the current dataset: Yes. No field in the current evidence-side dataset provides the missing subfund/legal-entity routing key. The summary workbook names the claimant, but nothing in the evidence connects this snippet to that exact claimant.

## 7. FPI AA MASTER FUND II LP / US225401AJ72

Source PDF(s):
- data/extracted/Bridget/003.02-16_Mitteilung Abschreiber Bridget ISIN vom 24. MÑrz 2023.pdf
- data/extracted/Bridget/Beilage 15_Mitteilungen Abschreiber Goldman Sachs vom 24. MÑrz 2023.pdf
- data/extracted/Bridget/Beilage 16_Mitteilungen Abschreiber Goldman Sachs vom 24. MÑrz 2023.pdf (best evidence source)

Evidence snippet used:
```text
dman Sachs Asset Servicing Department <AssetSvcNotifications@ny.email.gs.com> Thursday, March 23, 2023 11:49 PM Payment Notification: LIQUIDATION : CREDIT SUISSE GROUP AG HYBRID PERPETUAL USD PVT 144A PVT JRSUB LIEN CPN 07/16/18 7.5% ISIN: US225401AJ72 To help prot ect your priva cy, Payment Notification The following payment(s) has been released for the account(s) listed below due to an Asset Servicing event. Please contact your GS representative if you have additional questions about t
```

Summary holding:
- claimant: FPI AA MASTER FUND II LP
- normalized claimant: FPI AA MASTER FUND II LP
- isin: US225401AJ72
- amount: 2278000
- client_name: ABIGAIL
- fee_entity: ABIGAIL INVESTORS LP ACTING ON BEHALF OF CLIENT MANAGED FUNDS
- source_row: 17

Why it failed:
- The best evidence candidate comes from investor folder `Bridget` and was attributed to claimant `Bridget`. There are 6 evidence record(s) with the same ISIN, but none identify the summary claimant `FPI AA MASTER FUND II LP`. The current strict matcher therefore stops before amount comparison. Current best-candidate amount difference: [not available].

Information required to connect the evidence to the claimant:
- A subfund-level or legal-entity identifier tying the Bridget evidence for ISIN US225401AJ72 to the specific summary claimant FPI AA MASTER FUND II LP. In practice this could be an explicit claimant/subfund name, an account-to-claimant mapping, or another deterministic portfolio key.

Where that information exists today:
- PDF text: No. The snippet shows security, amount, date/account/report metadata, but it does not name the summary claimant.
- investor folder metadata: No. The folder metadata only gives the top-level investor folder `Bridget`, not the target claimant `FPI AA MASTER FUND II LP`.
- extracted evidence fields: No. The extracted evidence claimant is `Bridget` via `inherited_from_investor_folder`, which is still not the target claimant `FPI AA MASTER FUND II LP`.
- nowhere in the current dataset: Yes. No field in the current evidence-side dataset provides the missing subfund/legal-entity routing key. The summary workbook names the claimant, but nothing in the evidence connects this snippet to that exact claimant.

## 8. FPI AA CAYMAN SECURITIES LTD / US225436AA21

Source PDF(s):
- data/extracted/Courtney/005.01_BestÑtigung Goldman Sachs Courtney Master Fund per 19. MÑrz 2023.pdf (best evidence source)
- data/extracted/Courtney/n_Beilage 22.2_BestÑtigung Goldman Sachs Courtney Star V Partners LLC vom 17. April 2023-1.pdf
- data/extracted/Courtney/n_Beilage 446.2 BestÑtigung Goldman Sachs Courtney MAP 204 Segregated Portfolio vom 17. April 2023-1.pdf

Evidence snippet used:
```text
d holdings of the Securities for the Funds in the account and quantity indicated below. Contractual settlement date positions: Dat e 19.03.23 Fund Name COURTNEY MASTER FUND Quantity (as of close of business 19.03.23) : XS0989394589 755,000 US225436AA21 70,943,000 US22546DAB29 22,810,000 The positions may include transactions which had not settled on the due date but which GSI had, in its discretion, provisionally credited or debited the Account with on such due date of settlement, as if
```

Summary holding:
- claimant: FPI AA CAYMAN SECURITIES LTD
- normalized claimant: FPI AA CAYMAN SECURITIES LTD
- isin: US225436AA21
- amount: 876000
- client_name: ABIGAIL
- fee_entity: ABIGAIL INVESTORS LP ACTING ON BEHALF OF CLIENT MANAGED FUNDS
- source_row: 18

Why it failed:
- The best evidence candidate comes from investor folder `Courtney` and was attributed to claimant `Courtney`. There are 12 evidence record(s) with the same ISIN, but none identify the summary claimant `FPI AA CAYMAN SECURITIES LTD`. The current strict matcher therefore stops before amount comparison. Current best-candidate amount difference: 121000.

Information required to connect the evidence to the claimant:
- A subfund-level or legal-entity identifier tying the Courtney evidence for ISIN US225436AA21 to the specific summary claimant FPI AA CAYMAN SECURITIES LTD. In practice this could be an explicit claimant/subfund name, an account-to-claimant mapping, or another deterministic portfolio key.

Where that information exists today:
- PDF text: No. The snippet shows security, amount, date/account/report metadata, but it does not name the summary claimant.
- investor folder metadata: No. The folder metadata only gives the top-level investor folder `Courtney`, not the target claimant `FPI AA CAYMAN SECURITIES LTD`.
- extracted evidence fields: No. The extracted evidence claimant is `Courtney` via `inherited_from_investor_folder`, which is still not the target claimant `FPI AA CAYMAN SECURITIES LTD`.
- nowhere in the current dataset: Yes. No field in the current evidence-side dataset provides the missing subfund/legal-entity routing key. The summary workbook names the claimant, but nothing in the evidence connects this snippet to that exact claimant.

## 9. FPI AA CAYMAN SECURITIES LTD / US225401AJ72

Source PDF(s):
- data/extracted/Bridget/003.02-16_Mitteilung Abschreiber Bridget ISIN vom 24. MÑrz 2023.pdf
- data/extracted/Bridget/Beilage 15_Mitteilungen Abschreiber Goldman Sachs vom 24. MÑrz 2023.pdf
- data/extracted/Bridget/Beilage 16_Mitteilungen Abschreiber Goldman Sachs vom 24. MÑrz 2023.pdf (best evidence source)

Evidence snippet used:
```text
dman Sachs Asset Servicing Department <AssetSvcNotifications@ny.email.gs.com> Thursday, March 23, 2023 11:49 PM Payment Notification: LIQUIDATION : CREDIT SUISSE GROUP AG HYBRID PERPETUAL USD PVT 144A PVT JRSUB LIEN CPN 07/16/18 7.5% ISIN: US225401AJ72 To help prot ect your priva cy, Payment Notification The following payment(s) has been released for the account(s) listed below due to an Asset Servicing event. Please contact your GS representative if you have additional questions about t
```

Summary holding:
- claimant: FPI AA CAYMAN SECURITIES LTD
- normalized claimant: FPI AA CAYMAN SECURITIES LTD
- isin: US225401AJ72
- amount: 444000
- client_name: ABIGAIL
- fee_entity: ABIGAIL INVESTORS LP ACTING ON BEHALF OF CLIENT MANAGED FUNDS
- source_row: 18

Why it failed:
- The best evidence candidate comes from investor folder `Bridget` and was attributed to claimant `Bridget`. There are 6 evidence record(s) with the same ISIN, but none identify the summary claimant `FPI AA CAYMAN SECURITIES LTD`. The current strict matcher therefore stops before amount comparison. Current best-candidate amount difference: [not available].

Information required to connect the evidence to the claimant:
- A subfund-level or legal-entity identifier tying the Bridget evidence for ISIN US225401AJ72 to the specific summary claimant FPI AA CAYMAN SECURITIES LTD. In practice this could be an explicit claimant/subfund name, an account-to-claimant mapping, or another deterministic portfolio key.

Where that information exists today:
- PDF text: No. The snippet shows security, amount, date/account/report metadata, but it does not name the summary claimant.
- investor folder metadata: No. The folder metadata only gives the top-level investor folder `Bridget`, not the target claimant `FPI AA CAYMAN SECURITIES LTD`.
- extracted evidence fields: No. The extracted evidence claimant is `Bridget` via `inherited_from_investor_folder`, which is still not the target claimant `FPI AA CAYMAN SECURITIES LTD`.
- nowhere in the current dataset: Yes. No field in the current evidence-side dataset provides the missing subfund/legal-entity routing key. The summary workbook names the claimant, but nothing in the evidence connects this snippet to that exact claimant.

## 10. CVI CSF MASTER FUND II LP / US225401AJ72

Source PDF(s):
- data/extracted/Bridget/003.02-16_Mitteilung Abschreiber Bridget ISIN vom 24. MÑrz 2023.pdf
- data/extracted/Bridget/Beilage 15_Mitteilungen Abschreiber Goldman Sachs vom 24. MÑrz 2023.pdf
- data/extracted/Bridget/Beilage 16_Mitteilungen Abschreiber Goldman Sachs vom 24. MÑrz 2023.pdf (best evidence source)

Evidence snippet used:
```text
dman Sachs Asset Servicing Department <AssetSvcNotifications@ny.email.gs.com> Thursday, March 23, 2023 11:49 PM Payment Notification: LIQUIDATION : CREDIT SUISSE GROUP AG HYBRID PERPETUAL USD PVT 144A PVT JRSUB LIEN CPN 07/16/18 7.5% ISIN: US225401AJ72 To help prot ect your priva cy, Payment Notification The following payment(s) has been released for the account(s) listed below due to an Asset Servicing event. Please contact your GS representative if you have additional questions about t
```

Summary holding:
- claimant: CVI CSF MASTER FUND II LP
- normalized claimant: CVI CSF MASTER FUND II LP
- isin: US225401AJ72
- amount: 428000
- client_name: ABIGAIL
- fee_entity: ABIGAIL INVESTORS LP ACTING ON BEHALF OF CLIENT MANAGED FUNDS
- source_row: 19

Why it failed:
- The best evidence candidate comes from investor folder `Bridget` and was attributed to claimant `Bridget`. There are 6 evidence record(s) with the same ISIN, but none identify the summary claimant `CVI CSF MASTER FUND II LP`. The current strict matcher therefore stops before amount comparison. Current best-candidate amount difference: [not available].

Information required to connect the evidence to the claimant:
- A subfund-level or legal-entity identifier tying the Bridget evidence for ISIN US225401AJ72 to the specific summary claimant CVI CSF MASTER FUND II LP. In practice this could be an explicit claimant/subfund name, an account-to-claimant mapping, or another deterministic portfolio key.

Where that information exists today:
- PDF text: No. The snippet shows security, amount, date/account/report metadata, but it does not name the summary claimant.
- investor folder metadata: No. The folder metadata only gives the top-level investor folder `Bridget`, not the target claimant `CVI CSF MASTER FUND II LP`.
- extracted evidence fields: No. The extracted evidence claimant is `Bridget` via `inherited_from_investor_folder`, which is still not the target claimant `CVI CSF MASTER FUND II LP`.
- nowhere in the current dataset: Yes. No field in the current evidence-side dataset provides the missing subfund/legal-entity routing key. The summary workbook names the claimant, but nothing in the evidence connects this snippet to that exact claimant.

