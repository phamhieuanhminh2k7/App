# Wrong turns, as types (2D explainer animation)

1. **A stale picture passed for the new one.** The drawing program stopped with an error, and the old `look.jpg` from the run before was opened and looked at.
   *Noticed:* only because the old faults were still in it. *Cost:* one round. *Type:* a failed step leaves the last good result lying where the new one is expected. *Prevents it:* the tool deletes its old output before it starts; done in `film.mjs`.
2. **A helper function used the shared "current path" of the pen.** Shading inside a shape replaced the shape's outline, so every shape got a big stray rectangle.
   *Noticed:* at the first look. *Cost:* small. *Type:* one step silently changes a hidden state the next step relies on. *Prevents it:* each step keeps its own copy (Path2D); look at the smallest test before building on it.
3. **The check said "nothing found" about a picture with stray boxes, angry faces meant to be worried, and an empty lower third.**
   *Noticed:* by looking. *Type:* a check that finds nothing is read as "good", though it never tested that fault. *Prevents it:* the check's own words now say what it cannot see; one more test (bare strip) was added.
4. **A sign was turned round: "worried" was drawn as "angry".** *Noticed:* by looking. *Type:* a word and its number disagree; code runs well with either sign. *Prevents it:* a sheet with every named state beside its name, before anybody uses the names.
