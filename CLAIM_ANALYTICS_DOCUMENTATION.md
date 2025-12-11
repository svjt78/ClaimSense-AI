# Claim Analytics Documentation

Complete reference for all fields, metrics, and calculations in the **Claim Analytics** tab.

---

## 📊 Key Metrics Dashboard

### 1. Estimated Claim Value 💰

**Description**: Total reserve amount estimated for the claim.

**Calculation Formula**:
```
Base Value =
  - High Severity: $45,000
  - Medium Severity: $18,000
  - Low Severity: $8,000

Complexity Multiplier =
  - High Complexity: 1.5x
  - Medium Complexity: 1.2x
  - Low Complexity: 1.0x

Estimated Value = Base Value × Complexity Multiplier
```

**Example**:
- Medium Severity + High Complexity = $18,000 × 1.5 = $27,000
- High Severity + Medium Complexity = $45,000 × 1.2 = $54,000

**Purpose**: Provides initial reserve estimate for financial planning and case management.

---

### 2. Risk Score ⚠️

**Description**: Overall claim risk assessment scored from 0-100.

**Calculation Formula**:
```
Risk Score =
  - High Complexity: 65
  - Medium Complexity: 45
  - Low Complexity: 25
```

**Risk Level Classification**:
- **High Risk**: Score ≥ 60 (Red indicator)
- **Medium Risk**: Score 40-59 (Yellow indicator)
- **Low Risk**: Score < 40 (Green indicator)

**Factors Considered**:
- Claim complexity
- Severity level
- Number of parties involved
- Evidence clarity
- Liability determination

**Purpose**: Flags claims requiring elevated oversight, senior adjuster review, or special handling.

---

### 3. Complexity Score 🎯

**Description**: Numerical complexity rating on a scale of 1-10.

**Calculation Formula**:
```
Complexity Score =
  - High Complexity: 8
  - Medium Complexity: 5
  - Low Complexity: 3
```

**Score Interpretation**:
- **1-3**: Simple, straightforward claims (standard processing)
- **4-6**: Moderate complexity (experienced adjuster)
- **7-10**: High complexity (senior adjuster, possible specialist consultation)

**Purpose**: Determines appropriate adjuster assignment and processing workflow.

---

### 4. Processing Time ⏱️

**Description**: Estimated days from initial triage to claim resolution.

**Calculation Formula**:
```
Processing Days =
  - High Complexity: 45 days
  - Medium Complexity: 21 days
  - Low Complexity: 7 days
```

**Timeline Breakdown**:
- **7 days**: Simple claims (clear liability, minor damages, complete documentation)
- **21 days**: Medium claims (investigation needed, moderate damages, standard negotiation)
- **45 days**: Complex claims (multiple parties, high damages, extensive investigation, potential litigation)

**Purpose**: Sets customer expectations and manages workflow planning.

---

## 🔍 Risk Indicators

### 1. Fraud Risk

**Description**: Probability (0-100%) that claim contains fraudulent elements.

**Calculation Formula**:
```
Fraud Risk % =
  - High Complexity: 35%
  - Medium Complexity: 20%
  - Low Complexity: 15%
```

**Contributing Factors Evaluated**:
- Prior claims history (frequency and patterns)
- Consistency of claim details
- Number of parties involved
- Evidence quality and timeline
- Reported facts vs. objective findings

**Risk Thresholds**:
- **High (≥70%)**: Red flag - immediate fraud investigation team referral
- **Medium (40-69%)**: Yellow flag - enhanced verification procedures
- **Low (<40%)**: Green - standard processing with routine checks

**Purpose**: Early fraud detection to minimize financial loss and expedite legitimate claims.

---

### 2. Litigation Probability

**Description**: Likelihood (0-100%) that claim will result in legal action.

**Calculation Formula**:
```
Litigation Risk % =
  - High Severity: 55%
  - Medium Severity: 35%
  - Low Severity: 25%
```

**Factors Influencing Score**:
- Severity of injuries (bodily harm increases litigation risk)
- Liability clarity (disputed liability increases risk)
- Policy coverage adequacy
- Presence of multiple parties
- Historical litigation rates for similar claims

**Risk Thresholds**:
- **High (≥70%)**: Probable litigation - engage legal counsel early
- **Medium (40-69%)**: Possible litigation - monitor closely, document thoroughly
- **Low (<40%)**: Unlikely litigation - standard resolution path

**Purpose**: Proactive legal resource allocation and settlement strategy planning.

