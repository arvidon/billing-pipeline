# Reconciliation Diagnostics

This report diagnoses why `outputs/verified_holdings.csv` is empty after claimant attribution from investor-folder metadata. It does not change matcher behavior or reconciliation rules.

## Summary Statistics

- Total summary holdings: 50
- Total evidence records: 131
- exact_match count: 0
- close_match count: 0
- multiple_candidates count: 0
- no_match count: 50

## Entity Attribution Counts

- inherited_from_investor_folder: 131

## Failure Reason Counts

- no_evidence_for_isin: 3
- missing_claimant_in_evidence: 0
- claimant_mismatch: 47
- amount_outside_tolerance: 0
- multiple_candidates: 0
- other: 0

## Main Diagnosis

All readable evidence records now have claimant attribution when an investor folder is available. That removes the previous missing-claimant condition at the evidence-record level. However, match rates do not materially improve because the attributed claimant is the top-level investor folder, while the summary claimant is usually a subfund or legal claimant name. The strict matcher still requires normalized claimant plus ISIN, so folder names such as `COURTNEY` do not match summary claimants such as `DEATH V PARTNERS LLC`.

## Top 20 Real Failure Examples

### 1. DEATH V PARTNERS LLC / US22546DAB29

Summary:
- claimant: DEATH V PARTNERS LLC
- normalized claimant: DEATH V PARTNERS LLC
- isin: US22546DAB29
- amount: 2725000

Closest Evidence Candidate:
- claimant: Courtney
- normalized claimant: COURTNEY
- investor folder: Courtney
- attribution method: inherited_from_investor_folder
- isin: US22546DAB29
- amount: 2725000
- evidence_id: 3f0b57ac-0335-5c98-bf9f-fda6b86d8c34

Failure reason: `claimant_mismatch`
Explanation: Evidence exists for ISIN US22546DAB29, but normalized summary claimant "DEATH V PARTNERS LLC" does not match closest evidence claimant "COURTNEY". The evidence claimant was attributed by inherited_from_investor_folder.

### 2. DEATH V PARTNERS LLC / US225436AA21

Summary:
- claimant: DEATH V PARTNERS LLC
- normalized claimant: DEATH V PARTNERS LLC
- isin: US225436AA21
- amount: 9289000

Closest Evidence Candidate:
- claimant: Courtney
- normalized claimant: COURTNEY
- investor folder: Courtney
- attribution method: inherited_from_investor_folder
- isin: US225436AA21
- amount: 9289000
- evidence_id: 9a4003d8-677d-57f9-a9c6-70232b708a2d

Failure reason: `claimant_mismatch`
Explanation: Evidence exists for ISIN US225436AA21, but normalized summary claimant "DEATH V PARTNERS LLC" does not match closest evidence claimant "COURTNEY". The evidence claimant was attributed by inherited_from_investor_folder.

### 3. CVI GENERALPARTNER LLC AUSSCHLIESSLICH HANDELND ALS GENERALPARTNER VON CVI CSF CAYMAN SECURITIES LP ACTING SOLELY IN ITS CAPACITY AS A GENERALPARTNER OF CVI CSF CAYMAN SECURITIES LP / US225436AA21

Summary:
- claimant: CVI GENERALPARTNER LLC AUSSCHLIESSLICH HANDELND ALS GENERALPARTNER VON CVI CSF CAYMAN SECURITIES LP ACTING SOLELY IN ITS CAPACITY AS A GENERALPARTNER OF CVI CSF CAYMAN SECURITIES LP
- normalized claimant: CVI GENERALPARTNER LLC AUSSCHLIESSLICH HANDELND ALS GENERALPARTNER VON CVI CSF CAYMAN SECURITIES LP ACTING SOLELY IN ITS CAPACITY AS A GENERALPARTNER OF CVI CSF CAYMAN SECURITIES LP
- isin: US225436AA21
- amount: 846000

Closest Evidence Candidate:
- claimant: Courtney
- normalized claimant: COURTNEY
- investor folder: Courtney
- attribution method: inherited_from_investor_folder
- isin: US225436AA21
- amount: 755000
- evidence_id: 3555162c-dbd4-5297-b713-fa6934d48296

Failure reason: `claimant_mismatch`
Explanation: Evidence exists for ISIN US225436AA21, but normalized summary claimant "CVI GENERALPARTNER LLC AUSSCHLIESSLICH HANDELND ALS GENERALPARTNER VON CVI CSF CAYMAN SECURITIES LP ACTING SOLELY IN ITS CAPACITY AS A GENERALPARTNER OF CVI CSF CAYMAN SECURITIES LP" does not match closest evidence claimant "COURTNEY". The evidence claimant was attributed by inherited_from_investor_folder.

