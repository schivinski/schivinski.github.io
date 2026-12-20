# Marketing in 3: how an issue is made

The series was renamed from "Marketing Watch" to **Marketing in 3** (Bruno's choice: catchy, easy to
remember, extends to merch and products; the "3" is not explained on the site). URLs stay under `/watch/` so links and
the RSS feed (`/watch/index.xml`, subscribe page `/watch/subscribe.html`) keep working.

One issue per call, in the order of `watch/PLAN_2026.md` (Project doc `claude/marketing-watch-2026-plan.md`).
Issue 1 (`watch/issues/2026-01-12-generative-ai-ad-images.yml`) is the template: copy its structure and tone.

## Steps
1. **Read the lead paper in full** (Bruno sends the PDF; otherwise the open-access version). Abstract-only is not enough
   for "how to apply" and "what to expect". Note every number with its study.
2. **Get the two "also new" items**: abstracts from Crossref or Semantic Scholar
   (`https://api.semanticscholar.org/graph/v1/paper/DOI:<doi>?fields=title,abstract,authors`). 3–4 sentences each,
   own words, ending with what a practitioner should do with it.
3. **Write the data file** `watch/issues/<week_of>-<slug>.yml` (fields as in issue 1):
   - `title`: the question a marketer would type into Google or ask an AI, plus the source ("What a Journal of Marketing study found").
     **Easy to read and worth the click** (Bruno, 25 November 2026): one short question in everyday words (aim for 12 words or
     fewer before the source), no terms from the paper's own title that a practitioner would not use ("upward counterfactual
     thinking", "brand publics"), and the reader can tell what they will learn. Keep the source tail short ("What a Journal of
     Marketing study found"); sample sizes and counts go in the description and short answer, not the title. Aim for 18 words
     in total. Attractive means clear and relevant, never a catchy contrast or idiom (see watch/STYLE_LOG.md). If no title of
     this kind can be written for a planned paper, swap the paper (next section).
   - `description`: 140–160 characters, with the headline number.
   - `short_answer`: 50–80 words that answer the title directly (this is what search and AI engines quote).
   - `paper.evidence`: level (1 one study, 2 several studies, 3 meta-analysis, empty for conceptual, theoretical or editorial papers), number of studies and a
     one-line basis, counted from the paper's methods (see "Evidence level in the short answer" below).
   - `takeaways`: 4 bullets, each with a number.
   - `sections`: what they did (with a facts box), what they found, field evidence, the key practical insight; 1–3 charts.
   - `how_to`: exactly 6 concrete steps, ordered for the "Ready. Set. Market." block (kicker: Marketing in 3 steps): 1–2 **Ready** (decide and
     prepare: where it fits, what to choose or check), 3–4 **Set** (build it: the execution), 5–6 **Market** (launch and
     measure: roll out, test, monitor). The builder groups them in pairs, shown as bullets (no numbers).
     **These six are the implementation, not a recap** (Bruno, 13 October 2026). The rest of the page explains the study; this
     block has to work on its own for a reader who skipped straight to it and wants to act today. So:
     - Write every step as an instruction to the reader, in the imperative: "Draft three versions…", "Send it within 48 hours…".
     - **Plain English, as plain as it can be made** (Bruno, 14 October 2026): short sentences, everyday words, one
       instruction per sentence. Give a number the reader can count (three or four elements, seven days, 100 people) and,
       where possible, a test they can run for themselves ("shrink it on screen until it is the size of a stamp"). Someone
       who skipped the whole article should be able to follow all six without rereading a line. Issue 22 is the model.
     - No references back to the paper: no "in this study", "the authors found", "the researchers point to", no sample sizes,
       no statistics, no citing the brands the paper used as examples. The evidence lives in the sections above.
     - Each step names the thing to do, where it happens and, where it matters, how much or how often. Prefer a number the
       reader can act on (how many versions, how many hours, which channel) over a number from the results table.
     - A reader should be able to run all six without having read a word of the rest of the page.
     * `expect`: realistic outcomes, costs and caveats. `limits`: when it fails.
   - `faq`: 4–5 questions people actually ask; answers stand alone and include the evidence.
   - `keywords`: 8–12 search phrases. `topics`: 2–3 categories (AI, Advertising, Social media, UGC, Influencers,
     Personalization, Privacy, Retail, Service, Search, Creative, Research methods).
     Topics are the clickable labels on the issue: each opens `watch/topics/<topic>.html`, the page listing every
     issue on that topic, and drives the "Keep reading" picks and the topic bar on the Marketing in 3 page. Reuse the
     existing topic names exactly; a new name creates a new topic page (add its title and description to
     `TOPIC_INFO` in `scripts/build_watch.py`).
4. **Pick the picture**: a striking, high-quality photograph of the paper's subject (issue 1: a car), not an illustration.
   It must stop the scroll: bold colour, strong light, close crop and a clear focal point, editorial or advertising quality
   (Bruno: "sexy looking photos that entice the viewer"). Avoid bland stock scenes and generic office shots.
   **Ask Bruno for a generated image whenever the shot would be better made than found** (Bruno, 13 October 2026): write
   him a prompt and he renders it in Gemini (Nano Banana). Always ask when the subject has to look like an advertising
   model, when a real identifiable face would sit under a headline that makes a claim about that person, or when nothing
   on Unsplash is good enough. A prompt specifies photographic style and camera, subject and styling, light and colour,
   mood and gaze, 16:9 horizontal with headroom for the 1600×900 and 1200×630 crops, and no text, logos or watermarks.
   A generated image is credited in the caption as made with AI, never passed off as a photograph.
   Otherwise source from Unsplash (free Unsplash Licence; avoid Unsplash+), prefer images without prominent logos, don't
   reuse an earlier issue's subject, credit the photographer in the caption. The Unsplash Licence covers the
   photographer's copyright, not the model's likeness, so avoid putting an identifiable real face next to a headline that
   makes a claim about that person. Save `watch/images/issue-NN-<slug>.jpg` (1600×900) and `-og.jpg` (1200×630).
   Then run `python scripts/make_watch_images.py` and commit the new files in `watch/images/web/`: these light WebP
   copies are what readers actually download (cards and hero), the JPEGs stay as share images and fallback.
   **People every two or three issues** (Bruno, 26 October 2026): at least one hero in every run of three issues must show
   people, so the series does not drift into abstract objects and keeps a personal connection with readers. Before picking
   a hero, look at the last two issues; if neither shows people, this one must. Prefer a Gemini image from Bruno (send him
   the prompt early); if none arrives in time, use a free Unsplash photo of people whose faces are not tied to a claim in
   the headline, and say so in the report.
5. **Build and check**: `python scripts/build_paper_pages.py && python scripts/build_watch.py && quarto render`.
   Look at desktop and 390 px mobile (no horizontal scroll), confirm the JSON-LD parses.
6. **Publish**: commit, push, dispatch the publish workflow.

