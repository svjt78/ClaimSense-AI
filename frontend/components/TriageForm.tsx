'use client';

import { useState } from 'react';
import { runTriage, TriageRequest } from '@/app/api/client';

interface TriageFormProps {
  onSubmit: (data: { run_id: string }) => void;
  onLoading: (loading: boolean) => void;
  onError: (error: string | null) => void;
}

interface SampleData {
  name: string;
  fnol_text: string;
  policy_text: string;
  adjuster_notes: string;
}

const SAMPLE_SCENARIOS: SampleData[] = [
  {
    name: "Simple Auto - Rear-End Collision",
    fnol_text: "My name is Sarah Johnson. On December 5th, 2024, around 3:30 PM, I was stopped at a red light on Main Street in downtown Chicago when another vehicle rear-ended me. The impact was moderate - my rear bumper has a noticeable dent and some scratches, but my car is still drivable. I didn't hit my head or anything, no injuries to report. The other driver, Michael Chen, was very apologetic and admitted he was distracted by his phone. Police Officer Badge #4521 came to the scene and took both our statements. He said a report would be filed within 48 hours. The other driver's insurance is with State Farm, policy number SF-9876543. This happened in the parking lane near the intersection of Main and 5th Street. My policy is for my 2019 Honda Accord.",
    policy_text: "AUTO INSURANCE POLICY - Personal Auto Coverage\n\nNamed Insured: Sarah Johnson\nPolicy Number: POL-2024-8875\nPolicy Period: January 1, 2024 - January 1, 2025\nVehicle: 2019 Honda Accord, VIN: 1HGCV1F36KA123456\n\nCOVERAGES:\n- Collision Coverage: Pays for damage to your vehicle from collision with another vehicle or object. Deductible: $500. This coverage applies when the policy is active on the date of loss.\n- Liability Coverage: Bodily Injury $100,000/$300,000, Property Damage $100,000\n- Comprehensive Coverage: Deductible $250\n- Uninsured/Underinsured Motorist Coverage: $100,000/$300,000\n\nEXCLUSIONS:\n- Damage from intentional acts\n- Racing or speed contests\n- Vehicle used for commercial purposes or ride-sharing\n- Damage from wear and tear or mechanical breakdown\n\nCONDITIONS:\n- You must report claims promptly\n- You must cooperate with our investigation\n- No coverage if you make fraudulent statements",
    adjuster_notes: "Initial contact made with insured Sarah Johnson via phone. She was calm and cooperative. Described being rear-ended while stopped at a red light. Photos received via email show moderate damage to rear bumper - clear impact point with paint transfer visible. Bumper is cracked but no frame damage apparent from photos. Rear lights are intact and functional. Insured confirmed vehicle is drivable and she drove it home after the accident. No airbag deployment. No injuries reported at scene or after. Insured mentioned slight neck stiffness the next day but did not seek medical attention and feels fine now. Other driver accepted fault at scene according to insured's statement. Police report pending - report number PRD-2024-12-5521. No witnesses mentioned. Insured has good claim history - only one prior claim in 2018 for hail damage. Facts appear straightforward and consistent."
  },
  {
    name: "Property - Water Damage",
    fnol_text: "This is Robert Martinez calling about water damage in my home. Last night around 11 PM, I heard a loud sound from upstairs. When I went to check, I found water pouring from the ceiling in my master bedroom. It was coming from the bathroom above - the pipe under the sink had burst. By the time I shut off the main water valve, there was significant water damage. The bedroom ceiling is sagging in multiple places, the carpet is completely soaked, and water had started leaking down to the first floor damaging the living room ceiling as well. Some furniture is damaged - my dresser and nightstands got wet. I had to call an emergency plumber who came out at midnight and said the pipe failure was due to age and corrosion, not freezing. My home is at 742 Elm Street, Portland, Oregon. I've owned it for 8 years. This is my homeowner's insurance claim. The plumber's emergency bill was $850. I'm staying with my sister because we can't use the master bedroom.",
    policy_text: "HOMEOWNERS INSURANCE POLICY - HO-3 Special Form\n\nNamed Insured: Robert Martinez\nPolicy Number: HO-2024-3392\nProperty Address: 742 Elm Street, Portland, OR 97201\nPolicy Period: March 15, 2024 - March 15, 2025\nDwelling Coverage: $450,000\nPersonal Property Coverage: $225,000 (50% of dwelling)\nDeductible: $1,000\n\nCOVERAGED PERILS - DWELLING:\nWe cover sudden and accidental direct physical loss to the dwelling including:\n- Water damage from sudden and accidental discharge or overflow from plumbing, heating, or air conditioning systems\n- Damage from the weight of ice, snow, or sleet\n- Falling objects\n- Accidental discharge or overflow of water or steam\n\nEXCLUSIONS:\n- Flood (as defined by the policy)\n- Earth movement\n- Water damage from:\n  * Continuous or repeated seepage or leakage over time\n  * Backing up of sewers or drains\n  * Water below the surface of the ground\n- Wear and tear, deterioration, or latent defect\n- Mold or fungus (except as a result of a covered peril, limited to $10,000)\n\nADDITIONAL COVERAGES:\n- Emergency water removal and mitigation: Reasonable and necessary costs\n- Temporary living expenses: Actual Loss Sustained, up to 12 months",
    adjuster_notes: "Insured Robert Martinez filed claim via phone at 8:15 AM on December 6, 2024, less than 12 hours after loss occurred. Described sudden pipe burst under bathroom sink causing water damage to multiple rooms. Spoke with emergency plumber (Joe's Plumbing, invoice provided) who confirmed copper pipe failure due to corrosion - pipe appears original to 1985 construction. Photos from insured show: (1) Significant ceiling damage in master bedroom - sagging drywall, water stains covering approximately 60% of ceiling area; (2) Saturated carpet throughout bedroom, estimated 300 sq ft; (3) Water damage to wooden dresser and two nightstands - swelling and veneer separation visible; (4) Secondary damage to first-floor living room ceiling directly below - water stains and minor sagging; (5) Disconnected corroded copper pipe section. Insured shut off main water quickly which likely prevented more extensive damage. No prior water claims on this property. Concern: Need to assess for mold given water saturation timeframe. Recommended immediate water extraction and dehumidification. Insured asking about coverage for hotel stay - confirmed ALE coverage applies. Need to schedule inspection within 48 hours. Potential claim value: $15,000-$25,000 for repairs, plus temporary housing. Coverage question: Was this 'sudden and accidental' or related to long-term deterioration?"
  },
  {
    name: "Complex Auto - Multi-Vehicle Accident",
    fnol_text: "My name is Jennifer Park. I was involved in a serious three-car accident yesterday on Highway 101 near the San Francisco airport. It was raining heavily. I was driving in the middle lane when a pickup truck in the right lane suddenly swerved into my lane without signaling, trying to avoid debris on the road. I had to brake hard and swerve left to avoid being hit, but I lost control on the wet pavement and sideswiped a Tesla in the left lane. My car then spun and was hit again by the pickup truck on my rear passenger side. The impact deployed my airbags. I hit my head on the side window and was taken to SF General Hospital by ambulance. They did a CT scan and said I have a mild concussion and whiplash. I was released the same day but told to follow up with my doctor. My 7-year-old daughter was in the back seat - she's okay but very shaken up, no injuries. My 2022 Toyota Camry has damage on both the driver's side and rear passenger side - the car is not drivable and was towed to AutoNation collision center. The Tesla driver, David Wong, is claiming I hit him and damaged his door and fender. The pickup driver, whose name I didn't get clearly, left the scene before police arrived. Other witnesses said they saw the pickup swerve first. CHP Officer Morrison took the report. This all happened around 5 PM during rush hour on December 4th.",
    policy_text: "AUTO INSURANCE POLICY - Personal Auto Coverage\n\nNamed Insured: Jennifer Park\nPolicy Number: POL-2024-7723\nPolicy Period: June 1, 2024 - June 1, 2025\nVehicle: 2022 Toyota Camry, VIN: 4T1B11HK1NU123789\n\nCOVERAGES:\n- Collision Coverage: Deductible $1,000. Covers damage to your vehicle from collision with another vehicle or object regardless of fault.\n- Liability Coverage: Bodily Injury $250,000/$500,000, Property Damage $100,000. Covers injuries and property damage you cause to others.\n- Medical Payments: $5,000 per person. Covers medical expenses for you and passengers regardless of fault.\n- Uninsured/Underinsured Motorist Coverage: Bodily Injury $250,000/$500,000, Property Damage $100,000\n- Rental Reimbursement: $50/day, 30 day maximum\n\nEXCLUSIONS:\n- Intentional damage\n- Racing or competitive events\n- Using vehicle for ride-sharing or delivery services without commercial coverage\n- Driving under the influence\n- Damage from wear and tear\n\nCONDITIONS:\n- Duty to cooperate with investigation\n- No admission of liability without our consent\n- Must report all accidents within 24 hours or as soon as practicable\n- We have the right to inspect the vehicle\n- Subrogation rights apply",
    adjuster_notes: "High-severity multi-vehicle accident. Insured Jennifer Park called while still at hospital - clearly distressed but coherent. Initial facts: Three-vehicle chain reaction on Highway 101 in rain. Unidentified pickup truck allegedly initiated sequence by swerving to avoid road debris, forcing insured to take evasive action. Insured lost control on wet pavement, sideswiped third party (Tesla), then was struck by original pickup truck which then fled scene (possible hit-and-run). \n\nINJURIES: Insured transported via ambulance to SF General. CT scan performed - diagnosed with mild concussion and cervical strain (whiplash). Released same day with follow-up instructions. Medical bills estimated $8,000-$12,000 for ER visit alone. Potential for ongoing treatment. Minor daughter (7 yo) was passenger - no physical injuries reported but emotional distress noted. \n\nVEHICLE DAMAGES: 2022 Camry towed to AutoNation - not drivable. Airbags deployed (both front). Preliminary assessment from tow driver indicates driver side damage (sideswipe) and rear passenger quarter panel damage (impact). Estimating significant damage, likely $20,000+. Possible total loss given airbag deployment and dual impact points. \n\nLIABILITY CONCERNS: Third-party claimant David Wong (Tesla driver) alleges our insured at fault for sideswiping his vehicle. Tesla damage to driver door and front fender - estimate unknown. Our insured claims she was forced to swerve by pickup truck. Witnesses allegedly support insured's version per CHP report (not yet received). Pickup truck fled scene - possible uninsured motorist claim if driver not identified. \n\nISSUES TO INVESTIGATE:\n1. Obtain CHP report - witness statements critical for liability determination\n2. Road conditions and debris - was pickup's swerve reasonable?\n3. Identify fleeing pickup truck - CHP investigating hit-and-run\n4. Interview David Wong (Tesla owner) - get his statement and photos\n5. Inspect Camry - document all damage points, download EDR data if possible\n6. Medical follow-up - track treatment, possibility of soft tissue claims\n7. Consider uninsured motorist coverage if pickup not identified\n8. Rental car needed immediately per insured\n\nCOMPLEXITY FACTORS: Multi-vehicle, competing liability theories, injuries with ongoing treatment potential, hit-and-run element, minor child involved (emotional distress?), likely subrogation opportunity, possible UM claim. Reserve recommendation: $45,000-$75,000."
  },
  {
    name: "Potential Fraud - Staged Accident",
    fnol_text: "Yeah, hi, this is Marcus Thompson. I need to report an accident. It happened today around noon on Oak Street. I was driving my 2015 Nissan Altima and this other car just stopped suddenly in front of me for no reason, and I couldn't stop in time and rear-ended them. The driver got out and said his neck hurt and his back hurt. There was another passenger too who also said she was hurt. They both said they wanted an ambulance but then changed their minds and said they'd go to the doctor themselves. The damage to my car is pretty bad - front bumper is smashed, hood is bent. Their car, it was like an older Honda, didn't look too damaged, just the rear bumper had some damage. I didn't get the other driver's info because he said he'd call his insurance and drove off. Wait, actually I think I have a phone number he gave me. No police came - we didn't call them because the other driver said it wasn't necessary since nobody was seriously hurt. Oh, and there was this guy who saw it happen - he came over and gave me his number as a witness. This is my first accident. I just got this car three months ago.",
    policy_text: "AUTO INSURANCE POLICY - Personal Auto Coverage\n\nNamed Insured: Marcus Thompson\nPolicy Number: POL-2024-9547\nPolicy Period: September 15, 2024 - September 15, 2025  \nVehicle: 2015 Nissan Altima, VIN: 1N4AL3AP0FC123456\nPolicy Effective Date: September 15, 2024 (NEW POLICY)\n\nCOVERAGES:\n- Collision Coverage: Deductible $500. Added to policy September 15, 2024.\n- Liability Coverage: Bodily Injury $50,000/$100,000 (State Minimum), Property Damage $25,000\n- NO Medical Payments Coverage\n- NO Uninsured Motorist Coverage (waived by insured)\n\nEXCLUSIONS:\n- Fraud or material misrepresentation voids all coverage\n- Intentional acts\n- Staged accidents or collusion\n- False statements regarding accident circumstances\n- Racing or competitive use\n\nCONDITIONS:\n- You must report accidents promptly and cooperate fully\n- You must report accidents to police when required by law\n- Making false statements may result in policy cancellation and criminal prosecution\n- We reserve the right to investigate all claims\n- You must not admit fault or make commitments without our approval",
    adjuster_notes: "POTENTIAL FRAUD INDICATORS - RECOMMEND SIU REFERRAL\n\nClaim reported by Marcus Thompson for rear-end collision. Multiple red flags during initial phone interview:\n\nRED FLAGS:\n1. Other vehicle fled scene without proper information exchange - highly unusual for someone claiming injuries\n2. Two occupants claiming injuries but refused ambulance and left scene - inconsistent with genuine injury claims\n3. No police report despite injuries being claimed and significant property damage\n4. Insured unsure of basic details - story somewhat incoherent and changed during call\n5. Collision coverage added only 2.5 months before loss (September 15, policy started Sept 15)\n6. This is a NEW policy - no prior insurance history provided\n7. 'Witness' appeared immediately and gave contact info - possible accomplice\n8. Other driver 'drove off' despite claiming injuries - extremely suspicious\n9. Insured describes front-end damage as 'pretty bad' but other vehicle minimal damage - physics questionable\n10. Pattern matches staged rear-end collision scheme\n\nADDITIONAL CONCERNS:\n- Insured vague about accident location ('Oak Street' - which Oak Street? What city?)\n- Time given as 'around noon' - no specifics\n- No description of why other vehicle 'stopped suddenly for no reason'\n- Insured has other driver's phone number but not insurance info - backwards priority\n- Claims this is first accident ever but seems familiar with process\n\nACTION ITEMS:\n1. DO NOT dispatch appraiser yet\n2. Refer to SIU (Special Investigations Unit) immediately\n3. Run background check on Marcus Thompson\n4. Attempt contact with 'other driver' phone number provided - likely burner phone or accomplice\n5. Interview 'witness' - assess credibility\n6. Request recorded statement from insured with detailed timeline\n7. Check for prior claims with other carriers\n8. Vehicle history report on 2015 Altima - check for prior damage, title history\n9. Verify insured's address and employment\n10. Search for pattern of similar claims in area - possible ring\n11. If other parties file bodily injury claims, immediate medical record authorization and IME\n12. Preserve right to deny coverage pending investigation\n\nLIKELY SCENARIO: Staged accident scheme. Insured may be victim or participant. Other vehicle occupants may file inflated or fabricated injury claims. 'Witness' likely part of scheme to corroborate insured's version. Need to act quickly before repairs made or evidence lost.\n\nRECOMMENDATION: Place coverage reservation letter. Full SIU investigation before any payments. High probability of coverage denial if fraud confirmed. Alert claims management and underwriting."
  }
];