### 4. FPI AA CAYMAN SECURITIES LTD / US225436AA21

Summary:
- claimant: FPI AA CAYMAN SECURITIES LTD
- normalized claimant: FPI AA CAYMAN SECURITIES LTD
- isin: US225436AA21
- amount: 876000

Closest Evidence Candidate:
- claimant: Courtney
- normalized claimant: COURTNEY
- investor folder: Courtney
- attribution method: inherited_from_investor_folder
- isin: US225436AA21
- amount: 755000
- evidence_id: 3555162c-dbd4-5297-b713-fa6934d48296

Failure reason: `claimant_mismatch`
Explanation: Evidence exists for ISIN US225436AA21, but normalized summary claimant "FPI AA CAYMAN SECURITIES LTD" does not match closest evidence claimant "COURTNEY". The evidence claimant was attributed by inherited_from_investor_folder.

### 5. GAIL GCF CAYMAN SECURITIES LTD / US225436AA21

Summary:
- claimant: GAIL GCF CAYMAN SECURITIES LTD
- normalized claimant: GAIL GCF CAYMAN SECURITIES LTD
- isin: US225436AA21
- amount: 1985000

Closest Evidence Candidate:
- claimant: Courtney
- normalized claimant: COURTNEY
- investor folder: Courtney
- attribution method: inherited_from_investor_folder
- isin: US225436AA21
- amount: 1600000
- evidence_id: 0fd0fa8e-e161-5341-9da3-b225866caa01

Failure reason: `claimant_mismatch`
Explanation: Evidence exists for ISIN US225436AA21, but normalized summary claimant "GAIL GCF CAYMAN SECURITIES LTD" does not match closest evidence claimant "COURTNEY". The evidence claimant was attributed by inherited_from_investor_folder.

### 6. GAIL CCF CAYMAN SECURITIES LTD / US225436AA21

Summary:
- claimant: GAIL CCF CAYMAN SECURITIES LTD
- normalized claimant: GAIL CCF CAYMAN SECURITIES LTD
- isin: US225436AA21
- amount: 2290000

Closest Evidence Candidate:
- claimant: Courtney
- normalized claimant: COURTNEY
- investor folder: Courtney
- attribution method: inherited_from_investor_folder
- isin: US225436AA21
- amount: 1600000
- evidence_id: 0fd0fa8e-e161-5341-9da3-b225866caa01

Failure reason: `claimant_mismatch`
Explanation: Evidence exists for ISIN US225436AA21, but normalized summary claimant "GAIL CCF CAYMAN SECURITIES LTD" does not match closest evidence claimant "COURTNEY". The evidence claimant was attributed by inherited_from_investor_folder.

### 7. GAIL CSC CAYMAN SECURITIES LTD / US225436AA21

Summary:
- claimant: GAIL CSC CAYMAN SECURITIES LTD
- normalized claimant: GAIL CSC CAYMAN SECURITIES LTD
- isin: US225436AA21
- amount: 3436000

Closest Evidence Candidate:
- claimant: Courtney
- normalized claimant: COURTNEY
- investor folder: Courtney
- attribution method: inherited_from_investor_folder
- isin: US225436AA21
- amount: 1600000
- evidence_id: 0fd0fa8e-e161-5341-9da3-b225866caa01

Failure reason: `claimant_mismatch`
Explanation: Evidence exists for ISIN US225436AA21, but normalized summary claimant "GAIL CSC CAYMAN SECURITIES LTD" does not match closest evidence claimant "COURTNEY". The evidence claimant was attributed by inherited_from_investor_folder.

### 8. CVI GENERALPARTNER LLC AUSSCHLIESSLICH HANDELND ALS GENERALPARTNER VON FPI AA CAYMAN SECURITIES LP ACTING SOLELY IN ITS CAPACITY AS A GENERALPARTNER OF FPI AA CAYMAN SECURITIES LP / US225436AA21

