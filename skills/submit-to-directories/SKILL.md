---
name: submit-to-directories
description: Submit a product to free startup, SaaS and AI tool directories. Use for a new product launch, directory listings or backlinks, or when asked which directories Claude can submit to alone.
---

# Submit a product to directories

"The owner" below is the person whose product it is.

Built from submitting Post0 (114 sites) and Piiman (80 sites) in December 2026.

## Where things are

- Tracker, the source of truth: https://claude.ai/artifact/EDc897q3hwnW9rvAAucNiw . One row per site: sign-in, bot rules, free option, badge, domain rating, submit link, notes. Column L, "Who can do it", is the group used below ("Shane only" there means the owner). If the tracker and this skill differ, follow the tracker.
- Form filler: `/mnt/project-files/directory-questions/tools/` in the acorn project. Read its README.md first.
- Questions each site asks: `questions-by-site.csv` in `/mnt/project-files/directory-questions/`. All 593 sites opened are in `sites-checked.csv`.
- If the project folder is not available, work from the tracker and fill the forms directly.

## Rules

1. Free listings only. A queue is fine. Never press Pay, Buy or Promote. Some sites show the price only at the last step: stop there.
2. Read the site's terms and the text on the submit page before sending. If either refuses bots, AI agents or automated tools, leave the site for the owner.
3. Never solve or get around a captcha or human check, and never tick an "I'm not a robot" box. A check that passes by itself is fine.
4. The owner does passwords, typed codes, votes, comments and Google popups. Never vote or comment in the owner's name.
5. No second account to get around a one-launch limit.
6. True facts only. Leave revenue and funding empty. Turn off newsletters.
7. Approval to accept site terms was given for Post0 and Piiman only. Ask once for each new product, before the first submission.

## Step 1: ask the owner once

Ask for everything in one message, and find what you can on the website and in the App Store first:

- Product name, plain root URL with no UTM, business email on the product's own domain (some sites refuse Gmail).
- Free, freemium or paid, with exact prices. Month founded, city.
- Is it an AI tool, a work tool, open source? This decides which sites fit.
- Yes or no: accept terms on free sites for this product.
- Yes or no: put directory badges in the site footer. This opens 68 more sites.

## Step 2: make the listing kit

- Tagline up to 60 characters, short text up to 160, long text of 300 to 600 characters. Two or three known competitors, 3 to 5 tags, 3 features, 3 questions with answers.
- Logo 512x512 under 1 MB, one 1280x720 image, 2 or 3 real screenshots. Some sites refuse mockups.
- Check that sites do not pull an old logo from the website.

## Step 3: add the product to the tracker

Add a column for the product. Mark sites that do not fit as Skip: AI only, open source only, marketing only, or free plan needed. Then work through the groups in order.

### A. Claude: alone, from the cloud browser (71 sites)

No account. Use the form filler: dry run, read every field, then send.

Best rated: VaneTools, Viesearch, directree, CurlShip, AppRater, TechPluto, Startup Buffer, OpenSourceAlternative, Insidr.ai, InuIdea, RankmyAI, HostedSoftware, ReviewAI. Live at once: DevElif, CurlShip, directree, OpenUpvote, SuperPublic, Listed Startups, TechTools Launchpad, AISO Tools.

### B. Claude in Dia: alone, in the owner's browser (17 sites)

The human check passes by itself there. Dia must be open with Claude in Chrome connected.

Future Tools, AppLauncher.dev, LaunchFree, Freestuff.dev, ToolTrove, The Fresh Bake, AIToolFor, Marketer Tools, ToolFavor, The Tool Directory, Project Radar, Makeroo, WorkToolMap, MyTools Directory, Fewer Tools, Free AI Tools Box, FindAIKit.

### C. Sign-in: the owner signs in once, then Claude (15 sites)

Try Google sign-in in Dia first, because the owner is often signed in already. Open the ones that fail as tabs and ask once for all of them.

SaaSHub (business email only), AlternativeTo, PitchWall, PeerPush, Peerlist, Uneed, TinyLaunch, Launch Llama, Dodo Index, Better Launch, LaunchesYou, YourFirstApp, Foundr, Stellar Launch, Versily.

### D. Google popup: the owner clicks the popup, then Claude (3 sites)

Indie Hackers, AINave, SaaSaur. Fazier in group G has a popup too.

### E. Code: Claude fills the form, the owner types the code or answer (11 sites)

Launching Next and Ignlab (math question), Submit.biz, 9sites and SoMuch (picture code), Business-Software.com and Good Design Tools (tick box), AI BirdView, IlirHunt, LaunchKiwi and Master AI Finder (code by email).

For picture codes, open one tab per site at a time. A second tab can make the first code fail.

### F. Vote: the owner votes or comments first, then Claude (6 sites)

- StartupBase: 3 upvotes and 1 comment. One free launch at a time.
- Smol Launch: 5 votes in one week.
- IndieNeed: upvote 2 products, both on the same day.
- Idea Kiln: support 3 launches after the draft exists, on the draft's Support tab.
- FridayHunt: open 5 products and upvote 3. Shipboard: 5 upvotes.

### G. Badge: needs a badge or link on our site (68 sites)

Only the badges the owner chose. Put them live first, then submit. Best value: Twelve Tools (live at once, no account), Launchtory (needs a password account), Startup Fame, Fazier (also 3 comments). Startup Fame, Fazier and KittyLaunch refuse a domain rating of 0, so a brand new site waits.

Others that want one: Good AI Tools, OpenHunts, Startup Fast, DeepLaunch, Altern, Gets Tools, That App Show and 61 sites with the same form.

### H. Password account: the owner makes the account, then Claude (6 sites)

BufferApps, SideProjects.net, The Hack Stack, DailyPings, ComingUp, LookAITools.

### I. Owner only: the site refuses AI or automated help (20 sites)

Do not fill or send these. Give the owner the link and the text to copy.

FinancesOnline, SoftwareSuggest, SaaSGrow, AI Tools Directory (deletes AI-written text), TopAITools, BuildVoyage, DailyLaunch, Tool Atlas, InnovaAI, AINavbar, AITools-Directory, AI WiseRank, AgenticEra, AI SaaS Radar, Uno Directory, IndieAscent, Website Launches, ClapStorm, Tulimoa, Website Rating.

### J. Full, retry: free places open at set times (Bangkok time)

SaasHunt every day 15:00. Launch01 and TinyHunt Monday 15:00. HUNT0 about Monday 07:00. Shipstry once a month. Set a reminder for each.

Skip the rows marked Paid or Skip. Look at "Check first" rows last.

## Step 4: confirm emails

Search Gmail for each site's own address, not all mail. Open the confirm links. The Gmail connector does not show spam, so ask the owner to look there for missing mails. Save edit links in `edit-links.md` in the project folder.

## Step 5: report

- Update the tracker after each group: Live, In queue, Scheduled with the date, Needs the owner, By hand only, or Skip with the reason. Change column L when a site's rules have changed.
- Count only sites that confirmed they got it.
- Put everything the owner must do in one short list, with links, and open those tabs in Dia. Close your own tabs.
- Say clearly if something was sent wrongly.

## Browser tips

- React forms ignore a plain `value =`. Set it with the native setter, then send input and change events.
- Dia has no file upload tool. Fetch the image in the page, make a File, put it in a DataTransfer and set the file input. App Store images on is1-ssl.mzstatic.com allow this.
- Work in one tab per batch. Never touch tabs the owner opened.
- Leave hidden fields and odd ones such as "company" or "fax" empty. They are bot traps.