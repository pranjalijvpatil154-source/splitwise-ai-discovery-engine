# Source Ledger

This ledger lists every public source behind the seed corpus and the 22-item quality benchmark, with its URL, type, collection note and the evidence IDs that cite it. It is generated from `data/seed_corpus.json`, `data/benchmark.json` and `data/engine.db`.

> **Scope and sampling.** The seed corpus is a convenience sample of public feedback about shared-expense coordination and settlement. It is not a random or representative sample of any market, and public feedback is self-selected. Reddit excerpts were captured from public search results; full threads were not logged in. App-store feeds show recent reviews, not a historical sample. Nothing here comes from private, logged-in or paywalled sources, and no raw author handle is stored (handles are irreversibly hashed into `author_key`).

**Seed corpus:** 28 sources, 66 evidence items (E001 to E066), retrieved/built 2026-12-23.  

**Benchmark:** 22 held-out labelled examples (B01 to B22), built 2026-12-23.


## 1. Seed corpus sources

| ID | Platform | Source type | Title | Published | Evidence IDs | URL | Collection note |
|---|---|---|---|---|---|---|---|
| S001 | Hacker News | forum_thread | Ask HN: How do you get people to pay you back? Tools? | 2015-06-26 | E001, E002, E003, E004, E005, E006, E007, E008, E009, E010, E011, E012 | <https://news.ycombinator.com/item?id=9785083> | Public discussion with multiple distinct first-hand workplace, roommate and friend-group experiences. |
| S002 | Hacker News | forum_thread | Show HN: IOU – Split shared expenses | 2019-08-21 | E013, E014, E015 | <https://news.ycombinator.com/item?id=20755844> | Comments on a shared-expense app launch; includes travel, couples, roommates and product-friction accounts. |
| S003 | Hacker News | forum_thread | Show HN: Ledger – Know whose turn it is to pay | 2017-05-26 | E016 | <https://news.ycombinator.com/item?id=14425403> | Founder account; potential promotional bias, treated as first-hand but not independent research. |
| S004 | Hacker News | forum_thread | Ask HN: What Are You Working On? (December 2025) | 2025-12-15 | E017 | <https://news.ycombinator.com/item?id=46264491> | Family-expense spreadsheet account in a general work thread. |
| S005 | Hacker News | forum_thread | GroupMe: Split the Bill | 2013-03-07 | E018, E019 | <https://news.ycombinator.com/item?id=5339688> | Housemate payment behaviours and debate about cash versus apps. |
| S006 | Hacker News | forum_thread | Divide Your Rent Fairly | 2014-04-29 | E020, E021, E022 | <https://news.ycombinator.com/item?id=7666501> | Includes a Splitwise co-founder comment (product documentation) plus user concerns about debt simplification and trust. |
| S007 | Hacker News | forum_thread | Thanks to Venmo, We Now All Know How Cheap Our Friends Are | 2017-07-23 | E023, E024, E025 | <https://news.ycombinator.com/item?id=14833269> | Payment-app habits, including India-specific Paytm/Splitwise context. |
| S008 | Hacker News | forum_thread | What happened to Mint? | 2020-01-23 | E026 | <https://news.ycombinator.com/item?id=22127845> | Splitwise used for group parties; end-of-event settlement. |
| S009 | Hacker News | forum_thread | The most effective debt collecting email I ever wrote | 2009-02-02 | E027 | <https://news.ycombinator.com/item?id=462259> | Comment about small charges, forgetting and non-malicious non-payment. |
| S010 | Hacker News | forum_thread | The Next Generation Bends Over | 2009-09-18 | E028 | <https://news.ycombinator.com/item?id=829502> | Comment distinguishing a month's rent (amount) from a month (duration). |
| S101 | Reddit · r/AskIndia | forum_thread | Few friends haven't paid and cleared their Splitwise for a while. How to politely get the money back without hurting them? | 2024-10-21 | E048, E049, E050 | <https://www.reddit.com/r/AskIndia/comments/1g8msmf/few_friends_havent_paid_and_cleared_their/> | Public thread; excerpts captured from public search results. Multiple commenters in one discussion, so default counting is by discussion unless distinct first-hand experience is established. |
| S102 | Reddit · r/ynab | forum_thread | Venmo/Splitwise transactions driving me crazy | 2021-07-08 | E051 | <https://www.reddit.com/r/ynab/comments/oga0dp/venmosplitwise_transactions_driving_me_crazy/> | Roommate bills, YNAB reconciliation and payments that take up to a week. |
| S103 | Reddit · r/roommates | forum_thread | Splitwise is driving me insane - anyone else? | 2025-06-29 | E052 | <https://www.reddit.com/r/roommates/comments/1lni3v1/splitwise_is_driving_me_insane_-_anyone_else/> | Roommate expense entry errors, reminders and a two-week electricity-bill repayment. |
| S104 | Reddit · r/Frugal | forum_thread | For those of you with roommates, how do you manage shared expenses? | 2021-10-11 | E053 | <https://www.reddit.com/r/Frugal/comments/q65xv8/for_those_of_you_with_roommates_how_do_you_manage/> | Trip and roommate batching example. |
| S105 | Reddit · r/budget | forum_thread | How do you track shared bills as a couple so no one forgets? Apps/tools? | 2025-12-01 | E054 | <https://www.reddit.com/r/budget/comments/1pb9246/how_do_you_track_shared_bills_as_a_couple_so_no/> | Couple using manual entry and month-end settlement. |
| S106 | Reddit · r/CanadaPersonalFinance | forum_thread | Not married couple finance splitting | 2026-06-26 | E055 | <https://www.reddit.com/r/CanadaPersonalFinance/comments/1ugbwmu/not_married_couple_finance_splitting/> | Couple using an Excel sheet and one month-end e-transfer. |
| S107 | Reddit · r/copilotmoney | forum_thread | Budgeting with Splitwise | 2025-01-15 | E056 | <https://www.reddit.com/r/copilotmoney/comments/1i262h8/budgeting_with_splitwise/> | Couple settling every couple of months; budgeting friction. |
| S108 | Reddit · r/Chennai | forum_thread | How to ask your friends to pay back? | 2022-07-19 | E057, E058, E059 | <https://www.reddit.com/r/Chennai/comments/w2nlqy/how_to_ask_your_friends_to_pay_back/> | India-based advice and spreadsheet/Splitwise workarounds. |
| S109 | Reddit · r/UKPersonalFinance | forum_thread | What is the best way to open a shared bank account with partner? | ? | E060 | <https://www.reddit.com/r/UKPersonalFinance/comments/1w45ikl/what_is_the_best_way_to_open_a_shared_bank/> | Advice comment only; publication date not captured. |
| S110 | Reddit · r/roommates | forum_thread | How do you keep track of shared expenses with roommates? | 2026-06-20 | E061, E062 | <https://www.reddit.com/r/roommates/comments/1uaoqdp/how_do_you_keep_track_of_shared_expenses_with/> | Monthly totalling; includes a commenter who discloses building a receipt app. |
| S201 | Apple App Store · Splitwise (US) | app_store_review | Splitwise — public App Store reviews (United States) | ? | E029, E030, E031, E032, E033, E034, E035, E036 | <https://apps.apple.com/us/app/splitwise/id458023433> | Each evidence item is one public review identified by Apple's review id; reviewer handles are hashed and never stored. |
| S202 | Apple App Store · Splitwise (India) | app_store_review | Splitwise — public App Store reviews (India) | ? | E037, E038, E039 | <https://apps.apple.com/in/app/splitwise/id458023433> | India storefront reviews; includes UPI/Google Pay/PhonePe/WhatsApp mentions. |
| S203 | Apple App Store · Splitwise (UK) | app_store_review | Splitwise — public App Store reviews (United Kingdom) | ? | E040 | <https://apps.apple.com/gb/app/splitwise/id458023433> | Contains a recording-delay statement that must not be classified as settlement timing. |
| S204 | Apple App Store · Tricount (US) | app_store_review | Tricount — public App Store reviews (United States) | ? | E041, E042, E043, E044, E045 | <https://apps.apple.com/us/app/tricount-split-settle-bills/id349866256> | Competitor reviews; calculation trust, disputes, partial payments and netting. |
| S205 | Apple App Store · Settle Up (US) | app_store_review | Settle Up — public App Store reviews (United States) | ? | E046, E047 | <https://apps.apple.com/us/app/settle-up-group-expenses/id737534985> | Competitor reviews; spreadsheet workaround and settled-balance confusion. |
| S301 | Splitwise Blog | product_documentation | Using Splitwise for group travel | 2011-08-18 | E063 | <https://blog.splitwise.com/2011/08/18/using-splitwise-for-group-travel> | Company blog describing an internal travel workflow. Product documentation, not independent user research. |
| S302 | Splitwise Help Center | product_documentation | How can I manage recurring expenses? | ? | E064 | <https://kb.splitwise.com/balances-and-expenses/how-can-i-manage-recurring-expenses> | Product documentation; posting time of recurring expenses is not a user settlement duration. |
| S401 | Prototypr | secondary_research | Splitwise: A UX case study | 2017-10-11 | E065, E066 | <https://prototypr.io/news/splitwise-a-ux-case-study> | Secondary UX case study. Findings are not representative of the market and are kept separate from first-hand evidence. |