Summary:
- claimant: CVI GENERALPARTNER LLC AUSSCHLIESSLICH HANDELND ALS GENERALPARTNER VON FPI AA CAYMAN SECURITIES LP ACTING SOLELY IN ITS CAPACITY AS A GENERALPARTNER OF FPI AA CAYMAN SECURITIES LP
- normalized claimant: CVI GENERALPARTNER LLC AUSSCHLIESSLICH HANDELND ALS GENERALPARTNER VON FPI AA CAYMAN SECURITIES LP ACTING SOLELY IN ITS CAPACITY AS A GENERALPARTNER OF FPI AA CAYMAN SECURITIES LP
- isin: US225436AA21
- amount: 4498000

Closest Evidence Candidate:
- claimant: Courtney
- normalized claimant: COURTNEY
- investor folder: Courtney
- attribution method: inherited_from_investor_folder
- isin: US225436AA21
- amount: 1600000
- evidence_id: 0fd0fa8e-e161-5341-9da3-b225866caa01

Failure reason: `claimant_mismatch`
Explanation: Evidence exists for ISIN US225436AA21, but normalized summary claimant "CVI GENERALPARTNER LLC AUSSCHLIESSLICH HANDELND ALS GENERALPARTNER VON FPI AA CAYMAN SECURITIES LP ACTING SOLELY IN ITS CAPACITY AS A GENERALPARTNER OF FPI AA CAYMAN SECURITIES LP" does not match closest evidence claimant "COURTNEY". The evidence claimant was attributed by inherited_from_investor_folder.

### 9. JET MASTER LTD / US22546DAB29

Summary:
- claimant: JET MASTER LTD
- normalized claimant: JET MASTER LTD
- isin: US22546DAB29
- amount: 12852000

Closest Evidence Candidate:
- claimant: Courtney
- normalized claimant: COURTNEY
- investor folder: Courtney
- attribution method: inherited_from_investor_folder
- isin: US22546DAB29
- amount: 2725000
- evidence_id: 3f0b57ac-0335-5c98-bf9f-fda6b86d8c34

Failure reason: `claimant_mismatch`
Explanation: Evidence exists for ISIN US22546DAB29, but normalized summary claimant "JET MASTER LTD" does not match closest evidence claimant "COURTNEY". The evidence claimant was attributed by inherited_from_investor_folder.

### 10. CPA V CAYMAN SECURITIES LTD / US225436AA21

Summary:
- claimant: CPA V CAYMAN SECURITIES LTD
- normalized claimant: CPA V CAYMAN SECURITIES LTD
- isin: US225436AA21
- amount: 25569000

Closest Evidence Candidate:
- claimant: Courtney
- normalized claimant: COURTNEY
- investor folder: Courtney
- attribution method: inherited_from_investor_folder
- isin: US225436AA21
- amount: 9289000
- evidence_id: 9a4003d8-677d-57f9-a9c6-70232b708a2d

Failure reason: `claimant_mismatch`
Explanation: Evidence exists for ISIN US225436AA21, but normalized summary claimant "CPA V CAYMAN SECURITIES LTD" does not match closest evidence claimant "COURTNEY". The evidence claimant was attributed by inherited_from_investor_folder.

### 11. JET MASTER LTD / US225436AA21

Summary:
- claimant: JET MASTER LTD
- normalized claimant: JET MASTER LTD
- isin: US225436AA21
- amount: 26605000

Closest Evidence Candidate:
- claimant: Courtney
- normalized claimant: COURTNEY
- investor folder: Courtney
- attribution method: inherited_from_investor_folder
- isin: US225436AA21
- amount: 9289000
- evidence_id: 9a4003d8-677d-57f9-a9c6-70232b708a2d

Failure reason: `claimant_mismatch`
Explanation: Evidence exists for ISIN US225436AA21, but normalized summary claimant "JET MASTER LTD" does not match closest evidence claimant "COURTNEY". The evidence claimant was attributed by inherited_from_investor_folder.

### 12. COURTNEY MASTER FUND / US22546DAB29

Summary:
- claimant: COURTNEY MASTER FUND
- normalized claimant: COURTNEY MASTER FUND
- isin: US22546DAB29
- amount: 23565000

Closest Evidence Candidate:
- claimant: Courtney
- normalized claimant: COURTNEY
- investor folder: Courtney
- attribution method: inherited_from_investor_folder
- isin: US22546DAB29
- amount: 2725000
- evidence_id: 3f0b57ac-0335-5c98-bf9f-fda6b86d8c34

Failure reason: `claimant_mismatch`
Explanation: Evidence exists for ISIN US22546DAB29, but normalized summary claimant "COURTNEY MASTER FUND" does not match closest evidence claimant "COURTNEY". The evidence claimant was attributed by inherited_from_investor_folder.