---

### 3. Settlement Likelihood

**Description**: Probability (0-100%) of successful out-of-court settlement.

**Calculation Formula**:
```
Settlement Likelihood = 75% (baseline for most claims)

Adjustments:
- Clear coverage: +10%
- Adequate documentation: +5%
- Disputed liability: -15%
- Multiple parties: -10%
- High emotional distress: -5%
```

**Factors Increasing Settlement Probability**:
- Clear policy coverage alignment
- Adequate documentation provided
- Standard claim profile (no unusual circumstances)
- Reasonable claimant expectations
- Strong adjuster-claimant communication

**Factors Decreasing Settlement Probability**:
- Coverage disputes
- Missing critical evidence
- Unrealistic claimant demands
- Multiple conflicting parties

**Purpose**: Guides negotiation strategy and settlement authority levels.

---

### 4. Customer Satisfaction

**Description**: Predicted customer experience score (0-100%).

**Calculation Formula**:
```
Base Score = 80%

Adjustments:
- Prompt initial response: +5%
- Clear communication plan: +5%
- Timeline communicated: +5%
- Delayed response (>24h): -10%
- Complex process: -5%
- High severity: -5%
```

**Key Drivers**:
- Speed of initial response
- Communication clarity and frequency
- Transparency in process
- Timeline expectations set
- Adjuster empathy and professionalism

**Purpose**: Identifies claims at risk of poor customer experience for proactive intervention.

---

## 📊 Comparative Analytics

### 1. Claim Value vs Similar Claims

**Description**: Percentile ranking of this claim's value compared to similar claim types.

**Calculation Formula**:
```
Value Percentile = 68% (synthetic baseline)

Interpretation:
- This claim is valued higher than 68% of similar claims
- Falls in the upper-middle range of typical claim values
```

**Comparison Criteria**:
- Same loss type (e.g., water damage, auto accident, property damage)
- Same severity level
- Similar geographic region
- Same time period (last 12 months)

**Example**: A $25,000 water damage claim in the 68th percentile means it's more expensive than 68% of recent water damage claims, indicating above-average but not exceptional cost.

**Purpose**: Validates reserve adequacy and identifies outlier claims for additional review.

---

### 2. Processing Complexity

**Description**: Percentile ranking of this claim's complexity compared to similar claims.

**Calculation Formula**:
```
Complexity Percentile =
  - High Complexity: 85th percentile
  - Medium Complexity: 55th percentile
  - Low Complexity: 25th percentile

Interpretation:
- 85th percentile: More complex than 85% of similar claims
- 55th percentile: Average complexity for claim type
- 25th percentile: Simpler than 75% of similar claims
```

**Complexity Factors**:
- Number of parties involved
- Evidence quality and availability
- Liability determination difficulty
- Investigation requirements
- Specialized expertise needed

**Purpose**: Justifies adjuster assignment levels and processing timelines.

---

### 3. Reserve Adequacy

**Description**: Assessment (0-100%) of whether initial reserve is sufficient.

**Calculation Formula**:
```
Reserve Adequacy = 78% (baseline)

Adequacy Levels:
- ≥85%: Reserve is highly adequate
- 70-84%: Reserve is adequate
- 50-69%: Reserve may be insufficient - monitor closely
- <50%: Reserve is likely insufficient - increase recommended
```

**Factors Evaluated**:
- Historical final settlement amounts for similar claims
- Current reserve vs. predicted final cost
- Uncertainty factors (pending investigations, unclear liability)
- Inflation adjustments
- Regional cost variations

**Purpose**: Guides reserve adjustment decisions and financial forecasting accuracy.

---

## 💵 Estimated Cost Breakdown

### Total Cost Allocation

**Calculation Formula**:
```
Total Estimated Cost = Estimated Claim Value (from Key Metrics)

Category Allocations (as % of total):
1. Repairs/Property Damage: 45%
2. Medical/Bodily Injury: 25%
3. Legal/Administrative: 15%
4. Investigation/Inspection: 10%
5. Contingency Reserve: 5%
```

### 1. Repairs/Property Damage (45%)

**Description**: Direct costs for physical repairs, replacements, or property restoration.

**Calculation**:
```
Repairs Cost = Total Cost × 0.45
```

**Includes**:
- Vehicle repairs (auto claims)
- Property restoration (home/property claims)
- Equipment replacement
- Structural repairs
- Contents replacement

**Example**: $27,000 total × 45% = $12,150 for repairs

