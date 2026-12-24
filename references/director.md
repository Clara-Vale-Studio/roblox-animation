# Directing a project

Use projects/echo as the complete example. The two files script.txt and plan.txt have one corresponding beat per line. The build converts word indices into frames at 30 fps. Keep each shot near 0.8–2 seconds. When timing is uncertain inspect words.json before adjusting shot boundaries.

A shot line has place, character, face, clip, camera distance, and optional held object. Append a vertical bar, a zero-based word offset and another shot to cut inside a sentence. Keep offsets increasing. Example for “She handed me a ticket with two boxes.”

    bus driver dotSmile offer 13 ticket | 5 ticket

Available single-character locations include stop (snowy shopfront), bus (vehicle behind actor), glass (actor in bus), home, window, fireStreet, waterStreet, fireCourtyard, waterCourtyard, kitchen and nightField. Test framing in each location. A distance of 7 is a tight portrait, 10 a medium and 14 a full figure. Use close framing selectively. The 540×960 frame is narrow. Stage a two-shot at distance 18 or more. Avoid a prop in front of a face.

Character keys default to june, lucy, granny, gran, driver, driver2. The second driver key is the bare-headed look. Define new keys with cast.json following references/catalogue.md. In this revision bob is a layered bob with a gold clip, curly is a silver bun, and beanie is a peaked driver's cap. Change costumes and hair deliberately for other roles.

In addition to the catalogue, faces include tear and stunned. Gestures include look, deny, nod, recoil, plead, sob, hold, knock, offer and hug. Objects include ticket, tickets, photo, pencil, coat and hat. Use offer for showing objects. For a close insert use one of the following single-token shots.

- sign, ticket, cross, photo, clock, coat
- run, arrival, drive, stopwide, buswide, fullwide, full
- twins, girls or pair with an optional face, or hug for the reunion

These presets are specific to the Last Bus world. The sign, ticket and photo have story-specific art. Change their artwork in src/engine/sets/borough.ts before using another premise. For generic interaction use the actor array of a custom story.json with --custom-shots. Path travel, actor size, elevation, prop, talk and facial keys can be supplied independently.

direction.json arrays refer to zero-based nonempty script lines. day selects exterior daylight. whip adds fast camera landings and a recorded whoosh. shake adds an impact. bell, burst, riser and knock cue recorded effects. indoorInsert, indoorGirls, removeCoatAfter and openingBus stage the example's continuity. names preserves casing in word captions. Avoid a sound on every cut. One narrator tells all parts in a single take. A voice file, words, script and directions belong to one revision.

For a fully offline replay of the packaged film use .venv/bin/python scripts/produce.py echo --reuse from a fresh studio with dependencies installed. The mix, caption data, beat table, motion and film are rebuilt. This does not contact a voice service.
