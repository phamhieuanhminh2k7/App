# What is a reference video made of? The one form it is written in

**The answer.** Every reference becomes one short page of data in exactly this form. The words in the lists marked FIXED are the same words the catalogue's cards use, so the two can be laid beside each other by a cheap agent, or by plain code. Everything that fits no fixed word is written as `other: ...` and is never dropped.

**How sure.** The form was used on 20 videos (`HOW IT CHOOSES.md`). It says what is seen and measured; what it cannot see is listed in it (`not_sure`).

```json
{"one_line": "what a viewer would call this video, 25 words at most, without its subject's name",
 "subject": "what it is about, 8 words",
 "main_picture": {"made_of": "FIXED A", "what": "what one sees there", "share": 0.6},
 "other_pictures": [{"made_of": "FIXED A", "what": "...", "share": 0.3, "when": "at which sentences or moments it comes"}],
 "speaks": {"who": "FIXED B", "how": "words a minute, tone, pauses"},
 "story_in": "FIXED C",
 "layers": [{"kind": "FIXED D", "what": "...", "look": "letters, colours, ground, size, place", "when": "always / seconds / on what", "moves": "how it comes and goes", "seen_at": [4, 21],
             "had_to_exist": "what must have been there for this layer", "comes_from": "user | agent | code"}],
 "rhythm": {"cuts": "how many, how long a picture stays", "cut_on": "words / breaths / the hand's move / a beat / nothing seen", "still_or_moving": "..."},
 "sound": "voice, place, music, sounds: by the levels only",
 "opening": "the first 3 seconds", "ending": "the last 3 seconds",
 "never": ["what one would expect in such a video and is not there"],
 "user_gives": ["what only the maker can give for the NEXT video of this kind"],
 "not_sure": ["what stills and numbers cannot tell"]}
```

| | The fixed words |
|---|---|
| **A** picture | filmed person talking · filmed hands or a thing · filmed places, animals or a body moving · screen recording · game picture · drawn charts · drawn figures and objects · map or globe · large words alone · other people's clips or photos |
| **B** who speaks | the filmed person · several people · narrator nobody sees · nobody |
| **C** the story is in | words · hands · what is seen |
| **D** layers | captions · title · lasting banner · written line nobody says · label or tag · number · chart · map · drawing · words as picture · page or source · cutaway · zoom or push · freeze or magnifier · pointer or box · counter or clock · sticker or emoji · music · sound effects |

- **captions** = the spoken words, written while they are said. **written line nobody says** = words on the picture that nobody speaks. **words as picture** = for a moment the spoken words, huge on a plain ground, take the whole picture. **cutaway** = another filmed picture while the voice goes on. **lasting banner** = something that stays nearly the whole video.
- **the filmed person** = whoever speaks while filming: also when one sees only the hands, or when they stand behind the camera. **narrator nobody sees** = a voice made or laid on afterwards, over pictures that are not its own recording. When it cannot be told, say so in not_sure.
- A person's talk with many other pictures over it is **filmed person talking** when the talk carries the video, even if the other pictures fill more seconds: those are cutaways.
- A thing that belongs to the filmed place (a clock on an oven, a sign on a wall) is no layer. It is only a layer when somebody laid it on afterwards.
- For every layer one asks down to the ground: what had to exist for it to be there, and who can give that: only the user, an agent that thinks, or code.