### Source mix

| Platform | Sources | Evidence items |
|---|---:|---:|
| Hacker News | 10 | 28 |
| Apple App Store · Splitwise (US) | 1 | 8 |
| Apple App Store · Tricount (US) | 1 | 5 |
| Apple App Store · Splitwise (India) | 1 | 3 |
| Reddit · r/AskIndia | 1 | 3 |
| Reddit · r/Chennai | 1 | 3 |
| Reddit · r/roommates | 2 | 3 |
| Apple App Store · Settle Up (US) | 1 | 2 |
| Prototypr | 1 | 2 |
| Apple App Store · Splitwise (UK) | 1 | 1 |
| Reddit · r/CanadaPersonalFinance | 1 | 1 |
| Reddit · r/Frugal | 1 | 1 |
| Reddit · r/UKPersonalFinance | 1 | 1 |
| Reddit · r/budget | 1 | 1 |
| Reddit · r/copilotmoney | 1 | 1 |
| Reddit · r/ynab | 1 | 1 |
| Splitwise Blog | 1 | 1 |
| Splitwise Help Center | 1 | 1 |
| **Total** | **28** | **66** |

### Evidence items by source type

| Source type | Sources | Evidence items |
|---|---:|---:|
| Public forum thread (`forum_thread`) | 20 | 43 |
| App-store review feed (`app_store_review`) | 5 | 19 |
| Product documentation (`product_documentation`) | 2 | 2 |
| Secondary research (`secondary_research`) | 1 | 2 |

