THE VIDEO
Upright Short, 1080x1920. The picture lies in a band 1080 wide x 1137 high; x, y below are pixels of that band (0,0 top left). The recording is about 1920x1080; `view` and `crop` use the recording's own pixels.
You work with the tool `edit` (a list of calls; all happen or none) and `look` (see moments). Times hang on words, never on bare seconds: "line_04.start", "line_04.end + 0.1", "line_04.say(four Engineers).start" (words exactly as in the line; if they come twice: say(White #2)).

SHOTS are added to the track "picture". Each lasts until the next one starts, so leave no hole. Every shot shows what the words say at that moment. A new shot about every 2 seconds, at a new thought in the words; none longer than 4 s; never two almost equal shots in a row.
1. Game footage with a slow camera move. view = [when 0..1, x, y, zoom]; x,y is the point in the middle; zoom 1 = whole height, 1.2-1.5 normal, 1.8-2.6 close. Footage speed must stay between 0.5 and 1.5 (seconds of footage / seconds of the shot); to show one instant use "source": {"hold": 214.9}. So a shot of 2 s needs at least 1 s of footage.
What the camera sees at zoom z: 1024/z pixels wide and 1080/z high around x,y (zoom 1.4: 730 x 770). Everybody the words name must be inside with their whole name tag: check it with these numbers. The middle cannot go nearer to the edge than half of that. The task list and menu buttons sit in the top left and bottom right corners of the recording: keep them out by zooming in.
{"do":"add","to":"picture","kind":"clip","id":"brown_leaves","start":"line_06.start","resource":"recording","source":{"from":39.0,"to":39.9},"view":[[0,960,560,1.25],[1,930,600,1.45]]}
2. Chat lines, cut out alone on a blurred copy. Regions chat_1..chat_5 (others' lines) and my_chat_2..my_chat_5 (the owner's own lines, further right) are the usual rows; the rows move when the chat scrolls, so look at the recording at that second first and give the crop as [left, top, right, bottom] if no region fits exactly. A bubble is about 988 x 130.
{"do":"add","to":"picture","kind":"scene","id":"coral_says","style":"chat","start":"line_09.say(Coral typed).start","parts":[{"id":"coral_bubble","kind":"cutout","style":"bubble","resource":"recording","source":{"hold":60.2},"crop":"chat_4"}]}
Several lines one under the other: several parts, the later ones with their own "start" on their word.
3. A piece of a screen on blur: style "on_blur" with one cutout. These crops are tried and right; use them as they are:
- the meeting banner ("Dead body reported", "Emergency meeting"): style "banner", crop "banner", source {"from": its second, "to": +1}.
- the screen with DEAD and the reporter's card: style "screen", crop "dead_screen". The role screen at the start: style "screen", crop "role_screen" (who is who) or "my_role" (Your role is ...).
- all vote cards with the results: style "screen", crop "grid". One vote card: style "card", crop "card_RC" (R = row 1 to 5 from the top, C = column 1 to 3 from the left: card_21 is row 2, left). Look at the recording at that second to see who is in which card. Two or three cards under each other: style "small_card" with "width": 780 and "place": {"x": 600, "y": 290} (then y 500, y 710).
{"do":"add","to":"picture","kind":"scene","id":"lime_card","style":"on_blur","start":"line_09.say(because of the name).start","parts":[{"id":"lime_card_cut","kind":"cutout","style":"card","resource":"recording","source":{"hold":97.5},"crop":"card_32"}]}
- Screens that fill the whole picture are plain game shots, not cutouts: "X was An Impostor", "No one was ejected", Victory, Defeat, SHHHHHHH. Middle of the screen, a little closer: "view":[[0,957,555,1.25],[1,957,555,1.45]].
4. A made-up scene, only for what the footage cannot show:
{"do":"add","to":"picture","kind":"scene","id":"alibi","style":"made_up","made_up":true,"start":"line_15.start","background":{"glow":[30,36,60],"strength":0.5},"parts":[{"id":"alibi_black","kind":"image","resource":"crewmate","recolor":"black","height":320,"place":{"x":330,"y":760}},{"id":"alibi_coral","kind":"image","resource":"crewmate","recolor":"coral","height":320,"faces":"left","place":{"x":750,"y":760}}]}
A crewmate stands on its x, y. crewmate_body = fallen, crewmate_ejected = drifting. Moving: "changes":[{"at":"alibi.start","over":0.8,"set":{"x":1000}}]; fading: "set":{"opacity":0}.
5. "We have to go back to the beginning" and the like: a fast rewind, the only shot that may run backwards: "source":{"from":42,"to":18},"effects":[{"type":"rewind"}], then the first picture of the game.
6. When the same kind of picture came twice (chat, chat), make the third one different: the player who said it, a close-up, the place.
7. A cut is plain unless the task asks for more. A transition is the later shot's "enter", half before and half after the cut: {"how":"whip","from":"left","length":0.25} (also push, slide, zoom, wipe, iris, dissolve). At most one in four cuts.
EXTRAS on a shot (to = the shot's id): a sticker {"do":"add","to":"my_eyes","kind":"image","id":"eye","style":"sticker","resource":"pic_eye","height":250,"place":{"x":540,"y":250},"start":"my_eyes.start + 0.06"}; a number stuck to it: kind "text", style "heading", "text":"16 s","size":105,"place":{"on":"eye","dx":150,"dy":4}. A whole-shot effect: "effects":[{"type":"rewind"}] (also shake, flash, dim, edges, grey, drained, glitch, grade, vignette, motion_blur).

THE OWNER'S TASTE (binding)
- Pictures come from the game or the resources. No drawn lines, crosses, arrows or bars; no yellow or red words; no emoji; at most white words.
- Menus, votes, notes and chat are never a plain game shot (the sides are cut off): always a cutout.
- Every sentence shows what it names: the player, the place, the chat line. A name in the words = that player visible.
- No rude chat lines in the picture.
- Ids are short and say what is seen: brown_leaves, lime_card.
