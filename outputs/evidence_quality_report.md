# Evidence Extraction Quality Report

This report describes unverified candidate EvidenceRecords. It does not validate holdings.

## Coverage

- Total records extracted: 131
- Records with ISIN: 131
- Records with nominal amount: 32
- Records with date: 5
- Records with currency: 108
- Records missing ISIN: 0
- Records missing amount: 99
- Rejected false-positive amount candidates: 136
- Remaining obvious suspicious amounts: 0
- Duplicate candidate records flagged: 0
- Duplicate candidate groups: 0

## Records By Confidence

| Confidence | Records |
|---:|---:|
| 0.35 | 5 |
| 0.5 | 106 |
| 0.55 | 3 |
| 0.65 | 4 |
| 0.7 | 4 |
| 0.85 | 4 |
| 1.0 | 5 |

## Precision Improvements

- Amount validation rejected 136 numeric candidates instead of promoting them to nominal amounts.
- Post-validation obvious suspicious amounts remaining: 0.
- Date classification detected 176 contextual dates, populated 5 EvidenceRecords with supported structured dates, and left 171 classifications unstructured.
- Duplicate detection flags records for review without deleting them.

## Rejected Amount Reasons

| Reason | Rejected candidates |
|---|---:|
| below_minimum_nominal | 81 |
| embedded_identifier | 10 |
| near_address_keyword | 11 |
| near_event_id_label | 45 |
| near_reference_label | 1 |
| postal_code_pattern | 73 |

## Date Classification Distribution

| Date type | Detected dates |
|---|---:|
| coupon_date | 89 |
| maturity_date | 49 |
| statement_date | 5 |
| unclassified | 33 |

## Remaining Risks And Suspicious Records

- Validation removes obvious postal codes, event IDs, references, and below-threshold values, but candidate amounts still require later review.
- Maturity, coupon, and unclassified dates remain in diagnostics/evidence text and do not populate structured EvidenceRecord date fields.
- Repeated source documents can produce near-duplicate candidate facts with different evidence IDs.
- `fee_entity`, `claimant_name`, and `subfund_name` are usually empty because deterministic PDF extraction does not yet reliably identify legal roles.
- OCR-candidate pages are intentionally absent from EvidenceRecords until OCR is implemented.

Suspicious-record rules flagged 99 records for review.

## 20 Example EvidenceRecords

