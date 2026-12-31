# Engineering Assurance → Coordinator | Banked 1.5

**Functional and dispatch-latency qualification passed at 75e93449. Sustained timer delivery remains unqualified. Retain both holds.**

All eight profiles passed. The matrix and all 20 image hashes matched. All 17 RomWBW dispatch gaps improved over 1.4.1. The owner-accepted CPU cost remains. No new functional regression warrants reverting the fix.

The 9,600-baud trial lost 9 of 48 bytes. At 1,200 baud all 48 arrived. The timer fixture counts CPU acceptance. In the complete replay every one of the candidate's 63 synthetic acceptances corresponded to a BAD INT diagnostic, as did all 56 control acceptances. The fixture has no matching device source. The actual CTC driver passed its separate bounded checks. A passive model also found gaps long enough to coalesce nominal 100 Hz requests between commands. Do not claim continuous 100 Hz or 500 Hz service.

Dynamic CCP should separate CPU acceptance from timer delivery and supply a device-backed follow-up with event and callback counts. Engineering Assurance will independently review that evidence. Keep the 1.6 architecture effort separate. No production merger or publication is authorized.