### 13. BRID PARTNERS LLC / US22546DAB29

Summary:
- claimant: BRID PARTNERS LLC
- normalized claimant: BRID PARTNERS LLC
- isin: US22546DAB29
- amount: 24948000

Closest Evidence Candidate:
- claimant: Courtney
- normalized claimant: COURTNEY
- investor folder: Courtney
- attribution method: inherited_from_investor_folder
- isin: US22546DAB29
- amount: 2725000
- evidence_id: 3f0b57ac-0335-5c98-bf9f-fda6b86d8c34

Failure reason: `claimant_mismatch`
Explanation: Evidence exists for ISIN US22546DAB29, but normalized summary claimant "BRID PARTNERS LLC" does not match closest evidence claimant "COURTNEY". The evidence claimant was attributed by inherited_from_investor_folder.

### 14. BRID PARTNERS LLC / US225436AA21

Summary:
- claimant: BRID PARTNERS LLC
- normalized claimant: BRID PARTNERS LLC
- isin: US225436AA21
- amount: 51645000

Closest Evidence Candidate:
- claimant: Courtney
- normalized claimant: COURTNEY
- investor folder: Courtney
- attribution method: inherited_from_investor_folder
- isin: US225436AA21
- amount: 9289000
- evidence_id: 9a4003d8-677d-57f9-a9c6-70232b708a2d

Failure reason: `claimant_mismatch`
Explanation: Evidence exists for ISIN US225436AA21, but normalized summary claimant "BRID PARTNERS LLC" does not match closest evidence claimant "COURTNEY". The evidence claimant was attributed by inherited_from_investor_folder.

### 15. COURTNEY MASTER FUND / US225436AA21

Summary:
- claimant: COURTNEY MASTER FUND
- normalized claimant: COURTNEY MASTER FUND
- isin: US225436AA21
- amount: 70943000

Closest Evidence Candidate:
- claimant: Courtney
- normalized claimant: COURTNEY
- investor folder: Courtney
- attribution method: inherited_from_investor_folder
- isin: US225436AA21
- amount: 9289000
- evidence_id: 9a4003d8-677d-57f9-a9c6-70232b708a2d

Failure reason: `claimant_mismatch`
Explanation: Evidence exists for ISIN US225436AA21, but normalized summary claimant "COURTNEY MASTER FUND" does not match closest evidence claimant "COURTNEY". The evidence claimant was attributed by inherited_from_investor_folder.

### 16. BRID PARTNERS LLC / US225401AK46

Summary:
- claimant: BRID PARTNERS LLC
- normalized claimant: BRID PARTNERS LLC
- isin: US225401AK46
- amount: 11220000

Closest Evidence Candidate:
- claimant: Bridget
- normalized claimant: BRIDGET
- investor folder: Bridget
- attribution method: inherited_from_investor_folder
- isin: US225401AK46
- amount: [missing]
- evidence_id: 034b5701-f07d-56c6-b49b-6586c9ec8e2c

Failure reason: `claimant_mismatch`
Explanation: Evidence exists for ISIN US225401AK46, but normalized summary claimant "BRID PARTNERS LLC" does not match closest evidence claimant "BRIDGET". The evidence claimant was attributed by inherited_from_investor_folder.

### 17. DENISE CAPITALPARTNERS LP HANDELND FÜR IHREN INVESTMENT FUND DENISE MASTER FUND LP ON BEHALF OF ITS INVESTMENT FUND DENISE MASTER FUND LP / US225401AK46

Summary:
- claimant: DENISE CAPITALPARTNERS LP HANDELND FÜR IHREN INVESTMENT FUND DENISE MASTER FUND LP ON BEHALF OF ITS INVESTMENT FUND DENISE MASTER FUND LP
- normalized claimant: DENISE CAPITALPARTNERS LP HANDELND FÜR IHREN INVESTMENT FUND DENISE MASTER FUND LP ON BEHALF OF ITS INVESTMENT FUND DENISE MASTER FUND LP
- isin: US225401AK46
- amount: 16350000

Closest Evidence Candidate:
- claimant: Bridget
- normalized claimant: BRIDGET
- investor folder: Bridget
- attribution method: inherited_from_investor_folder
- isin: US225401AK46
- amount: [missing]
- evidence_id: 034b5701-f07d-56c6-b49b-6586c9ec8e2c

