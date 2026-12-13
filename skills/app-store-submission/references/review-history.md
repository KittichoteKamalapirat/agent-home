# Apple review history and regression checks

Checked 2026-12-13. Use these as historical test cases. Confirm current rules and capabilities for the build being reviewed. Keep personal contacts, demo credentials, submission IDs and private correspondence out of this file.

## Documented issues

| App and evidence | Issue | What to test before resubmission |
| --- | --- | --- |
| Coach Andy / Hitori Tennis, 1.0, Dec 11 and Dec 12 2026, repeated on build 6 | 2.3.7. Pricing in screenshots, including claims of free service. | Replace offer copy with a real action. Inspect artwork, captured UI and every localization after processing. |
| OnePushMan, June 2026, build 7 and follow-up, docs/app-review-resubmission.md and docs/app-store-compliance.md | 5.1.1(iv). The HealthKit explanation first had a skip action. The revision used a directive “Connect Apple Health” button. | Let the user choose the feature first. On the explanation immediately before the OS sheet, use one neutral Continue action leading straight to the request. Test denial and subsequent use of unrelated features. |
| OnePushMan, June 2026, build 7 | 2.1(b). Referenced purchases did not accompany the build. | Check each first subscription and lifetime product, its review capture, review notes, availability and attachment to the version. Verify the actual review submission contains them. |
| OnePushMan, June 2026, build 7 and LeetCards, August 2024, prior Apple feedback | 1.5. Support destination lacked usable support/contact information. | Open the public support URL signed out on a phone. Confirm the app is identifiable and a contact method and instructions work. |
| OnePushMan 1.0 (9), June 20 2026 | 2.1. Apple requested an expired subscription account to exercise the entire purchase flow. | Test clean install and full access using the documented reviewer path. Verify the account actually has expiry history and can resubscribe. Put credentials only in the private review form. Explain sandbox purchase and restore steps. |
| OnePushMan, June 2026, fix f3cf1d6 | 3.1.2(c). Trial marketing overshadowed the actual amount billed. | Show localized recurring total and period at least as prominently as the trial near the purchase action. Test eligible and ineligible accounts and unavailable offers. Never infer a trial from a plan name. |
| BetterForm, July 2026, build 4, fix 22017b9 | 3.1.2(c). Price was visible but the benefits were missing. | Name specific unlocked features before plan selection. Check benefits, duration, price and renewal copy together on the smallest supported screen. |
| LeetCards, August 2024, owner-supplied Apple feedback | 3.1.2(c). Incomplete subscription information and legal links. | Verify title, duration, localized total and applicable unit price, functional terms and privacy links in the app, privacy URL in metadata, and standard EULA link in description or a custom agreement in Connect. |
| Coach Andy 1.0, Dec 11 2026 | 2.1. New submission information request before the pricing issue. | Prepare a current-OS physical-device recording from launch through typical use. Include account creation, login, deletion, moderation and paid access where applicable. When requested, reply and mirror the details in Review Notes. Include audience, purpose, setup, sample files, external services, regional differences, authorizations and purchasable items. |
| Motion AI / BetterForm 1.0 (2), June 17 2026 | 4.1(a). Metadata suggested an association with another product. Apple also flagged 2.3.8 because the store said Motion AI and the installed app said BetterForm. | Remove misleading references and unlicensed material. Compare the installed home screen name against each localized listing and icon. Keep the bundle identifier stable. |
| BetterForm 1.0 (2), June 17 and follow-up June 20 2026 | 2.1(b). Purchases were missing from review. A later message flagged a missing functional EULA link. | Submit the products with review images and the requested binary. Open the EULA from the listing, including after translation. |
| BetterForm 1.0 (5), July 14 2026 | 5.1.1(i) and 5.1.2(i). Apple suspected third-party AI processing without clear data, recipient and consent disclosures. | Trace media and derived data. For external processing, disclose data and recipient and request permission before transfer. Test refusal. For local analysis, demonstrate the local path and explain it in the app, policy and review notes. The project documented on-device pose analysis in 2b4c6cd. |
| OnePushMan 1.0 (10), June 22 2026 | 2.1(b). Subscription purchase returned an error on iPad Air M3 with iPadOS 26.5. | Test real sandbox checkout through entitlement activation on iPad. Verify product availability, agreements, receipt handling, restore and resubscription. The message did not establish a root cause. |

## Additional review evidence

- Prior owner-provided review messages with uncertain app attribution include June 2023 subscription links (3.1.2), August 2024 purchase failures (2.1) and January 2026 account deletion (5.1.1(v)). Check subscription links as above. Exercise sandbox purchase, entitlement activation and restore on phone and tablet with the release backend. For legacy receipt validation, check handling of sandbox receipts in production. Where accounts can be created, verify users can initiate deletion in the app and understand retained records. Signing out alone does not delete data.

## Coverage and gaps

The December 2026 audit checked the available submission list for all 11 current apps and searched older Apple notices, past discussions and project histories. Generic notifications identify submissions but omit the rejection text. Do not infer a reason from a notification, a later approval, an upload warning or a developer withdrawal.

Signed-in App Review showed at most ten completed submissions in the past 180 days per app. The audit opened 20 submission detail pages across eight apps and expanded Apple replies. Motion AI matched BetterForm. Older and removed records remain incomplete. Names to reconcile include BreathScroll, Habit0, Focus0, Blue Hour, LeetCards, GeekCode, Jouzu Speak, Rodken and jocky. No additional reason was established for Piiman, Beef Atlas, Nichipe, Lung AQI, ImmerseAI or Post0 from the material checked. Match renames by Apple ID where possible.

For each new case log the app, date, version, guideline, symptom, evidence, fix and retest. Track a correction separately from Apple acceptance. Record inaccessible cases as unknown.