### Evidence-level ledger

The full evidence ledger ? verbatim excerpt, source URL, evidence type, auto timing label, themes, methods and segment for every item ? is generated in the app and in `docs/SAMPLE_REPORT.md` (Appendix B) and is available as JSON from `GET /api/evidence` and `GET /api/export`. The table below is the compact index.

| Evidence | Source | Auto timing | Auto evidence type | Themes | Excerpt (start) |
|---|---|---|---|---|---|
| E001 | S001 | unclear | first_hand_experience | trust_and_accountability | Example scenario: Recently a bunch of us at the office were all craving pizza? |
| E002 | S001 | unclear | opinion | forgetfulness | No it wasn't like that, it was just a chill thing we all did one day, and I d? |
| E003 | S001 | unclear | first_hand_experience | social_discomfort, trust_and_accountability | We used to use a tracking/shame trello board (unpayed/paid/verified columns).? |
| E004 | S001 | unclear | first_hand_experience | social_discomfort, group_expectations, trust_and_accountability | That's strange because when we do this, the person who initially paid usually? |
| E005 | S001 | unclear | first_hand_experience | incorrect_expense_records, group_expectations, trust_and_accountability | I used to live with 3 roommates and we kept a spreadsheet in google docs of w? |
| E006 | S001 | unclear | first_hand_experience | forgetfulness | 1. I take a picture of the restaurant bill, in case my memory is obstructed b? |
| E007 | S001 | unclear | advice | social_discomfort, trust_and_accountability | Send out and email to the entire office listing the people you still need mon? |
| E008 | S001 | unclear | first_hand_experience | group_expectations, convenience_and_fewer_transfers | We just take turns paying - it avoids all the micromanagement of getting each? |
| E009 | S001 | unclear | first_hand_experience | convenience_and_fewer_transfers | My friends all use Venmo. I paid for lunch once so I'd have some credit in th? |
| E010 | S001 | unclear | first_hand_experience | product_friction | We use it in my apartment (we are 4 dudes living together) and it works great? |
| E011 | S001 | unclear | advice | cash_flow_constraints | Cash in hand before ordering. No money, no food. If it were an order of less? |
| E012 | S001 | unclear | opinion | convenience_and_fewer_transfers | Splitwise works especially well for groups that share bills regularly, e.g. r? |
| E013 | S002 | unclear | first_hand_experience | social_discomfort | I know it's been mentioned but Splitwise is an AMAZING app/webapp. I've used? |
| E014 | S002 | unclear | first_hand_experience | convenience_and_fewer_transfers | I used SettleUp for a while, for writing down food expenses (small amounts, f? |
| E015 | S002 | unclear | first_hand_experience | product_friction | I've used splitwise a few times for large group activities and really struggl? |
| E016 | S003 | unclear | first_hand_experience | social_discomfort, product_friction | Hi everyone, I am the creator of Ledger. We are part of YC Startup School - F? |
| E017 | S004 | unclear | first_hand_experience | trust_and_accountability | Back in 2019 I created a Google Spreadsheet titled "family debts" that allows? |
| E018 | S005 | unclear | opinion | social_discomfort, forgetfulness | Not sure why you're so insistent this is a non-problem (to the point of imply? |
| E019 | S005 | periodic | first_hand_experience | convenience_and_fewer_transfers | Back in the dark ages my roommates and I just kept a running tally of who owe? |
| E020 | S006 | unclear | first_hand_experience | convenience_and_fewer_transfers | If you often split the bill on anything Rent/Utilities/Drinks/etc you should? |
| E021 | S006 | unclear | first_hand_experience | trust_and_accountability | > if person A owes $10 to person B and person B owes $10 to person C then Spl? |
| E022 | S006 | unclear | product_documentation | trust_and_accountability, convenience_and_fewer_transfers | Jon from Splitwise here. Yep - we don't include interest rates or try to pric? |
| E023 | S007 | unclear | first_hand_experience | ? | They've recently added support for settling via Paytm (which is the most popu? |
| E024 | S007 | unclear | advice | convenience_and_fewer_transfers | If you end up with a running tally of bills (either splitting or alternating? |
| E025 | S007 | periodic | commenter_experience | convenience_and_fewer_transfers | Youve been able to press the $ since 2015 to send money in group chats. What? |
| E026 | S008 | unclear | first_hand_experience | ? | Splitwise might work for you. I've used it for parties that multiple people c? |
| E027 | S009 | unclear | first_hand_experience | forgetfulness | Interesting as it introduces the emotional side into it and re-inforces that? |
| E028 | S010 | unclear | first_hand_experience | ? | False dichotomy. You don't have to say "we're not friends if you don't pay me? |
| E029 | S201 | unclear | first_hand_experience | ? | Went on a group vacation…kept track of everything and we didn’t have to worry? |
| E030 | S201 | unclear | first_hand_experience | convenience_and_fewer_transfers, product_friction | We use this app for our group trips and it’s great at keeping track of differ? |
| E031 | S201 | unclear | first_hand_experience | product_friction | App was awesome for settling up expenses from a trip or group gift. Now that? |
| E032 | S201 | within_7 | first_hand_experience | product_friction | It’s been almost 5 days still money not deposited |
| E033 | S201 | after_7 | first_hand_experience | product_friction | Splitwise worked great for many years. There’s a new feature called Splitwise? |
| E034 | S201 | unclear | opinion | social_discomfort, forgetfulness, product_friction | This is a great app but should send auto reminders if a payment isn’t settled? |
| E035 | S201 | unclear | first_hand_experience | product_friction | Constantly sends notifications to “settle up” or check my balance when there’? |
| E036 | S201 | unclear | first_hand_experience | convenience_and_fewer_transfers | You can’t prevent paying for things in the mean time and have it reimbursed a? |
| E037 | S202 | unclear | first_hand_experience | product_friction | The worst app. I thought for the split clear it will redirect to google pay o? |
| E038 | S202 | unclear | opinion | product_friction | Why no UPI, credit card option to pay it |
| E039 | S202 | unclear | first_hand_experience | ? | Have been using for almost twelve years now. Makes shared finances so much ea? |
| E040 | S203 | unclear | opinion | product_friction | After 3-4 expenses they want you to pay. This used to be a good app for group? |
| E041 | S204 | unclear | first_hand_experience | disagreements, trust_and_accountability | Settlement apps just have a hard time explaining how exactly the calculations? |
| E042 | S204 | unclear | opinion | incorrect_expense_records, product_friction | How does this app average 4.9? While it shows the balance of who owes what, i? |
| E043 | S204 | unclear | first_hand_experience | incorrect_expense_records, product_friction | I did a sanity check with the initial expenses we had in our group, they were? |
| E044 | S204 | unclear | first_hand_experience | product_friction | Love the app, it has replaced SplitWise for me and it’s wayyyy better than Ve? |
| E045 | S204 | unclear | first_hand_experience | ? | I really like how easy to use the app is but I would like to see some improve? |
| E046 | S205 | unclear | first_hand_experience | incorrect_expense_records, product_friction | I tried the free version of this app on a trip with three other people, and t? |
| E047 | S205 | unclear | first_hand_experience | product_friction | Worked great until it didn’t. With the free version, I was able to add and se? |
| E048 | S101 | unclear | first_hand_experience | social_discomfort, trust_and_accountability, product_friction | I have a huge friend circle. For any payment splitting, tracking and settleme? |
| E049 | S101 | within_7 | advice | group_expectations | Next time, make sure you settle up within a week. Anything more, and they for? |
| E050 | S101 | unclear | advice | group_expectations | If you guys have a common WhatsApp group, just put the message there that guy? |
| E051 | S102 | within_7 | first_hand_experience | incorrect_expense_records, convenience_and_fewer_transfers, product_friction | But these transactions have been absolutely driving me crazy because Splitwis? |
| E052 | S103 | after_7 | first_hand_experience | forgetfulness, incorrect_expense_records, group_expectations, convenience_and_fewer_transfers, product_friction | We use Splitwise, and it helps... kind of.  Every time someone pays for somet? |
| E053 | S104 | periodic | first_hand_experience | convenience_and_fewer_transfers | Agree with split wise. I’ve used it for trips woth people and the nice featur? |
| E054 | S105 | periodic | first_hand_experience | group_expectations, convenience_and_fewer_transfers, product_friction | I love splitwise for this, it has everything you need. But it’s not automatic? |
| E055 | S106 | periodic | first_hand_experience | group_expectations, convenience_and_fewer_transfers | I make slightly more than my partner so we split 53/47. We just have an excel? |
| E056 | S107 | periodic | first_hand_experience | convenience_and_fewer_transfers | My wife and I use Splitwise to share transactions. Is there anyway to account? |
| E057 | S108 | unclear | first_hand_experience | social_discomfort | I usually end up paying and make a google sheet and send it to everyone with? |
| E058 | S108 | periodic | advice | group_expectations | Use Splitwise app.. invite your friends to the app and make them know how muc? |
| E059 | S108 | unclear | advice | social_discomfort | I get a sense from your message that you guys don’t hang out too often and th? |
| E060 | S109 | periodic | opinion | convenience_and_fewer_transfers | SplitWise to keep a running tally of bills/groceries/outgoings etc throughout? |
| E061 | S110 | unclear | first_hand_experience | convenience_and_fewer_transfers | We used Splitwise, and would total it up every month. We used it on trips wit? |
| E062 | S110 | periodic | first_hand_experience | disagreements, incorrect_expense_records, group_expectations, convenience_and_fewer_transfers | two things actually helped: a fixed settle day, like the monthly totalling so? |
| E063 | S301 | unclear | product_documentation | forgetfulness, convenience_and_fewer_transfers | Once one of us enters the expense on the site (say, a grocery run), we just f? |
| E064 | S302 | unclear | product_documentation | ? | Recurring expenses post within the same hour they were originally added. Unle? |
| E065 | S401 | unclear | secondary_research | forgetfulness | Payment through the app is still not commonly used because users always make? |
| E066 | S401 | unclear | secondary_research | product_friction | The reminder is sent as an e-mail to the registered e-mail ID. During the use? |

## 2. Quality benchmark items

The benchmark is held out from the seed corpus: none of these texts appear in the evidence ledger. Labels are single-labeler author labels; see `docs/QUALITY_EVALUATION.md`. Source URLs point to the public thread or review page, with the platform's own item ID where one exists.

| ID | Difficulty | Source key | Platform | Source type | Item ID | Timing label | Evidence type label | Theme labels | URL |
|---|---|---|---|---|---|---|---|---|---|
| B01 | clear | S001 | Hacker News | forum_thread | 9786107 | fast | first_hand_experience | ? | <https://news.ycombinator.com/item?id=9786107> |
| B02 | clear | S005 | Hacker News | forum_thread | 5340857 | fast | first_hand_experience | ? | <https://news.ycombinator.com/item?id=5340857> |
| B03 | clear | S201 | Apple App Store · Splitwise (US) | app_store_review | 14669468970 | within_7 | first_hand_experience | product_friction | <https://apps.apple.com/us/app/splitwise/id458023433> |
| B04 | ambiguous | S203 | Apple App Store · Splitwise (UK) | app_store_review | 14832793379 | within_7 | first_hand_experience | product_friction | <https://apps.apple.com/gb/app/splitwise/id458023433> |
| B05 | clear | S201 | Apple App Store · Splitwise (US) | app_store_review | 14443759689 | after_7 | first_hand_experience | product_friction, trust_and_accountability | <https://apps.apple.com/us/app/splitwise/id458023433> |
| B06 | clear | S201 | Apple App Store · Splitwise (US) | app_store_review | 14561015566 | after_7 | first_hand_experience | product_friction, trust_and_accountability | <https://apps.apple.com/us/app/splitwise/id458023433> |
| B07 | clear | S007 | Hacker News | forum_thread | 14834654 | after_7 | first_hand_experience | cash_flow_constraints | <https://news.ycombinator.com/item?id=14834654> |
| B08 | ambiguous | S007 | Hacker News | forum_thread | 14835395 | after_7 | first_hand_experience | product_friction | <https://news.ycombinator.com/item?id=14835395> |
| B09 | ambiguous | S203 | Apple App Store · Splitwise (UK) | app_store_review | 13801707046 | periodic | first_hand_experience | forgetfulness | <https://apps.apple.com/gb/app/splitwise/id458023433> |
| B10 | ambiguous | S204 | Apple App Store · Tricount (US) | app_store_review | 9899485596 | periodic | first_hand_experience | convenience_and_fewer_transfers | <https://apps.apple.com/us/app/tricount-split-settle-bills/id349866256> |
| B11 | clear | S008 | Hacker News | forum_thread | 22130019 | periodic | first_hand_experience | convenience_and_fewer_transfers, product_friction | <https://news.ycombinator.com/item?id=22130019> |
| B12 | clear | S007 | Hacker News | forum_thread | 14834148 | periodic | first_hand_experience | group_expectations, convenience_and_fewer_transfers | <https://news.ycombinator.com/item?id=14834148> |
| B13 | ambiguous | S008 | Hacker News | forum_thread | 22131217 | periodic | advice | convenience_and_fewer_transfers, group_expectations | <https://news.ycombinator.com/item?id=22131217> |
| B14 | adversarial | S201 | Apple App Store · Splitwise (US) | app_store_review | 14541420560 | unclear | first_hand_experience | product_friction | <https://apps.apple.com/us/app/splitwise/id458023433> |
| B15 | adversarial | S203 | Apple App Store · Splitwise (UK) | app_store_review | 14158226925 | unclear | first_hand_experience | product_friction | <https://apps.apple.com/gb/app/splitwise/id458023433> |
| B16 | adversarial | S201 | Apple App Store · Splitwise (US) | app_store_review | 14722606439 | unclear | opinion | product_friction | <https://apps.apple.com/us/app/splitwise/id458023433> |
| B17 | adversarial | S202 | Apple App Store · Splitwise (India) | app_store_review | 13628739437 | unclear | opinion | product_friction | <https://apps.apple.com/in/app/splitwise/id458023433> |
| B18 | clear | S202 | Apple App Store · Splitwise (India) | app_store_review | 13341026874 | unclear | opinion | product_friction | <https://apps.apple.com/in/app/splitwise/id458023433> |
| B19 | adversarial | S005 | Hacker News | forum_thread | 5342354 | unclear | commenter_experience | social_discomfort | <https://news.ycombinator.com/item?id=5342354> |
| B20 | adversarial | S007 | Hacker News | forum_thread | 14834676 | unclear | first_hand_experience | trust_and_accountability | <https://news.ycombinator.com/item?id=14834676> |
| B21 | clear | S204 | Apple App Store · Tricount (US) | app_store_review | 14152302505 | unclear | first_hand_experience | incorrect_expense_records | <https://apps.apple.com/us/app/tricount-split-settle-bills/id349866256> |
| B22 | adversarial | S005 | Hacker News | forum_thread | 5340614 | unclear | opinion | cash_flow_constraints | <https://news.ycombinator.com/item?id=5340614> |

**Benchmark label counts.** Timing: fast 2, within_7 2, after_7 4, periodic 5, unclear 9. Evidence type: first_hand_experience 16, advice 1, opinion 4, commenter_experience 1. Difficulty: clear 10, ambiguous 5, adversarial 7.


## 3. How the sources were collected

- **Hacker News** ? public threads and comments read through the public Algolia HN API (`https://hn.algolia.com/api/v1/items/<id>`). Raw API responses are cached under `data/_fetch_cache/` (60 JSON files) and were used by `scripts/build_seed.py` and `scripts/build_benchmark.py`.

- **Apple App Store** ? public customer-review RSS feeds for Splitwise (US, India, UK), Tricount (US) and Settle Up (US). Only the review text, rating, title, date and an irreversible author hash are kept.

- **Reddit** ? short verbatim excerpts from public threads surfaced by public web search. Threads were not opened while logged in, and no private community or paywalled content is used.

- **Product documentation and secondary research** ? public Splitwise Help Center / blog pages and a public UX case study (Prototypr), labelled `product_documentation` and `secondary_research` and kept separate from first-hand evidence.

- **Author privacy** ? a platform-scoped hash (`author_key`, e.g. `a_e6bc901f6a3644f6`) replaces every handle at build time. Raw handles are never written to the seed, benchmark or database.

- **Support counting** ? each distinct discussion counts once; an item counts individually only when `independent_experience=true` is confirmed for it (65 confirmed first-hand units across 44 discussions in the seed).


## 4. What this ledger does not contain

- No private messages, logged-in pages, bank/UPI transaction data or personal financial information.

- No invented quotes, sources, statistics or reasons. Where public evidence is silent, the engine marks the field `unknown` or `unclear` rather than filling the gap.

- No claim that public feedback represents all users, all segments or any market share.