Failure reason: `claimant_mismatch`
Explanation: Evidence exists for ISIN US225401AK46, but normalized summary claimant "DENISE CAPITALPARTNERS LP HANDELND FÜR IHREN INVESTMENT FUND DENISE MASTER FUND LP ON BEHALF OF ITS INVESTMENT FUND DENISE MASTER FUND LP" does not match closest evidence claimant "BRIDGET". The evidence claimant was attributed by inherited_from_investor_folder.

### 18. DENISE CAPITALPARTNERS LP HANDELND FÜR IHREN INVESTMENT FUND DENISE TRUST MASTER FUND II LP ON BEHALF OF ITS INVESTMENT FUND DENISE TRUST MASTER FUND II LP / US225401AK46

Summary:
- claimant: DENISE CAPITALPARTNERS LP HANDELND FÜR IHREN INVESTMENT FUND DENISE TRUST MASTER FUND II LP ON BEHALF OF ITS INVESTMENT FUND DENISE TRUST MASTER FUND II LP
- normalized claimant: DENISE CAPITALPARTNERS LP HANDELND FÜR IHREN INVESTMENT FUND DENISE TRUST MASTER FUND II LP ON BEHALF OF ITS INVESTMENT FUND DENISE TRUST MASTER FUND II LP
- isin: US225401AK46
- amount: 3400000

Closest Evidence Candidate:
- claimant: Bridget
- normalized claimant: BRIDGET
- investor folder: Bridget
- attribution method: inherited_from_investor_folder
- isin: US225401AK46
- amount: [missing]
- evidence_id: 034b5701-f07d-56c6-b49b-6586c9ec8e2c

Failure reason: `claimant_mismatch`
Explanation: Evidence exists for ISIN US225401AK46, but normalized summary claimant "DENISE CAPITALPARTNERS LP HANDELND FÜR IHREN INVESTMENT FUND DENISE TRUST MASTER FUND II LP ON BEHALF OF ITS INVESTMENT FUND DENISE TRUST MASTER FUND II LP" does not match closest evidence claimant "BRIDGET". The evidence claimant was attributed by inherited_from_investor_folder.

### 19. DENISE CAPITALPARTNERS LP HANDELND FÜR IHREN INVESTMENT FUND DENISE TRUST MASTER FUND LP ON BEHALF OF ITS INVESTMENT FUND DENISE TRUST MASTER FUND LP / US225401AK46

Summary:
- claimant: DENISE CAPITALPARTNERS LP HANDELND FÜR IHREN INVESTMENT FUND DENISE TRUST MASTER FUND LP ON BEHALF OF ITS INVESTMENT FUND DENISE TRUST MASTER FUND LP
- normalized claimant: DENISE CAPITALPARTNERS LP HANDELND FÜR IHREN INVESTMENT FUND DENISE TRUST MASTER FUND LP ON BEHALF OF ITS INVESTMENT FUND DENISE TRUST MASTER FUND LP
- isin: US225401AK46
- amount: 2200000

Closest Evidence Candidate:
- claimant: Bridget
- normalized claimant: BRIDGET
- investor folder: Bridget
- attribution method: inherited_from_investor_folder
- isin: US225401AK46
- amount: [missing]
- evidence_id: 034b5701-f07d-56c6-b49b-6586c9ec8e2c

Failure reason: `claimant_mismatch`
Explanation: Evidence exists for ISIN US225401AK46, but normalized summary claimant "DENISE CAPITALPARTNERS LP HANDELND FÜR IHREN INVESTMENT FUND DENISE TRUST MASTER FUND LP ON BEHALF OF ITS INVESTMENT FUND DENISE TRUST MASTER FUND LP" does not match closest evidence claimant "BRIDGET". The evidence claimant was attributed by inherited_from_investor_folder.

### 20. JET MASTER LTD / US225401AK46

Summary:
- claimant: JET MASTER LTD
- normalized claimant: JET MASTER LTD
- isin: US225401AK46
- amount: 5780000

Closest Evidence Candidate:
- claimant: Bridget
- normalized claimant: BRIDGET
- investor folder: Bridget
- attribution method: inherited_from_investor_folder
- isin: US225401AK46
- amount: [missing]
- evidence_id: 034b5701-f07d-56c6-b49b-6586c9ec8e2c

Failure reason: `claimant_mismatch`
Explanation: Evidence exists for ISIN US225401AK46, but normalized summary claimant "JET MASTER LTD" does not match closest evidence claimant "BRIDGET". The evidence claimant was attributed by inherited_from_investor_folder.