## Writing rules
- Plain English for practitioners; no jargon without a gloss. Short paragraphs.
- Every number traceable to the paper (study number in the chart source line). Never invent effect sizes.
- Say what was *not* shown (limits, small tests, one category).
- Our words only: no reproduced abstracts, figures or ad images from the paper. Charts are redrawn from reported numbers.
- Dates: `week_of` is the issue's only date. It is shown as "Week of …", orders the archive and is used everywhere
  else (JSON-LD, Open Graph, RSS, sitemap via `scripts/fix_watch_dates.py`). Never add or show any other publication
  or build date on the site (Bruno's standing rule: the series reads as if it has run weekly all along).

## What makes the pages findable
Question-style title and H2s, answer-first summary, FAQ block, descriptive image alt text, BlogPosting + FAQPage +
BreadcrumbList JSON-LD with the paper as `about`/`citation` (DOI), author entity with ORCID/Scholar/LinkedIn,
canonical URL, Open Graph/Twitter large image, RSS, sitemap, and an llms.txt entry. All generated by `scripts/build_watch.py`.

## Pre-prints

If the issue is written from an accepted manuscript or pre-print, add `source_basis:` to the issue YAML (e.g. "the authors' accepted manuscript (pre-print) of the article, so wording and figures may differ slightly in the final typeset version"). It replaces "the published article" in the Source note. Still take volume, issue, pages and licence from Crossref. First used in issue 10.

## Charts

- `scripts/build_watch.py` sizes the label column from the longest bar label (about 7px per character) and widens the
  whole viewBox to match, so long labels no longer clip at the left edge. Fixed 15 October 2026 after Bruno spotted it
  on issue 26; 14 charts going back to issue 1 had been quietly cut off and were repaired by the same rebuild.
- Even so, keep bar labels short. Anything past about 35 characters shrinks the bars on screen, because the SVG scales
  to the card width. Put the detail in the chart title or the source line instead of the label.
- The value label only shows a unit when `unit` is `%`. For any other unit, put it in the chart title.

## Evidence level in the short answer (Bruno, 31 October 2026)
- Every issue carries `paper.evidence` (all issues retrofitted 31 Oct 2026, every new issue from now on). The builder shows a
  small "Evidence level" column inside "The short answer" card with the issue's level lit (amber stars, bold label) and the
  other two greyed out; on a phone it drops below the answer behind a thin rule.
  ```yaml
  evidence:
    level: 2          # 1, 2 or 3; leave empty for a conceptual, theoretical or editorial paper (no column is shown)
    studies: 4        # number of studies or datasets reported
    basis: "Four online experiments and one field study"   # one short line for Bruno's check; not shown on the page
  ```
- Level 1, One study: the paper reports a single study or a single dataset (one survey, one experiment, one field test,
  one archival dataset, one qualitative study). A field setting does not raise the level. Several data sources analysed
  together as one study still count as one.
- Level 2, Several studies: two or more distinct studies (Study 1, 2, 3...; lab plus field; separate datasets analysed as
  separate studies; a quantitative study plus a separate qualitative study). Studies reported only in a web appendix are
  mentioned in `basis`. Pilots are pretests, not studies (Bruno, 31 Oct 2026): never count a pilot or pretest.
- Level 3, Meta-analysis: a quantitative synthesis pooling many studies. A narrative or systematic review without pooled
  effects is not level 3.
- Count the studies as the paper reports them, from its methods, not from the abstract (Bruno, 31 Oct 2026: "if the
  papers report 2 studies, whether simulation or not, we cannot downgrade what the authors said and peer-reviewers
  endorsed"). A simulation study, a case study or a qualitative study that the paper presents as a study counts. Methods
  papers are rated like any other paper. In case of doubt, go back to the paper and check again.
- When the authors call their work one study, it is level 1 even if it combines several data sources, such as a
  netnography plus interviews analysed together (Bruno, 12 Nov 2026, on issue 47: "keep as 1 if they name it as 1").
- No level for theoretical, conceptual, editorial and similar papers with no data of their own (also commentaries and
  reviews that are not meta-analyses): leave `level` empty and start `basis` with "No level: ...". The builder then shows no
  column.
- Bruno's own papers follow the same rules.
- The label describes the evidence base, not the quality of the paper. Never write "weak", "early" or similar about a paper
  or its authors.

## Paper PDFs are kept in a private GitHub repo (Bruno, 31 October 2026)
- Every paper PDF Bruno sends (issue papers, queued papers, his own papers for paper pages) is stored in the private repo
  **schivinski/m3-papers**, so every run, including fresh cloud runs without the local files, can read the full paper.
- The site repo (schivinski/schivinski.github.io) is public: never commit subscription PDFs to it. Only open-access
  re-typeset manuscripts go in `papers/manuscripts/`, as before.
- On receipt: save the PDF to `/home/claude/m3-queue/` with a `.txt` copy (`pdftotext -layout`), then copy it into the
  m3-papers clone as `issues/issue-NN-<firstauthor>-<year>-<journal>.pdf` (or `papers/<author>-<year>-<journal>-<topic>.pdf`
  for paper pages), add its row to `INDEX.md`, commit and push the same day. Keep the `.txt` backup in the Project docs
  (`claude/m3-queue/`) as a fallback.
- In a run: if the local PDF is missing, `git clone https://github.com/schivinski/m3-papers` (read access is attached to the
  session) and read the paper from `issues/`.

## In-text citations are author and year only (Bruno, 29 October 2026)
- Write in-text references as they appear in papers: "(Author, Year)", "(Author & Author, Year)" or "(Author et al., Year)".
  NEVER add the journal name inside the brackets (it had crept into the FAQ citations of issues 14 to 53; all removed on
  29 October 2026). The journal is already named in the title block, the paper details and the Source reference.
- Issue 43 no longer carries the "I'm Bruno Schivinski, and I ran the study at ..." introduction (removed 29 October 2026:
  "we are assuming that people know me"). Bruno confirmed (29 Oct 2026) that the shorter disclosure lines in drafts 52 and 53 go too: no "A note first: this paper is mine" line, only the authors named with their universities.

## Authors' names link to ORCID; external links open in a new tab (Bruno, 18 October 2026)
- **No new byline or author section** (Bruno: the issue does not grow). The text stays as before: authors named where
  the prose, the FAQ citation and the Source already name them; universities mentioned in the prose as in earlier issues.
- Add `researchers:` under `paper:`, one entry per author in byline order: `name` as printed in the paper,
  `affiliation` as printed in its affiliation footnote, `orcid` as the bare iD. Draft it with
  `python scripts/paper_authors.py <doi>`, then check every line against the PDF; the paper wins (for issue 40 OpenAlex
  held a different iD for one author than the one the paper prints). Leave `orcid: ""` when none is listed.
- The builder then links, to the author's ORCID: the first mention of each full name in the short answer, sections or
  FAQ; the surnames inside the study's own citation, e.g. "(Bravin, Clegg & Berger, 2026, Journal of Marketing)"; and
  each name in the Source reference. Links get a thin green underline. The JSON-LD lists each author as a `Person` with
  `affiliation`, `sameAs` and an ORCID `identifier`, which is what lets a search on an author's name surface the issue.
- **Revised 19 October 2026 (Bruno), from issue 42 onwards.** (1) The first section opens by naming the authors with their
  universities, in the style of issue 22: "Jiaming Fang, Qiqi Zheng, Miyan Liao, Lintong Han and Lu Liu, working across three
  Chinese universities, set out to ...". Write each name exactly as in `researchers:`; the builder links the first mention of
  each full name to ORCID. Do not write "the Groningen team"-style openers without the names. (2) Citations are plain: the FAQ
  citation "(Boluki, Shehu & Bijmolt, 2026)" and the Source reference carry no author links, only the DOI link.
  The builder now does this for every issue except 41, which stays as published (issues 1-40 were switched at no cost by the
  rebuild; their prose openers were not rewritten).
- **Every external link opens in a new tab.** `scripts/external_links.py` (post-render) adds `target="_blank"` and
  `rel="noopener"` to any link that leaves schivinski.com, site-wide.
- Trialled on issue 40, then approved. On 18 October 2026 Bruno asked for the same author data on issues 1-39. It was
  filled from the publisher (Crossref) and ORCID registries, not from the PDFs: an ORCID is kept only when Crossref lists
  it for that author, or when OpenAlex lists it and that ORCID record carries the paper's DOI; otherwise no link. Where a
  registry gave no affiliation the field is empty. If Bruno spots a wrong affiliation or iD on an old issue, fix the
  `researchers:` block in its YAML.
- **From issue 41, the `description` starts with the first author** ("Boluki et al. find that ..."), still 140-160
  characters. It feeds the search snippet, the share preview and the structured data, so a search that pairs an author's
  name with a topic can match, and it adds nothing to the length of the page itself.

## Freshness rules (Bruno, standing)
- **No repeats inside an issue.** Give each fact one home. Plan a quick "fact ledger" before writing: the short answer,
  each takeaway, each section, the FAQ and "what to expect" should each carry different numbers or a new angle. If a
  point must come back (e.g. in the FAQ for search), say it in different words and only when it is needed.
- **No dashes in the prose** (Bruno, 13 October 2026): do not use em dashes or en dashes as punctuation inside a
  sentence, and do not set an aside between dashes. Rewrite with commas, or split into two sentences. Hyphens in
  compound words ("user-generated") and number ranges in tables and chart labels are unaffected.
- **Changes apply forward only** (Bruno, 13 October 2026): when a rule here changes, it governs the next issue and
  everything after it. Never go back and rework published issues to match, unless Bruno asks for a retrofit.
- **No copy-paste feel across issues.** Keep the structure, but vary the sentences. Before publishing, compare the new
  issue with earlier ones (5-word phrase overlap) and rewrite any shared wording. Avoid stock lines such as "My reading,
  not tested in the paper, is that"; flag our own extrapolation in fresh words each time.
- **Plain, conversational English.** Short sentences, everyday words, the occasional direct "you".
- Also-new blurbs should end in a fresh line, not the same "Do X" formula every week.

## Choosing papers from analytics (Bruno, 24 October 2026; from the 2 November monthly run)
- Before picking each month's batch, pull the last 90 days from GA4 (property 560083062, schivinski.com, via the Supermetrics
  connector) and GoatCounter as a cross-check: views, engaged time, scroll, returning readers per issue and topic; traffic
  sources (organic search, LinkedIn, direct, referrals) and countries; search terms; and AI referrals (ChatGPT and other
  assistants, already tracked).
- Of each 4 papers: 2 **trend** papers on the topics that are performing best, and 2 **test** papers on adjacent topics that
  could open a new readership while staying close to the active topics.
- Score last month's test issues against the trend issues over their first 14 days. A test topic that holds up becomes a trend topic.
- Write a brief one-page report (trends, test results, reasons for each paper), send it to Bruno in the chat and save it to
  the project docs (claude/m3-reports/YYYY-MM.md), then book the calendar slot as before.
- From January 2027 the series goes to two issues a week (Monday and Thursday). Batch size, date labels and how Bruno's own
  papers fit are to be settled with him then.

## Swapping planned issues for readership (Bruno, 25 November 2026)
Bruno: "we do the swaps for issues that are more likely not to attract readership" and "we swap if the proposed title of the
issue is not easy to read and attractive to receive a click".
- Before each monthly batch is booked, and when reviewing upcoming slots, test every planned paper twice. (1) Readership: does
  its topic sit with the topics that draw readers in the latest issue-level data (reading time first, then views and search
  impressions; ignore one-day bot bursts with no reading time)? (2) Title: can it carry a headline that passes the rule above?
  Swap the paper if it fails either test. Bruno's own papers are not swapped; tighten their titles instead.
- Write a "Working headline (click test)" line on every planned slot, so the issue run starts from a title that already passes.
- Moved-out papers go back to the reserve with the reason. A PDF already received stays in m3-papers for a later slot.
- Issue-level data: run the Issue analytics workflow (GitHub Actions, manual run; it emails a snapshot to Bruno's Gmail and
  prints only row counts). The November review is project doc claude/m3-reports/2026-11-traffic-review.md.

## Titles and photos are agreed with Bruno once a month (Bruno, 25 November 2026)
Bruno: "every time i upload the issues - once a month, we agree on the titles for the monthly issues and on the photos to
be used. we start from this round". First round: issues 51 to 62 (December 2026).
- When Bruno sends the month's PDFs, prepare one sign-off sheet for every issue of the batch that is not live yet: issue
  number and date, paper, the proposed title (it must pass "Easy to read and worth the click") and the proposed hero photo
  with one alternative, photographer, and whether it shows people (the people rule still applies across the batch). Send
  it to Bruno as a page he can look through, and wait for his answer before the first issue of the batch runs.
- Once he agrees (or changes something), write on each slot in watch/PLAN_2026.md an **"Agreed title"** line and an
  **"Agreed hero"** line (Unsplash page, photographer, the image files). Download the agreed photo, crop it to
  `watch/images/issue-NN-<slug>.jpg` (1600x900) and `-og.jpg` (1200x630), check the crops, and commit them ahead of the run.
- **Issue runs use the agreed title and the agreed hero exactly as written in the slot.** They do not pick another photo
  or reword the title. Only the dek, description and the rest of the page are written at run time. If the agreed photo
  cannot be used (taken down, or the files are missing and the page cannot be reached), the run uses the alternative from
  the sign-off sheet and says so in its report; it never picks a new one unasked.
- Bruno's own papers drafted in advance (such as 52 and 53) are on the sheet too, with the title and hero already in the
  draft, so he sees the whole month in one place.

## Bruno's own papers, older work (Bruno, 26 October 2026)
- When an issue covers one of Bruno's own papers that is not new, it keeps the template but is written in his first person,
  with no disclosure line in the opening (Bruno, 29 Oct 2026; the authors are still named with universities), and adds one personal, reflective section on
  what the findings mean today (first used in issue 43: "Why I think this matters more in the age of AI"). Keep opinions
  clearly his view, not findings, and never invent anecdotes or facts about his life.
- The "Ready. Set. Market." steps follow the paper's published pathways (for issue 43, the branches of the decision tree).
- The paper also gets its paper page (PAPER_PAGES.md), and the issue links to it through `related_pages`.

## Twice weekly: Monday and Thursday (Bruno, 27 October 2026)
- From issue 43 (Thursday 29 October 2026, started that day on Bruno's instruction) a new issue comes out every Monday and Thursday at 08:00 Sydney time.
- `week_of` now holds the issue's own date (a Monday or a Thursday). Readers see the day, e.g. "Thursday 29 October 2026"
  (`dateline()` in scripts/build_watch.py); issues 1 to 42 keep "Week of ...". The email kicker uses the same line.
- Site copy says "New issues every Monday and Thursday" (home page, Marketing in 3 page, coffee prompts, email form,
  share cards, llms.txt).
- Monthly batches are eight papers (four trend, four test), chosen from analytics as above.

## Research focus: digital marketing only (Bruno, 27 October 2026)
- Bruno no longer works on games or gamification; his research path is digital marketing. Issue 47 (in-game advertising,
  16 November 2026) is the last gaming issue.
- From the next batch, do not pick gaming, esports or gamification papers, even when analytics show traffic to his gaming
  pages (for example the Gaming Disorder Test), unless the paper clearly sits in his digital marketing thread (for example
  social media brand engagement or digital advertising that happens to use a game setting). Use test slots for other
  digital marketing audiences instead.

## Author emails: never for Bruno's own papers (Bruno, 28 October 2026)
- The author thank-you email (project doc `claude/mkt3-author-thankyou-template.md`) and any request for a copy of the
  paper (the "Automated emails" chat) are **never sent automatically when the featured paper is Bruno's own or
  co-authored by him**, whatever the author position. This covers every author on such a paper, not only Bruno.
- For every other paper (no Bruno authorship) the thank-you email goes out as normal after the issue is verified live.
- How to tell: check the paper's author list for "Schivinski". If he is an author, skip the email step, write
  "no email (Bruno's own paper)" in the Thank-you column of `claude/mkt3-author-log.md`, and say so in the run report.
- Every publish-run prompt that carries the AUTHOR THANK-YOU step must also carry this exception.
- Issue 43 (29 October 2026) is a deliberate one-off: its scheduled run sends the template as a test to Bruno's own
  work address only, set up on his instruction of 27 October 2026, before this rule. No co-authors are emailed.
- First issue under the rule: issue 52 (Thursday 3 December 2026, Leite, Pontes & Schivinski, JTTM), preloaded as a draft.

## Author thank-you email design (Bruno, 29 October 2026)
- The author thank-you matches the subscriber email: HTML in the same design, built with `python newsletter/author_email.py --date YYYY-MM-DD
  --salutation "Professor Surname" --cc "<co-author addresses>"` (or `--cc none`; `--date` is the issue's own date; the wording stays as in project doc
  claude/mkt3-author-thankyou-template.md). It is sent from hello@marketingin3.com by the sender task only, through the site's
  mail service (14 Dec 2026: "Author emails go through a queue and the site's mail service"). The To and Cc counts are checked before sending.

## Author comments and headshots (Bruno, 25 November 2026)
Each featured paper's authors are invited to add a sentence or two for readers and, if they like, a headshot. The
comment shows as "From the author" (or "From the authors") under the short answer, on the page and in the subscriber
email. The aim is that authors become contributors and share the issue on LinkedIn. Never for Bruno's own or
co-authored papers (no email of any kind, see above).

Two scheduled tasks run it (Bruno, 25 Nov 2026: "send them automatically on Monday" and "run once a day a search in my
email to see if emails were received from authors ... ensure to check everything to avoid problems"):
- **"Marketing in 3: author comment invitations"**, every Monday at 10:13 Sydney: sends the invitations automatically.
- **"Marketing in 3: author replies (comments and headshots)"**, every day at 06:41 Sydney: finds replies, checks them
  and adds them to the right issue.

- **Invitation.** HTML email in the Marketing in 3 design, built by `newsletter/author_invite.py --issue N --title ...
  --journal ... --date YYYY-MM-DD --salutation "Professor X" --cc "<co-author addresses or none>"`. Do not reword it:
  the wording was calibrated by Bruno on 25 Nov 2026 (project doc claude/mkt3-author-invite-template.md). It asks one
  question ("if a marketing manager could change one thing because of your study, what should it be?"), asks for a
  headshot if they are happy to send one, and gives a reply-by date three days before the issue. Recipients and
  greeting as for the thank-you: To the corresponding author, Cc co-authors whose institutional addresses were
  actually found; "and colleagues" when any co-author is copied.
- **Design, link and signature (Bruno, 25 Nov 2026, after the first mock).** "The link on the end of the email is
  actually looking weird. please add the link to mkt in 3 in the text ... add a nice template to it, so it looks
  professional ... for my signature, please add the PG signature". So: navy header bar with the red wordmark, amber
  rule, serif heading, footer; "Marketing in 3" is linked inside the first paragraph (no bare link at the end); signed
  with his Gdańsk Tech (PG) signature as in his Outlook (images assets/email/pg-signature-logo.png and
  pg-accreditations.png on schivinski.com). The PG email address is left out of the signature on purpose: replies must
  reach hello@marketingin3.com, and his work address is never published.
- **The question sits in the body text (Bruno, 25 Nov 2026, after the second mock).** No box and no "Just one question"
  label: "no need to format this in the orange rectangle. it distracts the reader. Keep all text in the format as the
  rest of the whole email. You may bold this question." So the question is its own paragraph in the body font, in
  bold. The signature shows the web address alone ("clean up that floating w").
- **Always Cc hello@schivinski.com (Bruno, 25 Nov 2026).** `author_invite.py` adds it to every invitation and live note
  (it is not a co-author, so it does not change the greeting). The full Cc list to type is in the `.cc.txt` file.
- **Which issues.** Each Monday run invites the authors of every planned issue dated 6 to 15 days after today's Sydney date (never the UTC date; fixed 13 Dec 2026 after issue 57 was skipped), plus any earlier unpublished issue not yet invited, that is firm
  (paper text in hand: PDF in m3-papers or an open-access version) and not yet invited (author log "Comment
  invitations", and Gmail Sent). So a Monday issue gets a week's notice at least, a Thursday issue ten days.
- **Sending (from 14 Dec 2026 done by the sender task only; the Monday run adds a queue row, see "Author emails go through a
  queue and the site's mail service").** The same route as the thank-you, From hello@marketingin3.com: built with
  `author_invite.py`, handed over with `author_send.py` (To the corresponding author, Cc from the `.cc.txt`, which
  includes hello@schivinski.com). If a check or the send fails, the row stays in the queue and the sender's next run
  tries again.
  One invitation per paper, no reminder.

### Checking a reply before anything is published (Bruno, 25 Nov 2026)
Wrong names, photos or comments on the wrong issue must never happen. Before a reply is used, every one of these must
hold; if any does not, use nothing, record why in the author log and tell Bruno in one line:
1. **Right issue.** The email is a reply in an invitation (or thank-you) thread for this paper, or clearly names this
   paper. Match it to exactly one issue number, date and DOI in watch/PLAN_2026.md and the author log.
2. **Right person.** The sender is one of this paper's authors: the address is one we wrote to, or the name in the
   signature matches an author printed in the paper. A colleague, assistant or co-author writing for someone else:
   attribute the comment only to the person who wrote it, and only if that person is an author.
3. **Right name.** Print the name exactly as in the paper (paper.researchers, or the PDF's first page): spelling,
   diacritics, middle initials, no title. Never take the name from the email display name alone.
4. **Right affiliation.** As the author signs it in the reply; otherwise as printed in the paper. If the two differ,
   use the signature and note it in the log.
5. **Right words, and they read on their own.** The comment is the author's own text from that email. Leave out the
   greeting, sign-off, signature and any quoted earlier message. Cut any opening words that answer the invitation rather
   than speak to readers ("In response to your question about marketing managers,", "To answer your question,",
   "Happy to help!", "Here is my sentence:") and capitalise the first remaining word (Bruno, 8 Dec 2026: "of course
   you need to cut"; first case: issue 55).
   - **Then read what is left as a reader would, someone who has seen neither the email nor our invitation** (Bruno,
     8 Dec 2026: "update this rule, to avoid such problems"). In issue 55 the cut left "One thing they could change...",
     and "they" pointed to words that were no longer there.
   - **If a word points to something that was cut or was only in our invitation** ("they", "them", "this", "it",
     "these", "your question", "as you asked"), replace it with the plain noun it stood for and change nothing else:
     "One thing they could change" became "One thing marketing managers could change".
   - **Allowed changes, and no others:** the cuts above, that one-noun replacement, the capital letter, and an obvious
     typo. Never change the meaning, add or drop a claim, shorten for style, or apply our style rules to the author's
     words.
   - **If it still does not read on its own after that,** do not rewrite it. Use nothing yet, and ask Bruno in one line,
     giving the author's wording and the smallest change you would make.
   - **Record every change:** a comment line above `text:` in the staging file (or the issue file) saying what was cut or
     replaced, and the author's original wording in the author log row.
   - This check replaces "exactly as written" wherever a run prompt or an older note says it.
   - Well past 80 words: reply asking which sentence or two to use, and wait. Promotional, off topic or about another
     paper: ask Bruno.
6. **Right photo.** Only an image attached to that same author's email, sent for this purpose (never one from a
   university page, a social profile or the web). Look at it: one person, a face, not a logo or a group. Several
   images or anything unclear: ask the author, do not pick one. Run `python scripts/author_photo.py FILE
   YYYY-MM-DD-<surname>` (issue date and the author's surname; square crop, 400 px, metadata removed), look at the
   result, re-run with a smaller TOP if the head is cut. One photo per comment; never reuse a photo across authors or
   issues. No photo sent: the comment shows without one.
7. **No duplicates.** The comment is not already on the issue (or staged), and the issue carries at most two comments.

### Accepted replies run end to end without Bruno (Bruno, 2 Dec 2026)
"if someone replies and send a headshot - automatically it will have their comment, the email confirming and all
that". When a reply passes all seven checks, nothing waits for Bruno: the comment and headshot go into the issue
(staged, then added by the issue run; or added straight to a live issue), and the author gets the confirming email
without asking him first. That email is the publication-day thank-you, which opens with "Your comment is in the issue,
next to your name", or the "Your comment is now live" note when the issue was already live. Bruno is told afterwards,
in the run's report. Only a failed check, a question, a decline or anything unclear goes to him first.

### Where an accepted reply goes
- **Issue not live yet:** stage it in the private repo schivinski/m3-papers under `authors/`: the processed photo as
  `authors/YYYY-MM-DD-<surname>.jpg` and the details in `authors/issue-NN.yml` (issue, date, DOI, name as printed,
  affiliation, the exact text, photo file, the email's date and message id, and "checks: passed"). The issue run uses
  staged comments first (copy the photo to watch/images/authors/ and add `author_comments` to the issue file), then
  looks in Gmail for anything newer and checks it the same way.
- **Issue already live:** add `author_comments` to the live issue file and the photo to watch/images/authors/, rebuild
  and publish (commit only those two files; never while a publish dispatch is running), open the live page and confirm
  the name, affiliation, words and photo, then queue the short note from `author_invite.py --live --slug ...` (a live-note row in
  claude/m3-email-queue.md; the sender task sends it the same way as the invitation: From hello@marketingin3.com, Cc from its `.cc.txt`; its
  links go to schivinski.com, www.linkedin.com and pg.edu.pl only)). The subscriber email is not sent
  again: the sender sends each issue number once.
- Issue file format: `author_comments: [{name, affiliation, text, photo}]` (`photo: authors/YYYY-MM-DD-<surname>.jpg`).
  ORCID comes from paper.researchers by name.
- An author's question, a request to see the issue first, or a decline is not a comment: record it and tell Bruno; do
  not answer it automatically.

- **Thank-you email.** `newsletter/author_email.py` adds a LinkedIn share block to every thank-you (a one-click LinkedIn
  share of a tracked link, and a suggested post that quotes the author's comment when there is one). The paste check
  therefore shows www.linkedin.com among the link hosts, next to schivinski.com.
- **Log and measurement.** Record the invitation date and every reply (comment, photo, staged or published, or why it
  was not used) in claude/mkt3-author-log.md, "Comment invitations". LinkedIn visits arrive tagged utm_source=linkedin,
  utm_campaign=author-issue-N (Issue analytics workflow). After a month, compare issues with and without a comment; keep
  the figures in project docs only. Never commit authors' email addresses or analytics figures to this public repo.

## Greeting when co-authors are copied (Bruno, 2 November 2026)
- Any author email (thank-you or paper request) that copies co-authors greets them too: "Dear Professor Yuan and colleagues,".
  Only when nobody is copied does it stay "Dear Professor Yuan,". The corresponding author is the one named.
- `newsletter/author_email.py` applies this from `--cc` (required), so the thank-you can no longer be built without saying who
  is copied. Hand-written emails (paper requests) follow the same rule.
- Issue 44 (Fang, Wu, Yuan & Zhang) went out with "Dear Professor Yuan," and three co-authors in Cc, which is what prompted
  the rule.

## Author emails go through a queue and the site's mail service (Bruno, 14 December 2026)
This replaces "Author email failed: retry every 3 hours until it is sent" (Bruno, 9 November 2026) and the Chrome
paste route (2 November 2026).
- **What changed.** Scheduled runs that work in the cloud can no longer reach Chrome on Bruno's computer, and they
  cannot create scheduled tasks. Issue 55 (14 Dec 2026) was published on time, but its thank-you was not sent and no
  retry could be booked. Bruno: "fix on your end ... so everything is automated", then "cant you automate that in case
  the computer is off? using your own website and your build in tools?"
- **The route.** Author emails (thank-you, comment invitation, "your comment is now live") are sent by the site's own
  mail service, Amazon SES, the one that sends each issue to subscribers: from "Bruno Schivinski
  <hello@marketingin3.com>", replies to the same address, in the agreed HTML design exactly as the build script wrote
  it, with a blind copy to hello@marketingin3.com so a copy reaches Bruno's mailbox (Gmail files it under Sent and
  Inbox). No Chrome, no Gmail connector, no computer. First used for issue 55's thank-you, 14 Dec 2026, 10:07 Sydney.
- **How a send is authorised.** Nobody holds a password or key. `python3 newsletter/author_send.py prepare` writes the
  exact request and lists its SHA-256 under a send key in `newsletter/outbox.json`; that file is committed and pushed;
  `python3 newsletter/author_send.py post` hands the request to the mail function (`/author` on the signup function,
  newsletter/lambda/handler.py). The function sends only a request whose fingerprint is listed on the main branch of
  this repository, and sends each key once, ever. The list holds fingerprints only: an address never goes into this
  repository, a commit message or a log.
- **The queue.** A run that plans or publishes never sends. It makes sure the email has a row in project doc
  `claude/m3-email-queue.md` (the doc's own rules say how). Thank-you rows are added ahead, when an issue is planned
  (status waiting), with `author_email.py --date <issue date>`: from 2027 the issue numbers restart each year, so the
  date names the issue. The issue run only checks or corrects its row.
- **The sender.** The scheduled task "Marketing in 3: send author emails (cloud)" runs at 08:43, 09:43, 12:43, 16:43
  and 21:43 Sydney, sends every row that is due (thank-yous once their issue is live) and records the result in the
  queue doc. A try that fails is picked up by its next run; after three failed tries the row is held and Bruno is told
  once. Nobody creates retry tasks, and Bruno is never asked to click, approve or finish anything.
- **Send keys.** `thankyou-<issue date>`, `invite-<issue date>`, `livenote-<issue date>-<surname>`. The same key on
  every retry, so nothing can go twice. A second copy on purpose needs Bruno's word and a new key (`...-b`).
- **Checks before a send.** The build script's printed greeting (right person; "and colleagues" only with a Cc), the
  dates in an invitation, an image in the HTML, links only to schivinski.com, www.linkedin.com and pg.edu.pl, and the
  To, Cc and Bcc counts that `prepare` prints.
- Still true: never an email about Bruno's own papers, one email per author and occasion, never reword an email.
  Never send through the Gmail connector (it sends from Bruno's personal address and strips the images).
- **Changing the mail function** needs the AWS console: `bash newsletter/aws/update-code.sh signup` in CloudShell
  uploads the code only, after checking what is running (see newsletter/README.md). That is the one step that needs
  Bruno's signed-in browser, and only when the function's code changes.
- A scheduled task that needs Bruno's computer must be created with that requirement and cannot be changed without
  his approval on that computer. Keep such tasks few; nothing in the author emails needs one any more.

## Missed issue runs: check and run them (Bruno, 16 November 2026)
- Most scheduled issue runs need Bruno's computer. When it is offline at 08:00 Sydney, the run is suspended
  (`device_absent`) and the issue does not go out. Issue 48 was missed this way on Monday 16 Nov 2026 (no internet) and
  was published late the same morning, after Bruno noticed.
- Rule: check whether each scheduled issue was actually triggered and published. On every issue day (Monday and
  Thursday) after 08:00 Sydney, and at the start of any Marketing in 3 session, fetch
  https://schivinski.com/watch/email/latest.json and compare `week_of` with today's date. If today's issue is missing and
  no publish run is under way (no recent commit for it, no queued or running publish.yml), run it straight away from its
  slot in watch/PLAN_2026.md and the original scheduled task's prompt, make sure its thank-you row is in the queue (the sender task sends it)
  and tell Bruno that it went out late. Do not wait for Bruno to notice.
- Every issue run first checks whether its issue is already live (latest.json, or `status: live` in the issue file on
  main). If it is, it does not publish again; it only completes missing steps such as the thank-you or the logs. This
  stops a suspended run from publishing a second copy when the computer comes back online.
- A cloud check that does not need Bruno's computer (Monday and Thursday, mid-morning Sydney) was proposed on 16 Nov
  2026; creating it needs Bruno's approval of the scheduled task.

## The 2025 tab: "2025 in research" (Bruno, 2 November 2026)
- A look back at digital marketing papers first published online in 2025, on its own tab at `/watch/2025/` (switch
  "Browse by year" above the topic bar on the Marketing in 3 page). Built in its own chat, separate from the live series.
- **Framing (Bruno's choice):** a look-back, not backdated issues. Each issue is dated by the day its paper was first
  published online and readers see "Paper published 6 January 2025" (`dateline()`); the kicker reads
  "Marketing in 3 · 2025 in research · No. 1 · ...". Metadata (JSON-LD datePublished, Open Graph, sitemap) carry the real
  day the page went live, from `published:`.
- **Plan:** 52 issues, roughly one paper per week of 2025, numbered 1 to 52 in order of the papers' dates.
  Open-access papers only (Creative Commons licence), read in full; Unsplash photos, people every two or three issues.
- **Fields:** `series: 2025`, `number: N` (never `no:`, which YAML reads as false), `week_of:` = the paper's first online
  date (Crossref `created`, checked against the publisher page, which wins), `published:` = go-live date. No `issue:` field:
  issue numbers, email sends (DynamoDB `sent#<issue>`), author emails and JSON-LD position belong to the live series only.
- **Paper date rule:** first published online in 2025. Some such papers sit in 2026 volumes (e.g. No. 2, Journal of
  Marketing 90(5)); their citation year is the volume year, as printed.
- **Kept out of** the RSS feed and the home page (listing `exclude: series: "2025"` in watch/index.qmd and index.qmd), so
  feed readers are not flooded with old papers. They do appear on topic pages, in "Keep reading" and in llms.txt.
- **Also new at the time:** two items per issue, abstract verified in Crossref, published before the lead paper's online
  date, never used before. Heading reads "Also new at the time".
- **No author emails** for 2025 issues; log them as "no email (2025 tab)" in claude/mkt3-author-log.md.
- Every other rule in this guide applies (writing, how_to, citations, authors, evidence level, overlap check, scope).
- **Order and page (Bruno, 2 Nov 2026):** the tab lists issues newest first, like the 2026 tab, with no intro paragraph above
  the year switch. Numbers still run in date order (No. 1 is the earliest paper), so an issue added for an earlier date
  shifts the numbers after it; renumber before publishing.
- **Bruno's own papers (Bruno, 2 Nov 2026):** he adds two of his own papers to the year, contextualised for the digital
  marketing theme and written in his first person with one reflective section (as in "Bruno's own papers" above). A paper
  first online earlier but printed in a 2025 journal issue is dated by that issue: `week_of:` = Crossref published-print,
  plus `dateline: "Journal issue published 2 January 2025"` (the builder shows it in place of "Paper published ...").
- **Images** for the tab are named by slug: `watch/images/2025-<slug>.jpg` and `-og.jpg`.
- **Plan:** watch/PLAN_2025.md lists every slot with its paper (DOI, date, status). Papers planned there are reserved for the
  2025 tab; the live series should not use them.
- **Held for one batch release (Bruno, 2 Nov 2026):** "hide what was already published. We will release the whole 2025
  in a single batch when ready." The hold is the year switch described in "Look-back tabs stay hidden until released"
  below (`RELEASED_LOOKBACK`), so 2025 issues keep `status: live`. Nos. 1 to 7 were live for a few hours on 2 Nov 2026
  and were taken down that day. Bruno reviews rendered previews (a throwaway copy of the repo built as on release day).
  On release day: set every 2025 issue's `published:` to the release date, renumber if any were added, add "2025" to
  `RELEASED_LOOKBACK`, then build, check and publish once.

## The 2024 tab: "2024 in research" (Bruno, 2 November 2026)
- Built in its own chat ("issues 2024") on exactly the rules of the 2025 tab above, with 2024 in place of 2025:
  `series: 2024`, `number: N`, `week_of:` = the paper's first-online date in 2024 (publisher page wins), `published:`
  = go-live date, kicker "Marketing in 3 · 2024 in research · No. N", images `watch/images/2024-<slug>.jpg` and
  `-og.jpg`, no author emails (author log: "no email (2024 tab)"), kept out of the RSS feed and the home page.
- 52 issues, open-access (Creative Commons) papers read in full, plus three of Bruno's own papers, written in his first
  person with one reflective section: Li, Alahmari & Schivinski (PLOS ONE, 23 Jan 2024); Langaro, Loureiro, Schivinski
  & Neves (Journal of Marketing Communications 30(3), dated by its journal issue of 2 April 2024); Schivinski, Mancuso &
  Brzozowska-Woś (Scientific Papers of Silesian University of Technology, Organization and Management Series 204,
  October 2024). Built straight through in batches of about eight (no review gate).
- **Plan:** watch/PLAN_2024.md lists every slot (DOI, date, status) and the also-new items reserved for each. Papers and
  also-new items planned there are reserved for the 2024 tab.
- **Papers Bruno sources (Bruno, 7 Nov 2026):** to bring more meta-analyses into the tab, papers do not need to be open
  access when Bruno supplies the PDF. They replace swapped-in slots, are read in full from his PDF, and carry
  `open_access: false` and `licence: ""`. The PDFs stay outside the public repo (see "Paper PDFs are kept in a private
  GitHub repo"). Replaced issues are removed and the tab renumbered by date.
- **Code (2 Nov 2026):** `scripts/build_watch.py` now takes a tuple of look-back years, `LOOKBACK_YEARS = ("2025", "2024")`.
  Each year gets its own tab at `watch/<year>/` (generated, git-ignored) and "Browse by year" shows 2026 · 2025 · 2024,
  listing a year only once it has issues. Previous/Next links stay inside each year. To open another year, add it to
  the tuple, to the listing `exclude: series: [...]` in watch/index.qmd and index.qmd (the array form; a list of
  separate filters does not work in Quarto), and to .gitignore.
- **One header for every year (Bruno, 2 Nov 2026):** the year tabs repeat the Marketing in 3 page's header word for word
  (title, subtitle, description, intro paragraph, subscribe and coffee lines), read from watch/index.qmd at build time,
  so switching year only swaps the list. This replaces "no intro paragraph" for both year tabs. The browser title,
  share cards and structured data stay year-specific ("Marketing in 3: 2024 in research").

## The 2023 tab: "2023 in research" (Bruno, 7 November 2026)
- Built in its own chat on the rules of the 2025 tab, with 2023 in place of 2025: `series: 2023`, `number: N`,
  `week_of:` = the paper's first-online date in 2023 (publisher page wins), `published:` = go-live date, kicker
  "Marketing in 3 · 2023 in research · No. N", images `watch/images/2023-<slug>.jpg` and `-og.jpg`, no author emails
  (author log: "no email (2023 tab)"), kept out of the RSS feed and the home page.
- 52 open-access papers (Creative Commons licence on the version of record, checked on Crossref), read in full,
  **digital marketing only**. Bruno rejected a first list on 7 Nov 2026 because many papers were general marketing
  (pricing, scarcity, nostalgia, satisfaction, perceived value, creative or entertainment advertising, corporate giving).
  Meta-analyses first where they are open and in scope: seven made the list.
- Built in batches of four, straight through to the end (Bruno, 7 Nov 2026: "Build 2023 in batches of 4. Run till the
  end. Don't publish until the full batch is ready"). Hidden like the earlier years: "2023" is in `LOOKBACK_YEARS` but
  not in `RELEASED_LOOKBACK` until Bruno releases the year.
- People heroes: no three issues in a row without people. The Hero column of watch/PLAN_2023.md says which unbuilt slots
  must show people and is reassigned when the plan is renumbered (hands alone do not count as people).
- 13 Nov 2026: the 17 papers on ScienceDirect and Oxford Academic (a bot check in the browser, never attempted) were
  replaced with open digital marketing papers on sites that open, following Bruno's rule to skip papers that cannot be
  accessed and fill the gaps with other articles. The tab was renumbered by first-online date (publisher page wins).
- **Released 14 Nov 2026** (Bruno, 13 Nov 2026: "When ready, release the full 2023 online"): "2023" added to
  `RELEASED_LOOKBACK`, every 2023 issue's `published:` set to 2026-11-14, then built and published once. No author emails.
- **Plan:** watch/PLAN_2023.md lists every slot (DOI, date, status). Papers planned there are reserved for the 2023 tab.

## Look-back tabs stay hidden until released (Bruno, 2 November 2026)
- Bruno: "hide the 2024 and 2025 issues. We will release the whole batch when ready." Published builds (PUBLISH=1) now
  leave out every look-back issue whose year is not in `RELEASED_LOOKBACK` in scripts/build_watch.py (empty for now):
  no issue pages, no year tab or "Browse by year" chip, no topic-page, "Keep reading" or llms.txt entries.
- One lock holds the look-back years back: the year must be in `RELEASED_LOOKBACK`. Issues of every look-back year stay
  `status: live` (the 2025 chat briefly set its issues to `status: draft` on 2 Nov 2026 and reverted that the same day,
  so this switch is the only lock). On release day for a year: add it to `RELEASED_LOOKBACK` (e.g. `("2025", "2024")`),
  set its issues' `published:` to the release date, then build, check and publish once.
- Local builds without PUBLISH still show every year, so the tabs can be checked before release. A local PUBLISH=1
  build deletes the hidden years' generated pages in watch/posts/; restore them with `git checkout -- watch/posts/`
  rather than committing the deletions.
- **Released 7 Nov 2026 (Bruno: "publish both 2025 ... and 24"):** both tabs went public together, 52 issues each, with
  `RELEASED_LOOKBACK = ("2025", "2024")` and every look-back issue's `published:` set to 2026-11-07. A future look-back
  year starts hidden again: add it to `LOOKBACK_YEARS` but not to `RELEASED_LOOKBACK` until its release day.

## Helper scripts, ORCID drafting and issues written ahead (21 December 2026)
Added while issue 58 was written through the "marketing-in-3-issues" skill, on Bruno's request to check the skill and
fix what was missing.
- **One command for every automatic check.** `python3 scripts/check_issue.py watch/issues/<file>.yml --paper <pdf> --preview <folder>` runs the style check, the rule check, the repetition check and the preview, and prints one summary. The hand check against the style log comes after it.
- **Rule check.** `python3 scripts/issue_lint.py watch/issues/<file>.yml` tests the fixed rules of this guide: counts and lengths, the agreed title, the weekday, where the authors are named, an author's name split over two lines, dashes, citations that name a journal, images and WebP copies, the also-new items (two, never used before), charts, and, with `--paper`, every number against the paper's text. ERROR lines must be fixed; WARN lines are looked at.
- **Also-new finder.** `python3 scripts/also_new.py search "<words>" --before <issue date>` lists recent journal articles and marks each as used or free; `verify <DOI> <DOI>` prints the abstract, the details and a stub for the `also:` block. The plan's reserve is not pruned, so its papers are checked the same way. A paper on the same event or question that finds something else is the first choice, and the issue says so in its limits and FAQ (issue 60).
- **Paper block.** `python3 scripts/paper_authors.py <doi> <paper.pdf>` also drafts the top of the `paper:` block (title, authors, year, journal, volume, pages, online date, licence).
- **A banned word inside a paper's own title** (issue 60: "The Value of Silence") gets one `allow <slug> :: <the exact words>` line in the style log's list. Our own sentences are always rewritten.
- **Repetition check.** `python3 scripts/repetition_check.py watch/issues/<file>.yml` lists numbers that appear in
  three or more blocks of the issue, runs of five or more words repeated inside it, and runs it shares with any other
  issue. It is a reading aid for the "Freshness rules": names of conditions and scales repeat by necessity; sentence
  frames and whole clauses are reworded. The agreed title, the paper block, charts and an author's comment are left out.
- **Preview.** `python3 scripts/preview_issue.py watch/issues/<file>.yml --out <folder>` builds one issue, drafts
  included, in a throwaway copy of the repo, and writes a PDF of the page, a phone screenshot and a short report
  (kicker, evidence level, author comment, counts of takeaways, steps and FAQ items, author links, broken images,
  sideways scroll, JSON-LD). No request leaves the machine, so no analytics hit is sent. The working clone is not
  touched. Send Bruno the PDF.
- **ORCID drafting.** `python3 scripts/paper_authors.py <doi> <paper.pdf>` now keeps an iD only when the publisher
  lists it for that author in Crossref (which mirrors what the paper prints), matches authors by full name, never gives
  one iD to two authors, and lists the iDs linked in the PDF. An iD that only OpenAlex knows is shown as a comment and
  not used. Reason: for issue 58 the earlier version gave Nan Zhang's iD to Qi Zhang as well, because it matched on
  the surname, and gave Xiaodan Zhang an iD the paper does not print.
- **Author names in the YAML body.** Never let a line end inside an author's name: the builder links the exact full
  name, so a name split over two lines stays unlinked. The preview report flags it.
- **Year and volume.** `year` is the year the paper appeared online, and citations use it. Volume, issue and pages come
  from Crossref even when the printed issue is dated the following year (issue 58: online September 2026, printed in
  44(1), January 2027).
- **An issue written ahead.** When Bruno asks to read a booked issue before its day (first cases: issues 55, 57, 58
  and 2027 No. 2), write it as `status: draft` with a header comment, commit it (a draft is left out of every public
  build), send him the PDF, and put an "ALREADY WRITTEN" block at the top of its run file so that the booked run only
  sets it live, publishes and verifies. The publish task stays as booked. Nothing is published early.
- **Requests to Crossref, OpenAlex and ORCID** identify themselves with a plain client name. No email address goes
  into a request header or a URL.

## Style log: Bruno's language corrections (Bruno, 5 November 2026)
- Bruno is training the writing by flagging sentences that do not sound natural. Every correction becomes a rule in
  **`watch/STYLE_LOG.md`** (copy in the Project doc `claude/m3-style-log.md`). Read it before writing any issue, on the
  live series and the look-back tabs alike. It has the same force as this guide.
- Before publishing, run `python3 scripts/style_check.py watch/issues/<file>.yml`. It fails on any banned phrase in the
  log; fix every hit before building. Tone and structure rules in the log are checked by hand.
- When Bruno flags something, fix it, add an entry to the log, put fixed expressions in its banned list and sync the
  Project copy. Fixes to live issues are republished with no emails (see the log).

## Special issues: Bruno's comment on a market event (Bruno, 30 November 2026)
- First one: ArtCraft and Adobe (watch/issues/2026-12-03-adobe-artcraft-free-copies.yml, `status: draft` until Bruno
  agrees the title, photo and date). Bruno: "a special issue, a comment ... that would follow the structure of mkt3, but
  being a comment on the issue and how companies can handle w/ that".
- Fields: `kind: comment`, no `issue:` number and no `paper:` block. The page keeps the issue layout (short answer,
  takeaways, sections, Ready. Set. Market., what to expect, FAQ) with no evidence column. The kicker reads
  "Marketing in 3 · 2026 · Special issue · <day>". Extra fields: `about:` (entities for the JSON-LD), `also_heading:`
  (e.g. "Research behind this comment"; the `also:` cards hold the research it draws on, abstracts verified),
  `limits_heading:` (e.g. "Where I could be wrong"), `sources:` (each `text`, `url`, optional `link`) and `source_note:`,
  which replace the Source block.
- Written in Bruno's first person; opinions are clearly his, every fact is linked in `sources:`, research is cited
  author-year. Every other writing rule and check applies (style log, dashes, repetition check, how_to rules).
- Not emailed to subscribers: `newsletter/send_issue.py` skips `kind: comment` unless Bruno decides otherwise. Issue
  numbers, author emails and the email claim `sent#<issue>` belong to the numbered series only.
- Titles and photos are agreed with Bruno before publishing, as for monthly issues. Images: `watch/images/special-<topic>.jpg`
  and `-og.jpg`.
- **Bruno's edits to the first one (30 Nov 2026), now rules for every special issue:**
  - **Recent research only.** Cite research from the last two or three years, preferably the current or previous year
    (Bruno on 2003, 2006, 2007 and 2018 papers: "find something new. past 2-3 years at the most. better if 2026/25";
    "that is way too old!!!"). An older paper only when it is Bruno's own and he asks for it (he chose Schivinski, 2021).
  - **Bibliography, not cards.** The research goes in a "Bibliography" section as plain APA references with their DOI
    links (`bibliography:` items with `text`, `url`, `doi`, `title`, `authors`, `journal`, `year`); no "Research behind"
    summary cards. News and company sources stay in "Sources".
  - **Bruno's own recommendations carry no citation** (he removed one: "those are my options"). Cite research for
    findings, not for his advice; drop a sentence that would need a source it no longer has.
  - **No facts box unless it adds something the prose does not** ("TABLE CAN GO - no added value").
  - Bruno removed the note that Claude helped draft the piece; the source note says only what the comment is based on.
- Bruno edits drafts in a Claude Docs doc made from the issue text. When he finishes, read the changes since the last
  revision, carry every edit into the YAML, and mark each change made in reply to his notes with a yellow highlight in
  the doc so he can check them without rereading.