| evidence_id | client_name | isin | currency | nominal_amount | as_of_date | source_page | confidence | evidence_text |
|---|---|---|---|---|---|---|---|---|
| f0b10d93-0cf6-51ca-b04c-576ae6a1a37c | Abigail | XS1076957700 | USD | 22688000.0 | 2023-03-28 | 1 | 1.0 | CS 6 1/4 PERP XS1076957700 22,688,000.00 0.0000 0.00 0.0 USD - FIXED INCOME - LONG - 1.000000 CLIENT: ABIGAIL INVESTORS LP REPORT ID: PM0214 |
| 4a0bbe4a-a50a-5661-b240-a2b270445f9f | Abigail | XS1076957700 | USD | 519000.0 | 2023-03-28 | 2 | 1.0 | CS 6 1/4 PERP XS1076957700 519,000.00 0.0000 0.00 0.0 USD - FIXED INCOME - LONG - 1.000000 CLIENT: ABIGAIL INVESTORS LP REPORT ID: PM0214-2  |
| 82f00fd3-063d-59d7-9bd3-073deec32652 | Abigail | XS1076957700 | USD | 2321000.0 | 2023-03-28 | 3 | 1.0 | ) CS 6 1/4 PERP XS1076957700 2,321,000.00 0.0000 0.00 0.0 USD - FIXED INCOME - LONG - 1.000000 CLIENT: ABIGAIL INVESTORS LP REPORT ID: PM021 |
| fff7720d-577e-5cea-b360-caac15470906 | Abigail | XS1076957700 | USD | 2620000.0 | 2023-03-28 | 4 | 1.0 | CS 6 1/4 PERP XS1076957700 2,620,000.00 0.0000 0.00 0.0 USD - FIXED INCOME - LONG - 1.000000 CLIENT: ABIGAIL INVESTORS LP REPORT ID: PM0214- |
| 2c4cd659-32d2-5efd-be55-342ab1c8e63e | Abigail | XS1076957700 | USD | 554000.0 | 2023-03-28 | 5 | 1.0 | CS 6 1/4 PERP XS1076957700 554,000.00 0.0000 0.00 0.0 CLIENT: ABIGAIL INVESTORS LP REPORT ID: PM0214-2 PAGE 48 of 49 SD Positions - Long/Sho |
| 6c0508d8-2f1d-5ccf-b58b-f589b5c10c14 | Bridget | XS1076957700 | USD | 9962000.0 |  | 29 | 0.85 | R EVENT DE FAULT CURRENCIES BEING CONVERTED TO ALTERNATIVE PAYMENT CURRENCIES Mandatory Event: No Responses Required for this event Release  |
| 3df15a6f-3cfe-59cd-944c-339ff0f3ff31 | Bridget | XS1076957700 | USD | 9962000.0 |  | 29 | 0.85 | OR EVENT DEFAULT CURRENCIES BEING CONVERTED TO ALTERNATIVE PAYMENT CURRENCIES Mandatory Event: No Responses Required for this event Release  |
| e08ceb2c-0fe0-5b8b-8125-1955f1db8fe3 | Bridget | XS1076957700 | USD | 9962000.0 |  | 29 | 0.85 | OR EVENT DEFAULT CURRENCIES BEING CONVERTED TO ALTERNATIVE PAYMENT CURRENCIES Mandatory Event: No Responses Required for this event Release  |
| 7967996f-93ce-5deb-9cec-ec94cb3c3165 | Denise | USH3698DDQ46 | USD | 5500000.0 |  | 1 | 0.85 | account(s), and, accordingly, your confirmation of cancellation will not impact positions currently reflected in your accounts. TD VD SIDE I |
| 0a32427f-46c8-516d-b719-b547606b81f1 | Denise | USH3698DBZ62 | USD | 5500000.0 |  | 1 | 0.7 | ty Price Ccy Custodian Broker Link Client Ref 3/23/2023 3/23/2023 B USH3698DDQ46 H3698DDQ4 CREDIT SUISSE GROUP AG HYBRID PERPETUAL USD PVT R |
| 834d319f-c1e7-5b61-953a-43316b18d9d7 | Denise | USH3698DDA93 | USD | 6500000.0 |  | 1 | 0.7 | % 5,500,000 5.625 USD GSCO BAML DENIS18704175 3/23/2023 3/23/2023 B USH3698DBZ62 H3698DBZ6 CREDIT SUISSE GROUP AG HYBRID PERPETUAL USD PVT R |
| e12899be-a5cb-5572-8528-fc9fcdf51b61 | Denise | USH3698DBZ62 | USD | 8500000.0 |  | 1 | 0.7 | % 6,500,000 5.625 USD GSCO BAML DENIS18704417 3/23/2023 3/23/2023 B USH3698DDA93 H3698DDA9 CREDIT SUISSE GROUP AG HYBRID PERPETUAL USD PVT R |
| f08718c7-c95e-5aba-8710-f55abf5b9471 | Denise | USH3698DDD33 | USD | 212500.0 |  | 2 | 0.7 | 4.2500000 Customer Notes 1--Hstory Status New Euve r I (� DENiSE CAPITAL PAR Seller GARETH MORRIS @ DEUTSCHE BANK AG LON Tt-ade [1ate P1 inc |
| 7f3aee38-89ef-5e82-99f1-3537c310c35a | Courtney | XS0989394589 |  | 755000.0 |  | 1 | 0.65 | oks and records showed holdings of the Securities for the Funds in the account and quantity indicated below. Contractual settlement date pos |
| 3555162c-dbd4-5297-b713-fa6934d48296 | Courtney | US225436AA21 |  | 755000.0 |  | 1 | 0.65 | d holdings of the Securities for the Funds in the account and quantity indicated below. Contractual settlement date positions: Dat e 19.03.2 |
| 68fdd92f-2f5f-53a2-99a7-e4ffc07b9afa | Courtney | US22546DAB29 |  | 70943000.0 |  | 1 | 0.65 | ties for the Funds in the account and quantity indicated below. Contractual settlement date positions: Dat e 19.03.23 Fund Name COURTNEY MAS |
| 6cfb3a49-85fb-5855-b6c1-9b27087d1c79 | Denise | USH3698DBW32 |  | 185708977.0 |  | 8 | 0.65 | Roi Albert II 1210 Brussels, Belgium RPM Brussels 0423 747 369 Tel. +32 (0) 2 32612 11 Brussels, 4 April, 2023 To: BNP PARIBAS SA, LONDON BR |
| 05eb6f9f-3bc1-5852-a53b-555a1e43c899 | Bridget | XS1076957700 | USD | 19338000.0 |  | 30 | 0.55 | 2 Term 1 REMOVE SECURITY Account Release Quantity Release Entitlement  Entitled Product ID: XS1076957700 (ISN)  Pay Date: Mar 22 2023 0027 |
| fa54fbe6-527f-518c-ac5c-f5b63528d410 | Bridget | XS1076957700 | USD | 19338000.0 |  | 30 | 0.55 | 2 Term 1 REMOVE SECURITY Account Release Quantity Release Entitlement  Entitled Product ID: XS1076957700 (ISN)  Pay Date: Mar 22 2023 0027 |
| 4a685555-4b41-5120-b149-2977fbdbf918 | Bridget | XS1076957700 | USD | 19338000.0 |  | 30 | 0.55 | 2 Term 1 REMOVE SECURITY Account Release Quantity Release Entitlement  Entitled Product ID: XS1076957700 (ISN)  Pay Date: Mar 22 2023 0027 |

## Suspicious Record Examples

| evidence_id | client_name | isin | nominal_amount | as_of_date | source_page | confidence | suspicion_reason | evidence_text |
|---|---|---|---|---|---|---|---|---|
| 9ab1a7a9-57ed-5975-97fc-47e0825096bf | Bridget | XS0989394589 |  |  | 1 | 0.5 | missing candidate amount | o: Subject: Goldman Sachs Asset Servicing Department <AssetSvcNotifications@ny.email.gs.com> Friday, March 24, 2023 2:04 PM Payment Notifica |
| 3c8597cd-a47d-565d-bd34-747b913c9f38 | Bridget | XS0989394589 |  |  | 1 | 0.5 | missing candidate amount | any questions. Please do not reply to this emai l. Event Summary Details of Event Product Details Key Dates Event ID 81523009 Secu rity CRED |
| 40111e72-cb54-51a6-ae6a-fce13fa2cd43 | Bridget | USH3698DCP71 |  |  | 3 | 0.5 | missing candidate amount | t: Goldman Sachs Asset Servicing Department <AssetSvcNotifications@ny.email.gs.com> Thursday, March 23, 2023 11:51 PM Payment Notification:  |
| c36c287c-868b-5db9-8c31-9eef6f91810c | Bridget | USH3698DCP71 |  |  | 3 | 0.5 | missing candidate amount | estions. Please do not reply to this emai l. Event Summary Details of Event Product Details Key Dates Event ID 81529382 Secu rity CREDIT SUI |
| abd95a61-2394-5578-a824-f6c7cb858683 | Bridget | US225401AX66 |  |  | 5 | 0.5 | missing candidate amount | man Sachs Asset Servicing Department <AssetSvcNotifications@ny.email.gs.com> Thursday, March 23, 2023 11:43 PM Payment Notification: LIQUIDA |
| 27f0744d-d61e-5e5a-ae97-2d48f0efb7ce | Bridget | US225401AX66 |  |  | 5 | 0.5 | missing candidate amount | . Please do not reply to this emai l. Event Summary Details of Event Product Details Key Dates Event ID 81526492 Secu rity CREDIT SUISSE GRO |
| 4ae32452-4aee-5481-9142-13bd0c3b65f9 | Bridget | US225401AJ72 |  |  | 7 | 0.5 | missing candidate amount | dman Sachs Asset Servicing Department <AssetSvcNotifications@ny.email.gs.com> Thursday, March 23, 2023 11:49 PM Payment Notification: LIQUID |
| c235ca77-062f-5d24-aa47-a020ee553a97 | Bridget | US225401AJ72 |  |  | 7 | 0.5 | missing candidate amount | s. Please do not reply to this emai l. Event Summary Details of Event Product Details Key Dates Event ID 81524183 Secu rity CREDIT SUISSE GR |
| a5846436-edb3-5845-99c8-4eb4d2998a9e | Bridget | US225401AR98 |  |  | 9 | 0.5 | missing candidate amount | man Sachs Asset Servicing Department <AssetSvcNotifications@ny.email.gs.com> Thursday, March 23, 2023 11:45 PM Payment Notification: LIQUIDA |
| d91814dc-de4a-52a2-895b-1ee5f24bb25c | Bridget | US225401AR98 |  |  | 9 | 0.5 | missing candidate amount | . Please do not reply to this emai l. Event Summary Details of Event Product Details Key Dates Event ID 81524309 Secu rity CREDIT SUISSE GRO |
| c2f0e118-1c71-51e1-b91d-8c152ab02c65 | Bridget | US225401AL29 |  |  | 11 | 0.5 | missing candidate amount | an Sachs Asset Servicing Department <AssetSvcNotifications@ny.email.gs.com> Thursday, March 23, 2023 11:50 PM Payment Notification: LIQUIDAT |
| 8f86aec4-0f7b-5a9b-87f9-e62ab35e8052 | Bridget | US225401AL29 |  |  | 11 | 0.5 | missing candidate amount | Please do not reply to this emai l. Event Summary Details of Event Product Details Key Dates Event ID 81524169 Secu rity CREDIT SUISSE GROUP |
| 73e05a09-2541-59e4-8d8f-a22a4040d0b9 | Bridget | US225401AK46 |  |  | 13 | 0.5 | missing candidate amount | man Sachs Asset Servicing Department <AssetSvcNotifications@ny.email.gs.com> Thursday, March 23, 2023 11:46 PM Payment Notification: LIQUIDA |
| 645498a1-6ddd-53dc-ad30-70ab9f06867e | Bridget | US225401AK46 |  |  | 13 | 0.5 | missing candidate amount | . Please do not reply to this emai l. Event Summary Details of Event Product Details Key Dates Event ID 81524307 Secu rity CREDIT SUISSE GRO |
| beaea467-e2da-5c73-b6bb-0be3e2d1a25f | Bridget | US225401AK46 |  |  | 15 | 0.5 | missing candidate amount | man Sachs Asset Servicing Department <AssetSvcNotifications@ny.email.gs.com> Thursday, March 23, 2023 11:46 PM Payment Notification: LIQUIDA |
| e9c504f9-8e80-53e4-a551-549e14608dd9 | Bridget | US225401AK46 |  |  | 15 | 0.5 | missing candidate amount | . Please do not reply to this emai l. Event Summary Details of Event Product Details Key Dates Event ID 81524307 Secu rity CREDIT SUISSE GRO |
| e5166e50-62c2-5706-bc51-d127517a2063 | Bridget | US225401AS71 |  |  | 17 | 0.5 | missing candidate amount | Goldman Sachs Asset Servicing Department <AssetSvcNotifications@ny.email.gs.com> Friday, March 24, 2023 8:16 PM Payment Notification: LIQUID |
| 13e499a7-eee5-5110-81e0-2bce52bcb4ba | Bridget | US225401AS71 |  |  | 17 | 0.5 | missing candidate amount | s. Please do not reply to this emai l. Event Summary Details of Event Product Details Key Dates Event ID 81529162 Secu rity CREDIT SUISSE GR |
| c7f76555-680d-5e4a-8787-9fc0d021c203 | Bridget | US225436AA21 |  |  | 19 | 0.5 | missing candidate amount | ldman Sachs Asset Servicing Department <AssetSvcNotifications@ny.email.gs.com> Thursday, March 23, 2023 11:47 PM Payment Notification: LIQUI |
| 6ddcab3a-40d3-5af5-9696-fd5b7f6adc7b | Bridget | US225436AA21 |  |  | 19 | 0.5 | missing candidate amount | ns. Please do not reply to this emai l. Event Summary Details of Event Product Details Key Dates Event ID 81524189 Secu rity CREDIT SUISSE G |

## Rejected Amount Examples

| document_id | source_page | isin | candidate_amount | rejection_reasons | evidence_text |
|---|---|---|---|---|---|
| c35f1e84-c32d-5a5b-baf6-0e6a7b7e822c | 1 | XS1076957700 | 0.0 | ['below_minimum_nominal'] | CS 6 1/4 PERP XS1076957700 22,688,000.00 0.0000 0.00 0.0 USD - FIXED INCOME - LONG - 1.000000 CLIENT: ABIGAIL INVESTORS LP REPORT ID: PM0214 |
| c35f1e84-c32d-5a5b-baf6-0e6a7b7e822c | 2 | XS1076957700 | 0.0 | ['below_minimum_nominal'] | CS 6 1/4 PERP XS1076957700 519,000.00 0.0000 0.00 0.0 USD - FIXED INCOME - LONG - 1.000000 CLIENT: ABIGAIL INVESTORS LP REPORT ID: PM0214-2  |
| c35f1e84-c32d-5a5b-baf6-0e6a7b7e822c | 3 | XS1076957700 | 0.0 | ['below_minimum_nominal'] | ) CS 6 1/4 PERP XS1076957700 2,321,000.00 0.0000 0.00 0.0 USD - FIXED INCOME - LONG - 1.000000 CLIENT: ABIGAIL INVESTORS LP REPORT ID: PM021 |
| c35f1e84-c32d-5a5b-baf6-0e6a7b7e822c | 4 | XS1076957700 | 0.0 | ['below_minimum_nominal'] | CS 6 1/4 PERP XS1076957700 2,620,000.00 0.0000 0.00 0.0 USD - FIXED INCOME - LONG - 1.000000 CLIENT: ABIGAIL INVESTORS LP REPORT ID: PM0214- |
| c35f1e84-c32d-5a5b-baf6-0e6a7b7e822c | 5 | XS1076957700 | 0.0 | ['below_minimum_nominal'] | CS 6 1/4 PERP XS1076957700 554,000.00 0.0000 0.00 0.0 CLIENT: ABIGAIL INVESTORS LP REPORT ID: PM0214-2 PAGE 48 of 49 SD Positions - Long/Sho |
| 53c8508d-3aec-581a-92db-0ce3fe94340a | 1 | XS1076957700 | 2049.0 | ['below_minimum_nominal', 'postal_code_pattern'] | Account number and Client name Traded position Pending registration Pending purchases Shares Total availableBlocked Collateral Restricted To |
| 53c8508d-3aec-581a-92db-0ce3fe94340a | 1 | XS1076957700 | 0.0 | ['below_minimum_nominal'] | Account number and Client name Traded position Pending registration Pending purchases Shares Total availableBlocked Collateral Restricted To |
| 4ce008c9-85d0-52d6-a3ac-f88330cba463 | 1 | XS0989394589 | 2023.0 | ['below_minimum_nominal', 'postal_code_pattern'] | o: Subject: Goldman Sachs Asset Servicing Department <AssetSvcNotifications@ny.email.gs.com> Friday, March 24, 2023 2:04 PM Payment Notifica |
| 4ce008c9-85d0-52d6-a3ac-f88330cba463 | 1 | XS0989394589 | 81523009.0 | ['near_event_id_label'] | any questions. Please do not reply to this emai l. Event Summary Details of Event Product Details Key Dates Event ID 81523009 Secu rity CRED |
| 4ce008c9-85d0-52d6-a3ac-f88330cba463 | 3 | USH3698DCP71 | 2023.0 | ['below_minimum_nominal', 'postal_code_pattern'] | estions. Please do not reply to this emai l. Event Summary Details of Event Product Details Key Dates Event ID 81529382 Secu rity CREDIT SUI |
| 4ce008c9-85d0-52d6-a3ac-f88330cba463 | 3 | USH3698DCP71 | 81529382.0 | ['near_event_id_label'] | estions. Please do not reply to this emai l. Event Summary Details of Event Product Details Key Dates Event ID 81529382 Secu rity CREDIT SUI |
| 4ce008c9-85d0-52d6-a3ac-f88330cba463 | 5 | US225401AX66 | 2023.0 | ['below_minimum_nominal', 'postal_code_pattern'] | man Sachs Asset Servicing Department <AssetSvcNotifications@ny.email.gs.com> Thursday, March 23, 2023 11:43 PM Payment Notification: LIQUIDA |
| 4ce008c9-85d0-52d6-a3ac-f88330cba463 | 5 | US225401AX66 | 81526492.0 | ['near_event_id_label'] | . Please do not reply to this emai l. Event Summary Details of Event Product Details Key Dates Event ID 81526492 Secu rity CREDIT SUISSE GRO |
| 4ce008c9-85d0-52d6-a3ac-f88330cba463 | 7 | US225401AJ72 | 2023.0 | ['below_minimum_nominal', 'postal_code_pattern'] | dman Sachs Asset Servicing Department <AssetSvcNotifications@ny.email.gs.com> Thursday, March 23, 2023 11:49 PM Payment Notification: LIQUID |
| 4ce008c9-85d0-52d6-a3ac-f88330cba463 | 7 | US225401AJ72 | 81524183.0 | ['near_event_id_label'] | s. Please do not reply to this emai l. Event Summary Details of Event Product Details Key Dates Event ID 81524183 Secu rity CREDIT SUISSE GR |
| 4ce008c9-85d0-52d6-a3ac-f88330cba463 | 9 | US225401AR98 | 2023.0 | ['below_minimum_nominal', 'postal_code_pattern'] | man Sachs Asset Servicing Department <AssetSvcNotifications@ny.email.gs.com> Thursday, March 23, 2023 11:45 PM Payment Notification: LIQUIDA |
| 4ce008c9-85d0-52d6-a3ac-f88330cba463 | 9 | US225401AR98 | 81524309.0 | ['near_event_id_label'] | . Please do not reply to this emai l. Event Summary Details of Event Product Details Key Dates Event ID 81524309 Secu rity CREDIT SUISSE GRO |
| 4ce008c9-85d0-52d6-a3ac-f88330cba463 | 11 | US225401AL29 | 2023.0 | ['below_minimum_nominal', 'postal_code_pattern'] | an Sachs Asset Servicing Department <AssetSvcNotifications@ny.email.gs.com> Thursday, March 23, 2023 11:50 PM Payment Notification: LIQUIDAT |
| 4ce008c9-85d0-52d6-a3ac-f88330cba463 | 11 | US225401AL29 | 81524169.0 | ['near_event_id_label'] | Please do not reply to this emai l. Event Summary Details of Event Product Details Key Dates Event ID 81524169 Secu rity CREDIT SUISSE GROUP |
| 4ce008c9-85d0-52d6-a3ac-f88330cba463 | 13 | US225401AK46 | 2023.0 | ['below_minimum_nominal', 'postal_code_pattern'] | man Sachs Asset Servicing Department <AssetSvcNotifications@ny.email.gs.com> Thursday, March 23, 2023 11:46 PM Payment Notification: LIQUIDA |

## Duplicate Candidate Examples

| duplicate_fingerprint | document_family | evidence_id | document_id | source_page | isin | nominal_amount | evidence_date | evidence_text |
|---|---|---|---|---|---|---|---|---|