---

### 2. Medical/Bodily Injury (25%)

**Description**: Healthcare costs and compensation for injuries sustained.

**Calculation**:
```
Medical Cost = Total Cost × 0.25
```

**Includes**:
- Emergency medical treatment
- Hospitalization costs
- Ongoing medical care
- Physical therapy/rehabilitation
- Medical equipment
- Pain and suffering compensation

**Example**: $27,000 total × 25% = $6,750 for medical

---

### 3. Legal/Administrative (15%)

**Description**: Legal fees, administrative processing, and claim handling costs.

**Calculation**:
```
Legal/Admin Cost = Total Cost × 0.15
```

**Includes**:
- Attorney fees (if litigation)
- Legal consultation
- Court costs and filing fees
- Administrative processing fees
- Expert witness fees
- Document preparation

**Example**: $27,000 total × 15% = $4,050 for legal/administrative

---

### 4. Investigation/Inspection (10%)

**Description**: Costs for investigating claim validity and assessing damages.

**Calculation**:
```
Investigation Cost = Total Cost × 0.10
```

**Includes**:
- Scene investigation
- Professional inspections (structural, mechanical, medical)
- Forensic analysis
- Witness interviews
- Evidence collection
- Expert assessments

**Example**: $27,000 total × 10% = $2,700 for investigation

---

### 5. Contingency Reserve (5%)

**Description**: Buffer for unexpected costs and claim developments.

**Calculation**:
```
Contingency = Total Cost × 0.05
```

**Purpose**:
- Covers unforeseen complications
- Accounts for cost escalation
- Provides buffer for negotiation flexibility
- Protects against estimate inaccuracies

**Example**: $27,000 total × 5% = $1,350 for contingency

---

## 📈 Historical Trends & Insights

### 1. Similar Claims Trend 📊

**Description**: Analysis of how this claim type has evolved over recent periods.

**Data Points**:
- Claim frequency trends (increase/decrease %)
- Average settlement amounts
- Time period analyzed (typically last quarter)
- Geographic patterns

**Sample Insight**:
```
"Multi-vehicle accident claims have increased by 12% in the last quarter,
with average settlement at $23,000"
```

**Calculation**:
```
Trend % = ((Current Period Claims - Previous Period Claims) / Previous Period Claims) × 100

Average Settlement = 85% of estimated value (historical data shows final settlements
average 85% of initial estimates)
```

**Purpose**: Provides context for current claim and identifies emerging patterns.

---

### 2. Processing Benchmark ⏱️

**Description**: Typical resolution timeframe for similar complexity claims.

**Calculation**:
```
Benchmark Range = Estimated Days ± 3-5 days variance

Example for Medium Complexity (21 days):
- Typical range: 18-26 days
- Fast track: 18 days (80th percentile efficiency)
- Standard: 21 days (50th percentile)
- Extended: 26 days (20th percentile)
```

**Factors Affecting Timeline**:
- Adjuster workload
- Evidence availability
- Party responsiveness
- Investigation complexity
- Negotiation duration

**Purpose**: Sets realistic expectations and identifies process improvement opportunities.

---

### 3. Cost Prediction Accuracy 💰

**Description**: Reliability of AI model's cost predictions for this claim type.

**Calculation**:
```
Prediction Accuracy = ±15% margin (for medium severity claims)

Accuracy by Severity:
- Low Severity: ±10% (higher predictability)
- Medium Severity: ±15% (moderate variability)
- High Severity: ±25% (more unknowns)
```

**Confidence Intervals**:
```
For a $27,000 estimate with ±15% accuracy:
- Expected Range: $22,950 - $31,050
- High Confidence: $24,300 - $29,700 (±10%)
- Worst Case: $20,250 - $33,750 (±25%)
```

**Purpose**: Helps adjusters understand reliability of initial estimates and plan for variance.

---

### 4. Success Rate ✅

**Description**: Percentage of similar claims resolved successfully without litigation.

**Calculation**:
```
Success Rate = 89% (baseline for medium complexity claims)

Success Rate by Complexity:
- Low Complexity: 95% (straightforward resolution)
- Medium Complexity: 89% (standard resolution)
- High Complexity: 72% (more challenging resolution)
```

**"Success" Defined As**:
- Claim settled without litigation
- Customer satisfaction ≥ 70%
- Settlement within 10% of initial estimate
- Resolved within expected timeframe
- No appeals or reopening

