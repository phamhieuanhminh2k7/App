# A short product ad with generated footage: the workflow, simulated

Designed on paper on 2026-12-22 with the skill `workflow-builder`. Nothing was made or run. The cards behind it are in `cards.md`. Prices come from the first two sections of the domain report; amounts marked "guess" are guesses of the cards.

## 1. The finished video

15 seconds, tall, with a square and a wide version and one of 6 seconds. From the bottom up:

- **Picture:** 5 to 7 shots of 1 to 3 seconds. An invented person (same face, hair, clothes) uses the product in one or two generated places that fit the person. Two or three close shots show the product alone. The product is the same object in every shot.
- **End card:** the real product cut out of the user's photo, the logo, the offer, the call.
- **Voice:** 25 to 40 words, off-screen; sometimes the person speaks to the camera.
- **Words:** a hook in the first 2 to 3 seconds, one benefit, the call, captions.
- **Music and sounds:** one track licensed for paid ads, hits on some cuts; the pour, the click.
- **Pace:** starts in the action, the brand early, one message, nothing said or shown that the product cannot do.

**The owner's sketch, corrected.** His five parts (person, background made from the person, sound effect, cut, director) are all here, and his dependency holds: places are made after the person and from the person. What the sketch lacked is the other reference: **the product**. The person may be invented and the product may not, so the original photos are read at the very start and every picture is held against them. The other additions are what may be claimed, the voice (which sets the seconds), the still pictures before the clips, and the money.

## 2. Components