export default function TriageForm({ onSubmit, onLoading, onError }: TriageFormProps) {
  const [formData, setFormData] = useState<TriageRequest>({
    fnol_text: '',
    policy_text: '',
    adjuster_notes: '',
  });
  const [selectedSampleIdx, setSelectedSampleIdx] = useState<string>('');

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    onError(null);
    onLoading(true);

    try {
      const startResponse = await runTriage(formData);
      onSubmit({ run_id: startResponse.run_id });
    } catch (err) {
      onError(err instanceof Error ? err.message : 'Unknown error');
      onLoading(false);
    }
  };

  const handleSampleSelect = (e: React.ChangeEvent<HTMLSelectElement>) => {
    const idx = e.target.value;
    setSelectedSampleIdx(idx);

    // Empty selection clears the form
    if (idx === '') {
      setFormData({
        fnol_text: '',
        policy_text: '',
        adjuster_notes: '',
      });
      return;
    }

    const sample = SAMPLE_SCENARIOS[Number(idx)];
    if (!sample) return;

    setFormData({
      fnol_text: sample.fnol_text,
      policy_text: sample.policy_text,
      adjuster_notes: sample.adjuster_notes,
    });
  };

  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      {/* Sample Selector */}
      <div className="bg-blue-900/20 border border-blue-700 rounded-lg p-4">
        <label className="block text-sm font-medium text-blue-300 mb-2">
          📋 Load Sample Scenario (Optional)
        </label>
        <select
          value={selectedSampleIdx}
          onChange={handleSampleSelect}
          className="w-full px-4 py-2 bg-gray-800 border border-gray-700 rounded-lg text-gray-100 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
        >
          <option value="">-- Select a sample scenario --</option>
          {SAMPLE_SCENARIOS.map((sample, idx) => (
            <option key={sample.name} value={idx.toString()}>
              {sample.name}
            </option>
          ))}
        </select>
        <p className="mt-2 text-xs text-gray-400">
          Choose a pre-filled scenario to quickly test the system, or enter your own claim details below.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-6">
        {/* FNOL Text */}
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-2">
            First Notice of Loss (FNOL)
          </label>
          <textarea
            value={formData.fnol_text}
            onChange={(e) => setFormData({ ...formData, fnol_text: e.target.value })}
            className="w-full h-32 px-4 py-3 bg-gray-800 border border-gray-700 rounded-lg text-gray-100 placeholder-gray-500 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            placeholder="Describe the incident (e.g., 'I was rear-ended at a stoplight...')"
            required
          />
        </div>

        {/* Policy Text */}
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-2">
            Policy Information
          </label>
          <textarea
            value={formData.policy_text}
            onChange={(e) => setFormData({ ...formData, policy_text: e.target.value })}
            className="w-full h-32 px-4 py-3 bg-gray-800 border border-gray-700 rounded-lg text-gray-100 placeholder-gray-500 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            placeholder="Policy coverage details..."
            required
          />
        </div>

        {/* Adjuster Notes */}
        <div>
          <label className="block text-sm font-medium text-gray-300 mb-2">
            Human Adjuster Notes from FNOL
          </label>
          <textarea
            value={formData.adjuster_notes}
            onChange={(e) => setFormData({ ...formData, adjuster_notes: e.target.value })}
            className="w-full h-32 px-4 py-3 bg-gray-800 border border-gray-700 rounded-lg text-gray-100 placeholder-gray-500 focus:ring-2 focus:ring-blue-500 focus:border-transparent"
            placeholder="Adjuster observations, photos, evidence..."
            required
          />
        </div>
      </div>

      <button
        type="submit"
        className="w-full px-6 py-3 bg-blue-600 hover:bg-blue-700 text-white font-medium rounded-lg transition-colors focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 focus:ring-offset-gray-900"
      >
        Run Triage
      </button>
    </form>
  );
}