**Purpose**: Sets realistic expectations for claim outcome and resolution pathway.

---

## 🚩 Attention Required Flags

### Flag Trigger Conditions

**1. High Complexity Flag**
```
Condition: Complexity = "High"
Message: "High complexity - Senior adjuster assignment recommended"
Action: Route to senior adjuster queue
```

**2. High Severity Flag**
```
Condition: Severity = "High"
Message: "High severity - Medical review required within 48 hours"
Action: Priority medical review scheduling
```

**3. Elevated Risk Flag**
```
Condition: Risk Score > 50
Message: "Elevated risk score - Additional oversight recommended"
Action: Supervisor notification and enhanced monitoring
```

**4. Fraud Risk Flag**
```
Condition: Fraud Risk > 60%
Message: "Elevated fraud indicators - SIU referral recommended"
Action: Special Investigations Unit review
```

**5. Litigation Risk Flag**
```
Condition: Litigation Risk > 60%
Message: "High litigation probability - Legal counsel consultation advised"
Action: Early legal team engagement
```

---

## 🎯 Data Sources & Methodology

### Current Implementation

**Data Generation**: Synthetic/simulated based on claim characteristics

**Input Variables**:
1. **Claim Severity** (from Intake Agent)
   - Extracted from FNOL text
   - Classified as High/Medium/Low

2. **Complexity Level** (from Triage Agent)
   - Analyzed from evidence and policy factors
   - Classified as High/Medium/Low

3. **Loss Type** (from Intake Agent)
   - Categorized by claim nature (water damage, auto accident, etc.)

4. **Evidence Quality** (from Evidence Agent)
   - Key facts count
   - Consistency assessment
   - Gap identification

### Future Enhancements (Production Implementation)

**Real Analytics Engine**:
1. **Historical Database Integration**
   - Query past claims by type, severity, region
   - Calculate actual percentiles and benchmarks
   - Identify true success rates and timelines

2. **Machine Learning Models**
   - Train on historical claim data
   - Predict final settlement amounts
   - Classify fraud risk using pattern recognition
   - Forecast litigation probability using case law analysis

3. **Live Market Data**
   - Regional cost variations (repair costs, medical costs)
   - Inflation adjustments
   - Legal precedent updates
   - Industry benchmarking

4. **Dynamic Risk Scoring**
   - Real-time fraud detection algorithms
   - Behavioral pattern analysis
   - Network analysis for organized fraud
   - Sentiment analysis of communications

---

## 📖 Usage Guidelines

### For Adjusters

**1. Initial Review**
- Check Key Metrics Dashboard first for quick overview
- Review flags for immediate action items
- Assess Risk Indicators to determine handling approach

**2. Case Planning**
- Use Processing Time estimate to set customer expectations
- Review Cost Breakdown to understand reserve allocation
- Check Comparative Analytics to validate estimates

**3. Ongoing Monitoring**
- Track against Processing Benchmark
- Monitor Risk Indicators for changes
- Adjust reserves based on Reserve Adequacy

### For Supervisors

**1. Queue Management**
- Use Complexity Score for adjuster assignment
- Prioritize high Risk Score claims
- Monitor Processing Time for SLA compliance

**2. Quality Assurance**
- Review Cost Prediction Accuracy
- Validate reserve adequacy across portfolio
- Track Success Rates by adjuster

**3. Strategic Planning**
- Analyze Historical Trends
- Identify training needs from common patterns
- Optimize workflows based on benchmarks

---

## 🔧 Technical Notes

### Calculation Updates

All calculations are performed in real-time when the analytics tab is rendered. Updates occur:
- When claim is first triaged
- When agent outputs are updated
- When user refreshes the analytics tab

### Performance Optimization

Current synthetic data generation is **instantaneous**. Production implementation with real database queries should implement:
- Caching of historical benchmark data (refresh daily)
- Async loading of complex calculations
- Progressive rendering of analytics sections

### Data Accuracy

**Current**: Synthetic data for demonstration purposes
**Production**: Should integrate with:
- Claims management system (historical data)
- Actuarial databases (loss projections)
- Fraud detection systems (risk scores)
- Legal databases (litigation trends)

---

## 📞 Support & Feedback

For questions or suggestions regarding analytics calculations:
- Technical issues: Contact development team
- Calculation methodology: Contact actuarial team
- Business logic: Contact claims operations manager

---

**Version**: 1.0
**Last Updated**: December 10, 2025
**Maintained By**: ClaimSense AI Development Team
