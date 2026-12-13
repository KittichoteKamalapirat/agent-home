---
name: app-store-submission
description: "Prepare or audit an iOS App Store Connect submission, check screenshots and metadata against previous Apple rejections, verify reviewer access and subscription readiness, or fix a rejection and prepare a resubmission."
---

# App Store submission

Identify the app by Apple ID and bundle ID. Match the platform, version, build, locales and target devices to the intended release. Read the latest messages for this submission in App Review, including attachments. Check the current [App Review Guidelines](https://developer.apple.com/app-store/review/guidelines/) and [screenshot specifications](https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications/). Record the date checked. Distinguish confirmed rejections from possible risks.

## Review the release as a first-time user

Read the [portfolio review history](references/review-history.md) and run the relevant regression checks. If apple-appstore-reviewer is available, use it for a read-only code audit. The steps here also work independently.

1. Identify the core user action, sign-in boundaries, paid features and external services. Trace a clean install through the first successful action, including empty, offline, denied-permission, cancellation and purchase-restore states.
2. Inspect the release target, Info.plist usage strings, entitlements, privacy manifest, third-party SDK data flows, sign-in, deletion, paywall and existing store metadata. Compare each claim to actual behavior. Inspect the build before changing code.
3. For each finding record severity, evidence (file and line or screen), reproduction, guideline, fix and retest. Separate submission blockers from uncertain risks and optional polish. Avoid guessing clause numbers or promising approval.
4. After authorized fixes, retest the same path and prepare reviewer steps for hard-to-find features. Never send a reply or submit as part of a read-only audit.

## Prior rejection to catch every time

**Coach Andy (Hitori Tennis), December 2026, Guideline 2.3.7 — Accurate Metadata.** Apple identified screenshot pricing language and explicitly counted references to free or discounted services as prices.

1. Check the app name, subtitle, screenshot headlines, in-device text, badges, previews and poster frames. Scan every locale for pricing claims such as “free”, “free trial”, “no cost”, discounts, amounts and currency symbols. Review context manually so words like “freeze” do not trigger false positives.
2. Replace the offer with the actual action. Change “Analyze your serve for free” to “Check your serve in slow motion” only if the build supports that action. For a paywall visible in a screenshot, capture a real feature screen. Keep required purchase disclosures in the app and identify paid functionality in the description.
3. Regenerate every affected device size and translation. Inspect the final images visually or with OCR plus visual review. After authorized upload, check the processed assets in App Store Connect for stale copies. Keep a record of affected slots, changes and verification. Do not mark the rejection resolved by Apple until confirmed.

## Before submission

- Compare the installed name to localized listings. Check third-party references and rights. Trace any AI processing and verify disclosures and consent before personal data leaves the device.
- Prepare evidence for a first review. If requested, show the complete flow from launch on a physical device and describe external services, regions and purchases. Test with the exact subscription state Apple asks for, including expired access.

- Match every feature claim to the release build and production service. Reconcile limits, supported accounts and subscription benefits across the listing, website and paywall. Use fictional accounts and cleared media. Confirm the UI works at each supported size, including iPad when targeted.
- Check the privacy policy and support links, privacy declarations, age rating, content rights, export compliance and territory requirements. Leave unanswered declarations visible when evidence is missing.
- Test review access from a clean install. Provide a working demo account or full demo mode for account-based features. For publishing apps, give reviewers a safe destination or a way to exercise the flow without public posting. Include steps to find subscriptions and restore purchases. Never commit phone numbers, credentials or tokens to the repository.
- Check contact details including the international phone prefix. Save the draft and reopen it or read it back via the API. Verify each section independently. A saved description does not prove the reviewer form saved.
- Confirm the exact build, subscription products, group localizations, review assets, purchase and restore behavior, and applicable first-submission attachments. Check the release setting. Keep draft edits, asset upload, review submission and release separate and within the user's authorization.

## Report and follow up

Report saved and verified fields, exported versus uploaded assets, blockers, and the next action for each. For a rejection, map each Apple finding to a fix and a repeatable verification step. Draft a concise reply naming the corrected version or assets. Add new confirmed cases here with app, month, guideline, observed cause, correction and regression check. Exclude private reviewer and account data.