38 components: 4 from the user, 2 kept from ad to ad, 32 made for each ad. Added in step 4 because cards asked for them and nobody gave them: order sheet, service sheet, platform and ad rules sheet, rough film, picture map, clip orders, frame and sound report, open blanks (inside the user's answers).

| Component | What it is | Made by | In the app |
|---|---|---|---|
| Product photos | the user's own phone photos, original files | the user | missing (pictures as a resource) |
| Order sheet | the brief as a short form: product, buyer, message, offer, call, shapes, length, platforms, country, language, money limit, yes or no to uploading | the user | exists |
| Brand's things | logo, colours, font, words to avoid | the user | missing (pictures as a resource) |
| User's answers | what he answers while the work goes on; open blanks are listed here | the user | not checked |
| Service sheet | what each outside model can do, refuses and costs, its terms; each line with a date | Sheet keeper | missing |
| Platform and ad rules sheet | sizes, button areas, loudness, AI label, claim rules, per platform and country | Sheet keeper | missing |
| Product record | what the photos show and do not show: sides, label letter by letter, size, moving parts, allowed angles, usable photos | Reader | missing (needs pictures as a resource) |
| Fact and claim sheet | what may be said and shown, each with proof; buyer, one message, offer, call, how names are said | Reader | exists |
| Concept (**G1**) | three directions, one line each with a rough cost; one is chosen | Director | exists |
| Holding sheet (the whole) | order of importance, what is locked, every ruling with its reason | Director | exists |
| Script | numbered moments: spoken words, written words, claim number, who speaks and how, what survives in the short version | Director | missing (rows with their own state) |
| Post text | title and text for the upload, from the same claims | Director | exists |
| Shot plan | one row per shot: moment, what is seen, one movement, way of making, shapes, room for words, seconds from-to, simpler way; plus the look in words, the person in words, the orders for music and sounds | Director | missing (rows with their own state) |
| Clean product pictures | a studio picture and a cut-out per needed view, true label pixels kept | Picture maker | missing |
| Reference person | one sheet of the invented person: front, side, three-quarter, close, hands | Picture maker | missing |
| Look and places | empty backgrounds made to fit the person, in the look of the plan | Picture maker | missing |
| First and last pictures | one or two per shot, in the shapes the plan asks | Picture maker | missing |
| Clip orders | per shot: pictures, movement, model, seconds, shape, tries, price; the changed order after a fault | Picture maker | missing |
| Clips | several silent takes per shot, saved on the PC at once | Clip maker | missing |
| Talking shot | the person's lips moved to the finished voice; only if the script asks | Clip maker | missing |
| Voice | one sound per line, with the time of each word | Voice maker | exists |
| Music | first proposals with their hits, after the yes the licensed track with its licence | Sound finder | missing (a source licensed for paid ads) |
| Sound effects | one per event, tied to an event of a shot | Sound finder | exists |
| Frame and sound report | frames all through a clip, cuts, blank frames, loudness, a transcript of what is heard, sizes | Frame and sound reader | not checked |
| Product check | pass or fail per picture and take against the original photos, with second, cause, usable seconds | Product eyes | missing |
| Picture map | where face, hands, product and empty areas are over time; the second of each action | Product eyes | missing |
| Claim check | each claim said, written or shown: allowed, or change and why | Claim checker | exists |
| Chosen takes | per shot: the take, its seconds, faults left | Editor | missing |
| Cut | first over the stills, then with the takes: shots in order, tied to words and hits | Editor | not checked |
| Words and captions | hook, benefit, call, captions, placed by the picture map | Editor | exists |
| End card | real cut-out, logo, offer, call, in each shape | Editor | not checked |
| Mix | levels of voice, music, sounds; music gives way to the voice | Editor | not checked |
| Shapes and lengths | tall, square, wide and the short one, all hanging on the one cut | Editor | missing |
| Rough film (**G2**) | stills + voice + proposed music + words, with the sum the clips will cost | Builder | missing |
| Finished versions, unchecked | every version built, before the checks | Builder | missing (several shapes) |
| Final watch | what a stranger understood, then what does not fit the message; faults by second | Stranger | not checked |
| Rights and money record | one line per try and per thing used: price, licence, proof; what is left | Bookkeeper | missing |
| Final videos and cover (**G3**) | the files per shape and length, cover, list of what was checked and what was not | Builder | missing (several shapes) |

## 3. Agents

14 agents. 9 think and 5 are tools. The sheet keeper works for the first ad and then about once a month, so an ordinary ad has 13.

| Agent | Kind and model | Reads | Works in order, and what each gives |
|---|---|---|---|
| Sheet keeper | one model that reads web pages. Sonnet | Order sheet | S1: brings both sheets up to date (first ad: makes them; later: only lines older than a month, or after a surprise) **→ Service sheet, Platform and ad rules sheet** |
| Reader | one model that can look. Opus | Product photos, Order sheet, User's answers, Platform and ad rules sheet | R1: reads the photos into the product record; stops if no photo of the front is usable **→ Product record**<br>R2: writes the fact and claim sheet; lists the open blanks **→ Fact and claim sheet** |
| Director | one model. Opus | Fact and claim sheet, Product record, Order sheet, Service sheet, Brand's things, Concept, Platform and ad rules sheet, Claim check, Rights and money record, Product check, Final watch, Cut, User's answers | D1: the concept: three directions with a rough cost **→ Concept**<br>**[after G1]** D2: after the yes: the holding sheet, the script, the post text **→ Holding sheet (the whole), Script, Post text**<br>D3: the shot plan, with the look, the person, the music and the sounds in words **→ Shot plan**<br>D4: rulings, only when called: go, redo, simpler, drop, ask the user; changes a row of the plan **→ Holding sheet (the whole), Shot plan, Script** |
| Claim checker | one model that can look; reviewer. Opus | Script, Post text, Fact and claim sheet, Platform and ad rules sheet, Shot plan, First and last pictures, Finished versions, unchecked, Frame and sound report | C1: words against the claim sheet, before anything is paid **→ Claim check**<br>C2: pictures against the claim sheet, before the rough film **→ Claim check**<br>C3: the built versions against the claim sheet **→ Claim check** |
| Voice maker | a tool that calls a voice service. voice model (Google or ElevenLabs kind) | Script, Claim check, Service sheet, Rights and money record | V1: one sound per line with word times; only changed lines again **→ Voice** |
| Sound finder | one model with a search tool in licensed sources. Sonnet; licensed library, or a music model | Shot plan, Service sheet, Brand's things, Rough film, Rights and money record | N1: proposes music with its hits; finds the sound of each event **→ Music, Sound effects**<br>**[after G2]** N2: after the yes: buys the licence, hands over the clean track **→ Music** |
| Picture maker | one model that orders from a picture model and looks at what comes. Opus; picture model that takes reference pictures (Nano Banana, GPT Image, Soul kind), cut-out tool | Product photos, Product record, Shot plan, Service sheet, Order sheet, Rights and money record, Product check, Holding sheet (the whole), Claim check, First and last pictures, Rough film, Final watch, Cut, Clips | P1: clean product pictures and cut-outs of the views the plan needs **→ Clean product pictures**<br>P2: the reference person **→ Reference person**<br>P3: the places, made to fit the person **→ Look and places**<br>P4: first and last pictures of each shot **→ First and last pictures**<br>**[after G2]** P5: after the yes: the clip orders; after a fault, a changed order **→ Clip orders** |
| Clip maker | a tool that calls a clip model: sends, waits, fetches. clip model with first and last picture (Kling, Seedance, Veo kind) alone or through Higgsfield or Runway; lip-sync model | Order sheet, Clip orders, First and last pictures, Rights and money record, Voice | K1: the silent takes **→ Clips**<br>K2: the talking shots **→ Talking shot** |
| Frame and sound reader | a tool. code; speech-to-text model | Clips, Talking shot, Finished versions, unchecked | M1: frames all through every take **→ Frame and sound report**<br>M2: frames, transcript and loudness of every version **→ Frame and sound report** |
| Product eyes | a crew: one subagent per picture or shot, each with the original photos; reviewer. Sonnet, can look | Clean product pictures, Product photos, Product record, Reference person, First and last pictures, Clips, Talking shot, Frame and sound report, Shot plan, Finished versions, unchecked | E1: clean product pictures and person sheet **→ Product check**<br>E2: every still, and its map **→ Product check, Picture map**<br>E3: every take, and the map of the good ones **→ Product check, Picture map**<br>E4: every version after cropping **→ Product check** |
| Editor | one model. Opus | Script, Shot plan, Voice, First and last pictures, Clean product pictures, Picture map, Product check, Claim check, Music, Platform and ad rules sheet, Brand's things, Holding sheet (the whole), Clips, Talking shot, Sound effects, Order sheet, Frame and sound report, Final watch, User's answers | T1: the cut over the stills, the words, the end card; sets the real seconds **→ Cut, Words and captions, End card**<br>T2: picks the take and its seconds **→ Chosen takes**<br>T3: the final cut, words moved, sounds placed, mix, shapes and lengths, cover **→ Cut, Words and captions, End card, Mix, Shapes and lengths** |
| Builder | a tool. code (renders the video) | Cut, Words and captions, End card, First and last pictures, Voice, Music, Rights and money record, Chosen takes, Mix, Shapes and lengths, Sound effects, Product check, Claim check, Final watch, Post text, User's answers | B1: builds the rough film and writes the sum beside it **→ Rough film**<br>B2: builds every version **→ Finished versions, unchecked**<br>B3: when every check has passed and no blank is open: the files to hand over **→ Final videos and cover** |
| Stranger | one model that can look; starts fresh each time; reviewer. Sonnet | Rough film, Finished versions, unchecked, Frame and sound report, Fact and claim sheet | W1: watches the rough film and tells what it understood **→ Final watch**<br>W2: the same on every version; only then reads the message and the call and compares **→ Final watch** |
| Bookkeeper | a tool. code | Order sheet, Service sheet, Shot plan, Rough film, Clip orders, Music, Finished versions, unchecked, Clips, Sound effects | A1: opens the record with the limit and the prices **→ Rights and money record**<br>A2: prices the plan, with the wide and square shapes as separate sums **→ Rights and money record**<br>**[after G2]** A3: sets the approved sum aside for the clips **→ Rights and money record**<br>A4: closes the record: licence and proof of everything in the versions **→ Rights and money record** |

**Outside models and services, by the kind each step needs** (names are examples from the report; the service sheet decides):

| Step | Kind of model or service | Examples | Rough cost per ad |
|---|---|---|---|
| P1 product pictures | picture model that edits a photo and keeps the object; a cut-out tool | Nano Banana 3, GPT Image 2, Higgsfield Marketing Studio Image | cents to $1 (guess) |
| P2 person, P3 places | picture model that keeps a person from reference pictures | Higgsfield Soul, Nano Banana 3 | cents to $2 (guess) |
| P4 first and last pictures | picture model that joins several references | Nano Banana 3, GPT Image 2 | $0.50 to $3 (guess) |
| K1 clips | clip model with first and last picture | Kling, Seedance, Veo; alone or through Higgsfield or Runway | $6 to $30 for 6 shots of 4 tries, tall only |
| K2 talking shot | lip-sync or presenter model driven by our own voice file | HeyGen kind | $0.50 to $3 (guess) |
| V1 voice | voice service with word times | Google, ElevenLabs | cents |
| N1, N2 music | library with an ad licence, or a music model | a bought track; Lyria, Eleven Music | $0.10 to about $30 |
| M1, M2 listening | speech-to-text | not chosen | not known |

Higgsfield's one-button product (photo in, ad out) is not used as one step: a wrong ad from it can only be made again, not mended. Its API is one door to many clip and picture models and fits K1 and P1 to P4.

## 4. Connections

159 connections. One row is one agent reading or giving one thing in one way. "NEW" marks a kind the skill did not name (section 10). A second work of an agent reading the same thing in the same way is not a second row.

| From | To | Kind | What passes | Must or better | Why |
|---|---|---|---|---|---|
| Order sheet | Sheet keeper | the user gives, at the start | platforms, country, kind of product, accounts he has | must | which lines are needed |
| Sheet keeper | Service sheet | set up once | abilities, refusals, prices, terms, date |  |  |
| Sheet keeper | Platform and ad rules sheet | set up once | sizes, areas, claim rules, label, date |  |  |
| Product photos | Reader | the user gives, at the start | original files, front at least | must | the only truth about the product |
| Order sheet | Reader | the user gives, at the start | which product and variant; its size | must | size cannot be seen |
| User's answers | Reader | the user gives, asked in the middle | one better photo, when the front cannot be used | better | without a clean front there is no cut-out and no end card |
| Reader | Product record | gives | seen, told, unknown; allowed angles; usable photo per angle |  |  |
| Platform and ad rules sheet | Reader | set up once | claim rules of the country and platforms | must | what needs proof |
| Reader | Fact and claim sheet | gives | claims with proof, showable uses, one message, offer, call |  |  |
| Fact and claim sheet | Director | gives | message, buyer, what may be said and shown | must | an idea on an unproven claim falls later |
| Product record | Director | gives | what can be shown, what will drift | must | an idea must live on the sides that exist |
| Order sheet | Director | the user gives, at the start | money limit, length | must | the size of the idea |
| Service sheet | Director | set up once | what clip models do badly, price per try | must | an idea that cannot be generated |
| Brand's things | Director | the user gives, at the start | tone, taboos | better | taste |
| Director | Concept | gives | three directions; one message each |  |  |
| Concept | Director | stops for approval | the chosen direction | must | all words come from it |
| Platform and ad rules sheet | Director | set up once | length of texts, notices | better | small print must fit |
| Director | Holding sheet (the whole) | gives | order of importance, what is locked |  |  |
| Director | Script | gives | numbered moments with claim numbers |  |  |
| Director | Post text | gives | post text |  |  |
| Claim check | Director | waits for another agent | the words are allowed | must | no plan on words that fall |
| Rights and money record | Director | **NEW: draws on one purse** | what is left | must | shots and tries are bought from one sum |
| Director | Shot plan | gives | one row per shot and its simpler way |  |  |
| Product check | Director | asks back | a shot that cannot be made true | must | the plan's row changes, nobody made a mistake |
| Claim check | Director | sent back by a reviewer | a line or shot that is not allowed | must | its maker is the director |
| Final watch | Director | sent back by a reviewer | the message was not understood | must | script or plan change |
| Cut | Director | asks back | voice longer than the pictures, or no good seconds | must | script or plan gives way |
| User's answers | Director | the user gives, asked without waiting | offer, buyer, brand words | better | he corrects an assumption |
| Script | Claim checker | gives | every line with its claim number | must | words are cheap to change now |
| Post text | Claim checker | gives | the text | must | same claims |
| Fact and claim sheet | Claim checker | gives | the claims with proof | must | what it compares with |
| Platform and ad rules sheet | Claim checker | set up once | rules of country and platform | must | a ban |
| Claim checker | Claim check | gives | pass, or change and why |  |  |
| Shot plan | Claim checker | gives | what is shown happening | must | a picture claims too |
| First and last pictures | Claim checker | gives | the pictures themselves | must | the model adds things |
| Finished versions, unchecked | Claim checker | needs a look or a listen first | every version | must | a short version can lose the condition |
| Frame and sound report | Claim checker | needs a look or a listen first | frames and heard words | must | it judges what is really there |
| Script | Voice maker | gives | words, speaker, how names are said | must | what is spoken |
| Claim check | Voice maker | waits for another agent | the words are allowed | must | a voice bought for a fallen line is lost |
| Service sheet | Voice maker | set up once | voice service, its terms for ads | must | which service |
| Rights and money record | Voice maker | **NEW: draws on one purse** | cents per line | must | paid |
| Voice maker | Voice | pays a service | sounds, word times, voice settings |  |  |
| Shot plan | Sound finder | gives | mood, length, events that sound | must | what to look for |
| Service sheet | Sound finder | set up once | sources whose licence names paid ads | must | rights |
| Brand's things | Sound finder | the user gives, at the start | a track of his own | better | saves the search |
| Sound finder | Music | **NEW: proposed now, paid after the yes** | a listening copy, hits, licence text, price |  |  |
| Sound finder | Sound effects | gives | files, tied to events |  |  |
| Rough film | Sound finder | stops for approval | the yes to this music | must | a licence is not given back |
| Rights and money record | Sound finder | **NEW: draws on one purse** | price of the track | must | paid |
| Sound finder | Music | pays a service | the clean track and its licence |  |  |
| Product photos | Picture maker | the user gives, at the start | the best photo per view | must | true pixels |
| Product record | Picture maker | gives | allowed angles, label | must | nothing invented |
| Shot plan | Picture maker | gives | views, person, look, actions per shot | must | what to make |
| Service sheet | Picture maker | set up once | which picture model | must | which service |
| Order sheet | Picture maker | the user gives, at the start | the yes to upload | must | his photos leave the PC |
| Rights and money record | Picture maker | **NEW: draws on one purse** | cents per picture | must | paid |
| Picture maker | Clean product pictures | pays a service | views, cut-outs |  |  |
| Picture maker | Reference person | pays a service | the sheet |  |  |
| Picture maker | Look and places | pays a service | backgrounds per place and angle |  |  |
| Product check | Picture maker | sent back by a reviewer | faults with cause: this picture, or the order | must | a bad still makes every take bad |
| Holding sheet (the whole) | Picture maker | gives | what is locked, rulings | better | he remakes only what was ruled |
| Claim check | Picture maker | sent back by a reviewer | a picture that shows what is not true | must | the model adds things |
| First and last pictures | Picture maker | **NEW: must match its neighbour** | the shot before and after | must | end of one must join the start of the next |
| Picture maker | First and last pictures | pays a service | per shot, per shape |  |  |
| Rough film | Picture maker | stops for approval | the yes, with the approved sum | must | clips are the dear part |
| Final watch | Picture maker | waits for another agent | his account of the rough film | must | the user should have it beside the film when he says yes |
| Cut | Picture maker | gives | real seconds per shot, from the voice | must | seconds are bought |
| Clips | Picture maker | asks back | refused or failed orders, with the reason | must | the order changes, not the maker |
| Shot plan | Picture maker | **NEW: simpler way when tries run out** | the simpler way of the row | must | after 4 takes the shot is made another way |
| Picture maker | Clip orders | gives | one order per shot |  |  |
| Order sheet | Clip maker | the user gives, at the start | the yes to upload, per service | must | pictures leave the PC |
| Clip orders | Clip maker | gives | the order, tries allowed | must | what to send |
| First and last pictures | Clip maker | gives | first and last picture | must | the clip starts from them |
| Rights and money record | Clip maker | **NEW: draws on one purse** | room for the next try | must | stops at the sum |
| Clip maker | Clips | pays a service | several takes per shot |  |  |
| Clip maker | Clips | **NEW: gone after some days** | files fetched at once; order number kept, never paid twice |  |  |
| Voice | Clip maker | gives | the finished line | must | lips follow the sound, so the sound is first |
| Clip maker | Talking shot | pays a service | clips with their words |  |  |
| Clip maker | Talking shot | **NEW: gone after some days** | files fetched at once |  |  |
| Clips | Frame and sound reader | needs a look or a listen first | every take | must | faults hide in the middle |
| Talking shot | Frame and sound reader | needs a look or a listen first | if there is one | better | lips |
| Frame and sound reader | Frame and sound report | gives | frames, sizes, transcript, loudness |  |  |
| Finished versions, unchecked | Frame and sound reader | needs a look or a listen first | every version | must | checked as it is, not as planned |
| Clean product pictures | Product eyes | split among a crew | each view | must | checked before it is copied into every shot |
| Product photos | Product eyes | **NEW: held against the original** | the original photos | must | never against another made picture |
| Product record | Product eyes | gives | label letters, size | must | what to compare |
| Reference person | Product eyes | split among a crew | the views of the sheet | must | one face |
| Product eyes | Product check | gives | pass or fail, second, cause |  |  |
| First and last pictures | Product eyes | split among a crew | each still | must | before money is spent on clips |
| Reference person | Product eyes | gives | the sheet | must | one face |
| Product eyes | Picture map | gives | boxes, empty areas, second of the action |  |  |
| Clips | Product eyes | split among a crew | all takes of one shot | must | one subagent per shot |
| Talking shot | Product eyes | split among a crew | all takes | better | as above |
| Frame and sound report | Product eyes | needs a look or a listen first | frames, beginning, middle and end | must | a model cannot watch a clip |
| Shot plan | Product eyes | gives | what should happen | must | the action happened |
| Finished versions, unchecked | Product eyes | split among a crew | each shape | must | a crop can cut the product |
| Script | Editor | gives | written words, moments | must | what stands where |
| Shot plan | Editor | gives | order, seconds from-to | must | the skeleton |
| Voice | Editor | gives | word times | must | the voice sets the lengths |
| First and last pictures | Editor | gives | the pictures | must | stand in for the clips |
| Clean product pictures | Editor | gives | the cut-out | must | the end card shows the real product |
| Picture map | Editor | gives | empty areas | must | words must not cover product or face |
| Product check | Editor | waits for another agent | passed stills only | must | no false product before the user |
| Claim check | Editor | waits for another agent | allowed pictures | must | as above |
| Music | Editor | gives | proposal and hits | must | cuts on hits |
| Platform and ad rules sheet | Editor | set up once | button areas | must | words stay visible |
| Brand's things | Editor | the user gives, at the start | logo, colours, font | better | end card and words |
| Holding sheet (the whole) | Editor | gives | what matters first, rulings | better | when a true take and a beautiful take disagree |
| Editor | Cut | gives | shots, seconds, tied words |  |  |
| Editor | Words and captions | tied to a word or event | texts tied to spoken words |  |  |
| Editor | End card | gives | in layers |  |  |
| Clips | Editor | **NEW: several tries, one kept** | all passed takes of a shot | must | quality is chosen, not ordered |
| Talking shot | Editor | **NEW: several tries, one kept** | as above | better | as above |
| Editor | Chosen takes | gives | take, in, out |  |  |
| Sound effects | Editor | tied to a word or event | sound tied to its event | better | slides with the shot |
| Order sheet | Editor | the user gives, at the start | which shapes and lengths | must | what to build |
| Frame and sound report | Editor | sent back by a reviewer | loudness, blank frames, words not heard | better | code finds these faults |
| Product check | Editor | sent back by a reviewer | a crop that cuts the product | must | it made the crop |
| Final watch | Editor | sent back by a reviewer | cut too fast, words unread | must | its own work |
| User's answers | Editor | **NEW: open blank** | address, end date, logo | must | the place is held empty; the final cannot leave with it |
| Editor | Mix | gives | levels |  |  |
| Editor | Shapes and lengths | gives | crop per shot and shape; what the short one drops |  |  |
| Cut | Builder | gives | the list of the cut | must | what to build |
| Words and captions | Builder | gives | texts, places | must | on the picture |
| End card | Builder | gives | the layers | must | last shot |
| First and last pictures | Builder | gives | files | must | picture |
| Voice | Builder | gives | files | must | sound |
| Music | Builder | gives | track | must | sound |
| Rights and money record | Builder | gives | price of the clips per shape | must | he approves the sum with the film |
| Builder | Rough film | gives | the film and the sum |  |  |
| Chosen takes | Builder | gives | files and seconds | must | picture |
| Mix | Builder | gives | levels | must | sound |
| Shapes and lengths | Builder | gives | crops | must | each file |
| Sound effects | Builder | gives | files | better | sound |
| Builder | Finished versions, unchecked | gives | all versions |  |  |
| Product check | Builder | waits for another agent | pass | must | nothing unchecked leaves |
| Claim check | Builder | waits for another agent | pass | must | as above |
| Final watch | Builder | waits for another agent | pass | must | as above |
| Rights and money record | Builder | waits for another agent | every used thing has a licence for paid ads | must | rights |
| Post text | Builder | gives | text | must | goes with the files |
| User's answers | Builder | **NEW: open blank** | no blank left open | must | an ad with an empty address |
| Builder | Final videos and cover | gives | files, cover, list of checks |  |  |
| Rough film | Stranger | needs a look or a listen first | film as frames and transcript | must | message faults are cheap here |
| Script | Stranger | **NEW: must not see** | nothing: he is kept blind | must | who knows the story understands every film |
| Concept | Stranger | **NEW: must not see** | nothing: he is kept blind | must | as above |
| Stranger | Final watch | gives | his account, then the faults |  |  |
| Finished versions, unchecked | Stranger | needs a look or a listen first | every version | must | each file is a new film |
| Frame and sound report | Stranger | needs a look or a listen first | frames, transcript, loudness | must | eyes and ears |
| Fact and claim sheet | Stranger | gives | message, offer, call; opened after his account is written | must | what should have been understood |
| Order sheet | Bookkeeper | the user gives, at the start | money limit | must | the purse |
| Service sheet | Bookkeeper | set up once | price per try | must | the sum |
| Bookkeeper | Rights and money record | gives | spent, left, price of the next step |  |  |
| Shot plan | Bookkeeper | gives | shots, way of making, shapes, tries | must | the sum he will approve |
| Rough film | Bookkeeper | stops for approval | the approved sum | must | not one cent above |
| Clip orders | Bookkeeper | gives | tries and prices | must | what each try takes |
| Music | Bookkeeper | gives | licence text | must | rights |
| Finished versions, unchecked | Bookkeeper | gives | what was really used | must | only used things need a licence |
| Clips | Bookkeeper | gives | price of every try, also refused ones | must | true total |
| Sound effects | Bookkeeper | gives | licence | must | rights |

**The three that matter most**
1. **Product photos to product eyes, held against the original.** Each made picture is copied into the next. Compared only with the one before, a small fault passes every check and grows.
2. **Rough film to clip orders, behind the yes.** Everything before it costs a few dollars; the clips are most of the money.
3. **Voice to cut to clip orders.** The spoken words set the seconds, and seconds of clip are what is bought. The voice therefore comes before the clips, not after.

## 5. The order

What the script that checks the data found (works in one line can run side by side; the yes of a gate comes before the line that names it):

| Line | Who works | After gate |
|---|---|---|
| 1 | Reader R1; Sheet keeper S1 |  |
| 2 | Bookkeeper A1; Reader R2 |  |
| 3 | Director D1 |  |
| 4 | Director D2 | G1 |
| 5 | Claim checker C1 |  |
| 6 | Director D3; Voice maker V1 |  |
| 7 | Bookkeeper A2; Sound finder N1; Picture maker P1; Picture maker P2 |  |
| 8 | Product eyes E1; Picture maker P3 |  |
| 9 | Picture maker P4 |  |
| 10 | Claim checker C2; Product eyes E2 |  |
| 11 | Editor T1 |  |
| 12 | Builder B1 |  |
| 13 | Sound finder N2; Stranger W1 | G2 |
| 14 | Picture maker P5 | G2 |
| 15 | Bookkeeper A3 | G2 |
| 16 | Clip maker K1; Clip maker K2 |  |
| 17 | Frame and sound reader M1 |  |
| 18 | Product eyes E3 |  |
| 19 | Editor T2 |  |
| 20 | Editor T3 |  |
| 21 | Builder B2 |  |
| 22 | Bookkeeper A4; Frame and sound reader M2 |  |
| 23 | Claim checker C3; Product eyes E4; Stranger W2 |  |
| 24 | Builder B3 |  |

- **Side by side:** voice, product pictures, person and the search for music, once the words are allowed and the plan stands. Clips of different shots. Checks of the finished versions.
- **Strictly after each other:** person, then places, then stills, then check, then rough film, then **yes**, then clips.
- **Stranger W1** in line 13 works before the yes of G2: his account is shown beside the rough film.
- **D4 (rulings)** has no place in the line: it runs only when somebody calls it.
- **Circles that were cut:** (a) plan and voice each wanted the other: the plan gives seconds "from-to", the voice comes, the first cut fixes them. (b) person and places: the plan describes both in words, then person, then places. (c) music and cut: music is proposed first with its hits, trimmed after the cut. (d) product pictures and plan: the product record already says which angles exist, so the plan comes first and only needed views are made.

## 6. Gates

| Gate | What he approves | How he can judge it | What a wrong yes costs |
|---|---|---|---|
| **G1 Concept** | one of three directions, with the one message and a rough cost | by reading three lines | script, plan, pictures: a few dollars and the time |
| **G2 Rough film** | the still pictures with the real voice, proposed music and words; and **the sum** for the clips, with square and wide priced apart | by watching and listening | the clips: about $6 to $30, more with separate wide takes; and the music licence |
| **G3 Final** | every version, with the list of what was checked and what was not | by watching once with sound on his phone | a wrong ad in public: a ban, or a wrong price. Nothing is uploaded by the workflow |

The script and the shot plan are no gates: the script is heard in the rough film, and a shot list cannot be judged by reading. The yes at G2 covers the pictures, not the movement, which nobody has seen yet; the rough film must say so. The stranger's account of the rough film is shown beside it. Silence is never a yes at a gate.

**Who may send back, how often, who ends it**

| Reviewer | Compares | With | Sends back to | Limit, and who ends it |
|---|---|---|---|---|
| Product eyes | pictures, takes, versions | original photos (and the person sheet) | picture maker; editor for a crop | stills 3 times (guess); clips 4 takes, of which one with a changed order; then the director takes the simpler way |
| Claim checker | words, pictures, versions | fact and claim sheet | director for words and shots; picture maker for a still | twice (guess); then the claim is dropped |
| Stranger | rough film, versions | what a stranger understands, then the message | director or editor | once per film (guess); then the user decides at the gate |

## 7. What the user is asked

**At the start, the work waits** (one short form)

| Question | What it saves | Without an answer |
|---|---|---|
| The photos: front, back, sides, label close, one in a hand | invented sides, wrong size | front only: other sides are never shown |
| Which product exactly, and how big? | wrong size in every shot | size is guessed **once**, in the product record; the product is then not shown in a hand |
| Most money for this ad? | overspending | nothing is paid |
| May your pictures be sent to outside services, and may a service train on them? | a breach that cannot be undone | nothing is sent. With "yes, but no training", services that train are left out: by the report that is Higgsfield and Runway, and Kling's own API remains (the terms of the others were not read) |

**At the start, the work goes on without it**

| Question | What it saves | Without an answer |
|---|---|---|
| Where will it run, which country, paid or not? | a wrong licence, shapes and rules | paid, on TikTok, Instagram and YouTube, strictest rules; the country must be known before G3 |
| Who buys it, and the one thing to say? | a wrong concept | guessed, and shown at G1 |
| Proof for each claim? | a banned ad | the claim is dropped |
| Which shapes and lengths? | versions nobody uses | three shapes of 15 seconds, one tall of 6 |

**In the middle, the work waits**

| Question | When | Without an answer |
|---|---|---|
| "The front cannot be used: please take this photo" | only if no photo of the front is usable | waits |
| The three gates | section 6 | waits |
| "The tries are used up: more money, or the simpler shot?" | during the clips | the simpler shot |

**Without waiting**

| Question | When | Without an answer |
|---|---|---|
| Offer, price, end date, exact address to order | after the claim sheet | open blank: no offer is shown; the address stays empty and the final cannot leave |
| Logo and font files | after the claim sheet | name in plain type, a free font |
| How do you say the name? | with the script | guessed; he hears it at G2 |
| One of three faces; one of three tracks | when they are made | nearest to the buyer; nearest to the concept; he sees and hears both at G2 |

**Silent assumptions that disagreed, and the one rule now**

| About | The cards assumed | Rule |
|---|---|---|
| Size of the product | reader guesses; checker guesses again; picture maker trusts the record | guessed once, in the record, marked as a guess |
| No answer on the storyboard | "director approves" / "I spend nothing" / "go on" | the work waits |
| No answer on the offer | "only what the brief says" / "no price" / "no offer" | no offer unless amount, conditions and end are known |
| Uploading | clip maker asks; most makers of still pictures upload without asking | asked once, before the first picture |
| A small fault in the product | "never on the label" / "good enough" | never on shape, label, logo or lid; the rest is the director's |
| Where it runs | "worldwide" / "social platforms" / "ask country" | see above |

## 8. Missing parts

Compared with the list at the end of the skill only after the walk. 9 components exist, 23 are missing, 6 not checked. The missing ones, put together where one part serves several (sizes are guesses):

| Component | What it must do | Tool, model or agent | Size |
|---|---|---|---|
| Product photos, brand's things, product record, clean product pictures, reference person, look and places, first and last pictures | pictures as a kind of resource that agents can look at and give, one state per picture | app part | large |
| The same, the making | send references and an order to a picture model, fetch the result; cut an object out of a photo | tool + outside picture model; picture maker agent | medium |
| Script, shot plan, clip orders, chosen takes | tables whose rows have their own state (waiting, made, passed, refused, dropped) and remember what they were made from | app part | large |
| Clips, talking shot | send, wait, fetch at once, keep order numbers, never pay twice, swap service | tool + outside clip and lip-sync models | medium |
| Rights and money record | limit, price before each step, one line per try, sum set aside at the yes, licence and proof per thing | tool and app part | medium |
| Product check, picture map | look at many frames beside the original photos; boxes and seconds | crew of subagents that can look | medium |
| Music | search or make music whose licence names paid ads; proposal first, bought after the yes | sound finder agent + outside source | medium |
| Service sheet, platform and ad rules sheet | read web pages, date each line, keep from ad to ad | agent that reads the web; a thing kept between videos | medium |
| Rough film | stills as shots under a voice, and the sum beside the film at the gate | tool; the gate must show a video and a sum | small once pictures exist |
| Shapes and lengths, finished versions, final videos | several shapes and lengths hanging on one cut; a change in the master flows to all; no final while a blank is open or a check failed | app part | large |

Not checked: user's answers, frame and sound report, cut, end card, mix, final watch.

## 9. The walk

**The video:** an insulated bottle with a flip lid, for a small shop. **Three flaws:** (1) three phone photos: a thumb covers half the label, the lid is closed in all, no size, no back; (2) the brief says "keeps cold 48 hours, 20% off", with no proof and no end date; (3) no address to order from, no logo, and no word about uploading his photos.

**From first to last, and where it broke**

| At | What happened | How the drawing was changed |
|---|---|---|
| Start | Nobody may send the photos out, yet the picture maker would have done so | The yes to upload and the money limit became required fields; the order sheet is a form, not free text |
| R1 | A cut-out with a thumb on it is useless, and end card, stills and checks all need it. Found only at P1, script and plan would be lost | The reader tests the photos first and stops with one exact request |
| R2 | "48 hours" has no proof: dropped. "20% off" has no end: no offer. Message becomes "one hand opens it", but no photo shows the lid open | The record says TOLD or UNKNOWN; an opening lid may be shown only if he sends a photo or describes it. This is asked with the thumb photo |
| D2, V1 | The voice was to be made as soon as the script existed; the claim check came later | Voice and plan wait for the claim check of the words |
| D3 | Size unknown | The row says "bottle on the table", not in a hand, unless he answers |
| P4 | Stills made from another made picture carried a changed lid onward | Product eyes always hold a picture against the original photo |
| T1 | The end card needs an address | New: the open blank. The place is held and shown as empty at G2 |
| N1 | The track would have been bought before he heard it | Proposed first, paid after the yes |
| B1 | A tall picture of a tall bottle cannot be cropped to wide | Each row of the plan says how each shape is made: crop, own still and own clip, or cut-out laid again. The sum at G2 shows the price of wide apart |
| E3 | The lid opens and shuts in the middle of a take; first and last picture are right | Frames all through the take, not only the ends |
| B3 | All checks passed, address still empty | The builder does not give the final while a blank is open |

**What happens at a change**

| Change | Made again | Kept |
|---|---|---|
| **Script late:** after the clips he gives "15% off until Sunday" | fact sheet line, the last moment of the script, its claim check, its voice line, its words, the end card, mix, versions, checks of those | concept, person, places, stills, clips, music. Cents. If the new line is longer than its shot: that shot's take is re-chosen, or ordered again |
| **Script late:** a new message instead | everything from the concept | product record, product pictures; the person if the buyer is the same |
| **One shot refused at G2** | its row, its still (last picture too), check, rough film; the neighbours are only looked at again for the join | all other stills, voice, person, places. The yes stays good for the parts he did not touch |
| **He refuses the person at G2** | person, the places if they no longer fit, every still with the person, perhaps the voice | product pictures, product-only stills, script, music |
| **Clip service down for an hour** | nothing. Order numbers are kept, so an order already sent is fetched later and not paid twice | sounds and music go on. After an hour (guess): another service from the sheet, if his yes covers it; orders not yet sent are rewritten for it |
| **He gives nothing where asked** | gates wait. Elsewhere the assumption of section 7 stands and is listed at G3 | an open address or country stops only the final |
| **Product eyes send shot 3 back twice** | first the order is changed (less movement, a last picture). Then the director rules: the real cut-out laid over an empty place, or a still with a slow move | all other shots. If the cause is the still, the still is made again and its takes are void. The verdict must therefore name the cause |
| **Claim checker sends back twice** | the line or shot is dropped | the rest |
| **New, better photos late** | product pictures, every still and clip that shows the product, end card, all their checks | words, voice, person, places, music |

After these changes the walk passes from start to end. Two things stay weak: a fault between two frames can be missed, and nobody but the user can judge if voice and music are pleasant.

## 10. New kinds of connection

| Kind | Where | Why no old kind fits |
|---|---|---|
| **Held against the original** | photos to product eyes | not just "reads": the first source is compared at every stage, skipping everything made between |
| **Draws on one purse** | money record to every paying agent | the thing shrinks with each reading, and side-by-side work competes for it |
| **Several tries, one kept** | clips to editor | many results for one item; the rest is thrown away on purpose |
| **Simpler way when tries run out** | plan to picture maker | a planned retreat that nobody has to invent under pressure |
| **Proposed now, paid after the yes** | sound finder to music | one thing in two states, with a gate between |
| **Open blank** | user's answers to editor and builder | work goes on with a hole; only the last step refuses it |
| **Must not see** | script and concept to stranger | a connection that forbids: the agent is only worth something if it does not know |
| **Must match its neighbour** | still to still | a dependency between rows of one thing |
| **Gone after some days** | clip maker to clips | the thing is deleted at the service, so fetching is part of making |

**What the logic could not say**
- **Which version was made from which.** "What must be made again" can only be answered if each picture, take and sound remembers what it was made from. This is a property of every connection, not a kind.
- **A yes for a part.** The yes at G2 stays good for the shots he did not change; a gate on a whole thing cannot say this.
- **An agent that is called, not started.** The director's rulings (D4) happen only when somebody disagrees.
- **Order inside one agent's reading.** The stranger opens the message only after writing his account.

## 11. The workflow as data

Sections 2, 3, 4 and the lines of section 5 are made from this list by a small script. It found: every component has a maker or comes from the user; no thing has two makers; no thing without a reader except the final videos; no circle among the connections that make a step wait.

```json
{"resources":[
{"id": "photos", "name": "Product photos", "class": "variable", "kind": "pictures", "gate": null},
{"id": "order", "name": "Order sheet", "class": "variable", "kind": "text", "gate": null},
{"id": "brand", "name": "Brand's things", "class": "variable", "kind": "pictures and text", "gate": null},
{"id": "answers", "name": "User's answers", "class": "variable", "kind": "text", "gate": null},
{"id": "services", "name": "Service sheet", "class": "fixed", "kind": "table", "gate": null},
{"id": "rules", "name": "Platform and ad rules sheet", "class": "fixed", "kind": "table", "gate": null},
{"id": "record", "name": "Product record", "class": "made", "kind": "text", "gate": null},
{"id": "claims", "name": "Fact and claim sheet", "class": "made", "kind": "text", "gate": null},
{"id": "directions", "name": "Concept", "class": "made", "kind": "text", "gate": "G1"},
{"id": "holding", "name": "Holding sheet (the whole)", "class": "made", "kind": "text", "gate": null},
{"id": "script", "name": "Script", "class": "made", "kind": "table", "gate": null},
{"id": "posttext", "name": "Post text", "class": "made", "kind": "text", "gate": null},
{"id": "plan", "name": "Shot plan", "class": "made", "kind": "table", "gate": null},
{"id": "product_pics", "name": "Clean product pictures", "class": "made", "kind": "pictures", "gate": null},
{"id": "person", "name": "Reference person", "class": "made", "kind": "picture", "gate": null},
{"id": "places", "name": "Look and places", "class": "made", "kind": "pictures", "gate": null},
{"id": "stills", "name": "First and last pictures", "class": "made", "kind": "pictures", "gate": null},
{"id": "orders", "name": "Clip orders", "class": "made", "kind": "table", "gate": null},
{"id": "clips", "name": "Clips", "class": "made", "kind": "clips", "gate": null},
{"id": "talking", "name": "Talking shot", "class": "made", "kind": "clips", "gate": null},
{"id": "voice", "name": "Voice", "class": "made", "kind": "sound", "gate": null},
{"id": "music", "name": "Music", "class": "made", "kind": "sound", "gate": null},
{"id": "sfx", "name": "Sound effects", "class": "made", "kind": "sound", "gate": null},
{"id": "measures", "name": "Frame and sound report", "class": "made", "kind": "pictures and text", "gate": null},
{"id": "verdicts", "name": "Product check", "class": "made", "kind": "table", "gate": null},
{"id": "map", "name": "Picture map", "class": "made", "kind": "table", "gate": null},
{"id": "claimcheck", "name": "Claim check", "class": "made", "kind": "text", "gate": null},
{"id": "chosen", "name": "Chosen takes", "class": "made", "kind": "table", "gate": null},
{"id": "cut", "name": "Cut", "class": "made", "kind": "change of the video", "gate": null},
{"id": "words", "name": "Words and captions", "class": "made", "kind": "change of the video", "gate": null},
{"id": "endcard", "name": "End card", "class": "made", "kind": "change of the video", "gate": null},
{"id": "mix", "name": "Mix", "class": "made", "kind": "change of the video", "gate": null},
{"id": "versions", "name": "Shapes and lengths", "class": "made", "kind": "change of the video", "gate": null},
{"id": "rough", "name": "Rough film", "class": "made", "kind": "video", "gate": "G2"},
{"id": "drafts", "name": "Finished versions, unchecked", "class": "made", "kind": "video", "gate": null},
{"id": "watch", "name": "Final watch", "class": "made", "kind": "text", "gate": null},
{"id": "money", "name": "Rights and money record", "class": "made", "kind": "table", "gate": null},
{"id": "finals", "name": "Final videos and cover", "class": "made", "kind": "video", "gate": "G3"}
],"agents":[
{"id": "keeper", "name": "Sheet keeper", "kind": "one model that reads web pages", "model": "Sonnet", "reviewer": false,"steps":[
  {"id": "S1", "works": "brings both sheets up to date (first ad: makes them; later: only lines older than a month, or after a surprise)", "reads": [{"thing": "order", "kind": "the user gives, at the start", "need": "must"}], "gives": [{"thing": "services", "kind": "set up once"}, {"thing": "rules", "kind": "set up once"}]}]},
{"id": "reader", "name": "Reader", "kind": "one model that can look", "model": "Opus", "reviewer": false,"steps":[
  {"id": "R1", "works": "reads the photos into the product record; stops if no photo of the front is usable", "reads": [{"thing": "photos", "kind": "the user gives, at the start", "need": "must"}, {"thing": "order", "kind": "the user gives, at the start", "need": "must"}, {"thing": "answers", "kind": "the user gives, asked in the middle", "need": "better", "waits": false}], "gives": [{"thing": "record", "kind": "gives"}]},
  {"id": "R2", "works": "writes the fact and claim sheet; lists the open blanks", "reads": [{"thing": "record", "kind": "gives", "need": "must"}, {"thing": "rules", "kind": "set up once", "need": "must"}, {"thing": "order", "kind": "the user gives, at the start", "need": "must"}], "gives": [{"thing": "claims", "kind": "gives"}]}]},
{"id": "director", "name": "Director", "kind": "one model", "model": "Opus", "reviewer": false,"steps":[
  {"id": "D1", "works": "the concept: three directions with a rough cost", "reads": [{"thing": "claims", "kind": "gives", "need": "must"}, {"thing": "record", "kind": "gives", "need": "must"}, {"thing": "order", "kind": "the user gives, at the start", "need": "must"}, {"thing": "services", "kind": "set up once", "need": "must"}, {"thing": "brand", "kind": "the user gives, at the start", "need": "better"}], "gives": [{"thing": "directions", "kind": "gives"}]},
  {"id": "D2", "works": "after the yes: the holding sheet, the script, the post text", "after": "G1", "reads": [{"thing": "directions", "kind": "stops for approval", "need": "must"}, {"thing": "claims", "kind": "gives", "need": "must"}, {"thing": "rules", "kind": "set up once", "need": "better"}], "gives": [{"thing": "holding", "kind": "gives"}, {"thing": "script", "kind": "gives"}, {"thing": "posttext", "kind": "gives"}]},
  {"id": "D3", "works": "the shot plan, with the look, the person, the music and the sounds in words", "reads": [{"thing": "script", "kind": "gives", "need": "must"}, {"thing": "claimcheck", "from_step": "C1", "kind": "waits for another agent", "need": "must"}, {"thing": "record", "kind": "gives", "need": "must"}, {"thing": "services", "kind": "set up once", "need": "must"}, {"thing": "claims", "kind": "gives", "need": "must"}, {"thing": "money", "from_step": "A1", "kind": "draws on one purse", "need": "must"}], "gives": [{"thing": "plan", "kind": "gives"}]},
  {"id": "D4", "works": "rulings, only when called: go, redo, simpler, drop, ask the user; changes a row of the plan", "reads": [{"thing": "verdicts", "kind": "asks back", "need": "must", "waits": false}, {"thing": "claimcheck", "kind": "sent back by a reviewer", "need": "must", "waits": false}, {"thing": "watch", "kind": "sent back by a reviewer", "need": "must", "waits": false}, {"thing": "money", "kind": "draws on one purse", "need": "must", "waits": false}, {"thing": "cut", "kind": "asks back", "need": "must", "waits": false}, {"thing": "answers", "kind": "the user gives, asked without waiting", "need": "better", "waits": false}], "gives": [{"thing": "holding", "kind": "gives"}, {"thing": "plan", "kind": "gives"}, {"thing": "script", "kind": "gives"}]}]},
{"id": "claimer", "name": "Claim checker", "kind": "one model that can look", "model": "Opus", "reviewer": true,"steps":[
  {"id": "C1", "works": "words against the claim sheet, before anything is paid", "reads": [{"thing": "script", "kind": "gives", "need": "must"}, {"thing": "posttext", "kind": "gives", "need": "must"}, {"thing": "claims", "kind": "gives", "need": "must"}, {"thing": "rules", "kind": "set up once", "need": "must"}], "gives": [{"thing": "claimcheck", "kind": "gives"}]},
  {"id": "C2", "works": "pictures against the claim sheet, before the rough film", "reads": [{"thing": "plan", "kind": "gives", "need": "must"}, {"thing": "stills", "kind": "gives", "need": "must"}, {"thing": "claims", "kind": "gives", "need": "must"}], "gives": [{"thing": "claimcheck", "kind": "gives"}]},
  {"id": "C3", "works": "the built versions against the claim sheet", "reads": [{"thing": "drafts", "kind": "needs a look or a listen first", "need": "must"}, {"thing": "measures", "from_step": "M2", "kind": "needs a look or a listen first", "need": "must"}, {"thing": "claims", "kind": "gives", "need": "must"}], "gives": [{"thing": "claimcheck", "kind": "gives"}]}]},
{"id": "voicer", "name": "Voice maker", "kind": "a tool that calls a voice service", "model": "voice model (Google or ElevenLabs kind)", "reviewer": false, "tool": "a tool that calls a voice service","steps":[
  {"id": "V1", "works": "one sound per line with word times; only changed lines again", "reads": [{"thing": "script", "kind": "gives", "need": "must"}, {"thing": "claimcheck", "from_step": "C1", "kind": "waits for another agent", "need": "must"}, {"thing": "services", "kind": "set up once", "need": "must"}, {"thing": "money", "from_step": "A1", "kind": "draws on one purse", "need": "must"}], "gives": [{"thing": "voice", "kind": "pays a service"}]}]},
{"id": "sounder", "name": "Sound finder", "kind": "one model with a search tool in licensed sources", "model": "Sonnet; licensed library, or a music model", "reviewer": false,"steps":[
  {"id": "N1", "works": "proposes music with its hits; finds the sound of each event", "reads": [{"thing": "plan", "kind": "gives", "need": "must"}, {"thing": "services", "kind": "set up once", "need": "must"}, {"thing": "brand", "kind": "the user gives, at the start", "need": "better"}], "gives": [{"thing": "music", "kind": "proposed now, paid after the yes"}, {"thing": "sfx", "kind": "gives"}]},
  {"id": "N2", "works": "after the yes: buys the licence, hands over the clean track", "after": "G2", "reads": [{"thing": "rough", "kind": "stops for approval", "need": "must"}, {"thing": "money", "kind": "draws on one purse", "need": "must", "waits": false}], "gives": [{"thing": "music", "kind": "pays a service"}]}]},
{"id": "picturer", "name": "Picture maker", "kind": "one model that orders from a picture model and looks at what comes", "model": "Opus; picture model that takes reference pictures (Nano Banana, GPT Image, Soul kind), cut-out tool", "reviewer": false,"steps":[
  {"id": "P1", "works": "clean product pictures and cut-outs of the views the plan needs", "reads": [{"thing": "photos", "kind": "the user gives, at the start", "need": "must"}, {"thing": "record", "kind": "gives", "need": "must"}, {"thing": "plan", "kind": "gives", "need": "must"}, {"thing": "services", "kind": "set up once", "need": "must"}, {"thing": "order", "kind": "the user gives, at the start", "need": "must"}, {"thing": "money", "from_step": "A1", "kind": "draws on one purse", "need": "must"}], "gives": [{"thing": "product_pics", "kind": "pays a service"}]},
  {"id": "P2", "works": "the reference person", "reads": [{"thing": "plan", "kind": "gives", "need": "must"}, {"thing": "services", "kind": "set up once", "need": "must"}], "gives": [{"thing": "person", "kind": "pays a service"}]},
  {"id": "P3", "works": "the places, made to fit the person", "reads": [{"thing": "person", "kind": "gives", "need": "must"}, {"thing": "plan", "kind": "gives", "need": "must"}], "gives": [{"thing": "places", "kind": "pays a service"}]},
  {"id": "P4", "works": "first and last pictures of each shot", "reads": [{"thing": "product_pics", "kind": "gives", "need": "must"}, {"thing": "person", "kind": "gives", "need": "must"}, {"thing": "places", "kind": "gives", "need": "must"}, {"thing": "verdicts", "from_step": "E1", "kind": "sent back by a reviewer", "need": "must"}, {"thing": "holding", "kind": "gives", "need": "better"}, {"thing": "claimcheck", "kind": "sent back by a reviewer", "need": "must", "waits": false}, {"thing": "stills", "kind": "must match its neighbour", "need": "must", "waits": false}], "gives": [{"thing": "stills", "kind": "pays a service"}]},
  {"id": "P5", "works": "after the yes: the clip orders; after a fault, a changed order", "after": "G2", "reads": [{"thing": "rough", "kind": "stops for approval", "need": "must"}, {"thing": "watch", "from_step": "W1", "kind": "waits for another agent", "need": "must"}, {"thing": "services", "kind": "set up once", "need": "must"}, {"thing": "cut", "from_step": "T1", "kind": "gives", "need": "must"}, {"thing": "money", "kind": "draws on one purse", "need": "must", "waits": false}, {"thing": "verdicts", "kind": "sent back by a reviewer", "need": "must", "waits": false}, {"thing": "clips", "kind": "asks back", "need": "must", "waits": false}, {"thing": "plan", "kind": "simpler way when tries run out", "need": "must", "waits": false}], "gives": [{"thing": "orders", "kind": "gives"}]}]},
{"id": "clipper", "name": "Clip maker", "kind": "a tool that calls a clip model: sends, waits, fetches", "model": "clip model with first and last picture (Kling, Seedance, Veo kind) alone or through Higgsfield or Runway; lip-sync model", "reviewer": false, "tool": "a tool that calls a clip model: sends, waits, fetches","steps":[
  {"id": "K1", "works": "the silent takes", "reads": [{"thing": "order", "kind": "the user gives, at the start", "need": "must"}, {"thing": "orders", "kind": "gives", "need": "must"}, {"thing": "stills", "kind": "gives", "need": "must"}, {"thing": "money", "from_step": "A3", "kind": "draws on one purse", "need": "must"}], "gives": [{"thing": "clips", "kind": "pays a service"}, {"thing": "clips", "kind": "gone after some days"}]},
  {"id": "K2", "works": "the talking shots", "reads": [{"thing": "orders", "kind": "gives", "need": "must"}, {"thing": "money", "from_step": "A3", "kind": "draws on one purse", "need": "must"}, {"thing": "voice", "kind": "gives", "need": "must"}, {"thing": "stills", "kind": "gives", "need": "must"}], "gives": [{"thing": "talking", "kind": "pays a service"}, {"thing": "talking", "kind": "gone after some days"}]}]},
{"id": "measurer", "name": "Frame and sound reader", "kind": "a tool", "model": "code; speech-to-text model", "reviewer": false, "tool": "a tool","steps":[
  {"id": "M1", "works": "frames all through every take", "reads": [{"thing": "clips", "kind": "needs a look or a listen first", "need": "must"}, {"thing": "talking", "kind": "needs a look or a listen first", "need": "better"}], "gives": [{"thing": "measures", "kind": "gives"}]},
  {"id": "M2", "works": "frames, transcript and loudness of every version", "reads": [{"thing": "drafts", "kind": "needs a look or a listen first", "need": "must"}], "gives": [{"thing": "measures", "kind": "gives"}]}]},
{"id": "eyes", "name": "Product eyes", "kind": "a crew: one subagent per picture or shot, each with the original photos", "model": "Sonnet, can look", "reviewer": true, "crew": "a crew: one subagent per picture or shot, each with the original photos","steps":[
  {"id": "E1", "works": "clean product pictures and person sheet", "reads": [{"thing": "product_pics", "kind": "split among a crew", "need": "must"}, {"thing": "photos", "kind": "held against the original", "need": "must"}, {"thing": "record", "kind": "gives", "need": "must"}, {"thing": "person", "kind": "split among a crew", "need": "must"}], "gives": [{"thing": "verdicts", "kind": "gives"}]},
  {"id": "E2", "works": "every still, and its map", "reads": [{"thing": "stills", "kind": "split among a crew", "need": "must"}, {"thing": "photos", "kind": "held against the original", "need": "must"}, {"thing": "person", "kind": "gives", "need": "must"}], "gives": [{"thing": "verdicts", "kind": "gives"}, {"thing": "map", "kind": "gives"}]},
  {"id": "E3", "works": "every take, and the map of the good ones", "reads": [{"thing": "clips", "kind": "split among a crew", "need": "must"}, {"thing": "talking", "kind": "split among a crew", "need": "better"}, {"thing": "measures", "from_step": "M1", "kind": "needs a look or a listen first", "need": "must"}, {"thing": "photos", "kind": "held against the original", "need": "must"}, {"thing": "plan", "kind": "gives", "need": "must"}], "gives": [{"thing": "verdicts", "kind": "gives"}, {"thing": "map", "kind": "gives"}]},
  {"id": "E4", "works": "every version after cropping", "reads": [{"thing": "drafts", "kind": "split among a crew", "need": "must"}, {"thing": "measures", "from_step": "M2", "kind": "needs a look or a listen first", "need": "must"}], "gives": [{"thing": "verdicts", "kind": "gives"}]}]},
{"id": "editor", "name": "Editor", "kind": "one model", "model": "Opus", "reviewer": false,"steps":[
  {"id": "T1", "works": "the cut over the stills, the words, the end card; sets the real seconds", "reads": [{"thing": "script", "kind": "gives", "need": "must"}, {"thing": "plan", "kind": "gives", "need": "must"}, {"thing": "voice", "kind": "gives", "need": "must"}, {"thing": "stills", "kind": "gives", "need": "must"}, {"thing": "product_pics", "kind": "gives", "need": "must"}, {"thing": "map", "from_step": "E2", "kind": "gives", "need": "must"}, {"thing": "verdicts", "from_step": "E2", "kind": "waits for another agent", "need": "must"}, {"thing": "claimcheck", "from_step": "C2", "kind": "waits for another agent", "need": "must"}, {"thing": "music", "from_step": "N1", "kind": "gives", "need": "better"}, {"thing": "rules", "kind": "set up once", "need": "must"}, {"thing": "brand", "kind": "the user gives, at the start", "need": "better"}, {"thing": "holding", "kind": "gives", "need": "better"}], "gives": [{"thing": "cut", "kind": "gives"}, {"thing": "words", "kind": "tied to a word or event"}, {"thing": "endcard", "kind": "gives"}]},
  {"id": "T2", "works": "picks the take and its seconds", "reads": [{"thing": "clips", "kind": "several tries, one kept", "need": "must"}, {"thing": "talking", "kind": "several tries, one kept", "need": "better"}, {"thing": "verdicts", "from_step": "E3", "kind": "waits for another agent", "need": "must"}, {"thing": "map", "from_step": "E3", "kind": "gives", "need": "must"}], "gives": [{"thing": "chosen", "kind": "gives"}]},
  {"id": "T3", "works": "the final cut, words moved, sounds placed, mix, shapes and lengths, cover", "reads": [{"thing": "chosen", "kind": "gives", "need": "must"}, {"thing": "music", "from_step": "N2", "kind": "gives", "need": "must"}, {"thing": "sfx", "kind": "tied to a word or event", "need": "better"}, {"thing": "order", "kind": "the user gives, at the start", "need": "must"}, {"thing": "measures", "kind": "sent back by a reviewer", "need": "better", "waits": false}, {"thing": "verdicts", "kind": "sent back by a reviewer", "need": "must", "waits": false}, {"thing": "watch", "kind": "sent back by a reviewer", "need": "must", "waits": false}, {"thing": "answers", "kind": "open blank", "need": "must", "waits": false}], "gives": [{"thing": "cut", "kind": "gives"}, {"thing": "words", "kind": "tied to a word or event"}, {"thing": "endcard", "kind": "gives"}, {"thing": "mix", "kind": "gives"}, {"thing": "versions", "kind": "gives"}]}]},
{"id": "builder", "name": "Builder", "kind": "a tool", "model": "code (renders the video)", "reviewer": false, "tool": "a tool","steps":[
  {"id": "B1", "works": "builds the rough film and writes the sum beside it", "reads": [{"thing": "cut", "from_step": "T1", "kind": "gives", "need": "must"}, {"thing": "words", "from_step": "T1", "kind": "gives", "need": "must"}, {"thing": "endcard", "from_step": "T1", "kind": "gives", "need": "must"}, {"thing": "stills", "kind": "gives", "need": "must"}, {"thing": "voice", "kind": "gives", "need": "must"}, {"thing": "music", "from_step": "N1", "kind": "gives", "need": "better"}, {"thing": "money", "from_step": "A2", "kind": "gives", "need": "must"}], "gives": [{"thing": "rough", "kind": "gives"}]},
  {"id": "B2", "works": "builds every version", "reads": [{"thing": "cut", "from_step": "T3", "kind": "gives", "need": "must"}, {"thing": "chosen", "kind": "gives", "need": "must"}, {"thing": "mix", "kind": "gives", "need": "must"}, {"thing": "versions", "kind": "gives", "need": "must"}, {"thing": "sfx", "kind": "gives", "need": "better"}, {"thing": "music", "from_step": "N2", "kind": "gives", "need": "must"}], "gives": [{"thing": "drafts", "kind": "gives"}]},
  {"id": "B3", "works": "when every check has passed and no blank is open: the files to hand over", "reads": [{"thing": "drafts", "kind": "gives", "need": "must"}, {"thing": "verdicts", "from_step": "E4", "kind": "waits for another agent", "need": "must"}, {"thing": "claimcheck", "from_step": "C3", "kind": "waits for another agent", "need": "must"}, {"thing": "watch", "from_step": "W2", "kind": "waits for another agent", "need": "must"}, {"thing": "money", "from_step": "A4", "kind": "waits for another agent", "need": "must"}, {"thing": "posttext", "kind": "gives", "need": "must"}, {"thing": "answers", "kind": "open blank", "need": "must"}], "gives": [{"thing": "finals", "kind": "gives"}]}]},
{"id": "stranger", "name": "Stranger", "kind": "one model that can look; starts fresh each time", "model": "Sonnet", "reviewer": true,"steps":[
  {"id": "W1", "works": "watches the rough film and tells what it understood", "reads": [{"thing": "rough", "kind": "needs a look or a listen first", "need": "must"}, {"thing": "script", "kind": "must not see", "need": "must", "waits": false}, {"thing": "directions", "kind": "must not see", "need": "must", "waits": false}], "gives": [{"thing": "watch", "kind": "gives"}]},
  {"id": "W2", "works": "the same on every version; only then reads the message and the call and compares", "reads": [{"thing": "drafts", "kind": "needs a look or a listen first", "need": "must"}, {"thing": "measures", "from_step": "M2", "kind": "needs a look or a listen first", "need": "must"}, {"thing": "claims", "kind": "gives", "need": "must"}], "gives": [{"thing": "watch", "kind": "gives"}]}]},
{"id": "books", "name": "Bookkeeper", "kind": "a tool", "model": "code", "reviewer": false, "tool": "a tool","steps":[
  {"id": "A1", "works": "opens the record with the limit and the prices", "reads": [{"thing": "order", "kind": "the user gives, at the start", "need": "must"}, {"thing": "services", "kind": "set up once", "need": "must"}], "gives": [{"thing": "money", "kind": "gives"}]},
  {"id": "A2", "works": "prices the plan, with the wide and square shapes as separate sums", "reads": [{"thing": "plan", "kind": "gives", "need": "must"}, {"thing": "services", "kind": "set up once", "need": "must"}], "gives": [{"thing": "money", "kind": "gives"}]},
  {"id": "A3", "works": "sets the approved sum aside for the clips", "after": "G2", "reads": [{"thing": "rough", "kind": "stops for approval", "need": "must"}, {"thing": "orders", "kind": "gives", "need": "must"}], "gives": [{"thing": "money", "kind": "gives"}]},
  {"id": "A4", "works": "closes the record: licence and proof of everything in the versions", "reads": [{"thing": "music", "from_step": "N2", "kind": "gives", "need": "must"}, {"thing": "drafts", "kind": "gives", "need": "must"}, {"thing": "clips", "kind": "gives", "need": "must"}, {"thing": "sfx", "kind": "gives", "need": "must"}], "gives": [{"thing": "money", "kind": "gives"}]}]}
]}
```
