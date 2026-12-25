# Auma Lingwa · 20.0

> **This app teaches version 20.** The current edition is [21.0](../v21.0/README.md), where some words mean something else. There is no app for 21 yet.

**[Download the standalone app](https://github.com/aumara-xyz/auma-language/raw/main/app/Auma-Lingwa.html)** and open the saved HTML file in your browser. No account, installer or model endpoint is needed. The course, guides and three landscapes are in the file. Keep it at the same location and use the same browser to resume. Browsers differ in how they retain local-file storage.

## Your first exchange

Select **Day 1** on the mountain map. Read the first examples, then try a change of speaker. Try `mi no komprende` and `ripeta, plisa` with a friend. The last step of each day offers a new situation, a reply to compare with yours, and an invitation to switch roles.

All 84 days are open from the start. On a wide screen, select a day to see its lesson on the right. On a narrow screen, look just below the map. Use **Jump to day** to enter a number or **All weeks** to browse. [Day 84](https://auma.one/day/84) opens directly even on a first visit. The landscape changes with each four-week stage. There is no penalty for moving back and forth. A visit never counts as finishing a lesson. Day 82 is arithmetic. The swear words stay in the edition's dictionary and are not in the app.

- **Practice** brings back words after one, seven and 21 days from first study. A word that needed a cue returns the next day. You can preview a short round without affecting the schedule.
- **Phrasebook**, **Conversations** and **Stories** let you try 14 expressions, 16 scenes and eight bilingual readings. Reveal an English line when you need it.
- **Lexicon** searches 1,082 entries in Auma or English. Bookmark a word to practice it later.
- **Ask Auma** uses local reference material. Try `we` or `tu no debe anda`. It can explain entries and known contrasts. It cannot grade free speech or act on a conversation.
- **Codex** and **Vision** revisit the [original site](https://auma.one/) in light of [version 20](../v20.0/). In particular, claiming a source never proves a statement true. Try each contrast with a listener.
- **Listen & watch** links to the [podcast](https://www.aumara.xyz/auma) and [Esperanto film by Disambi](https://www.youtube.com/watch?v=mcX1OF7fEas). The original chat remains on auma.one. These external resources need internet access.
- **[Play](https://auma.one/juga)** works offline in the standalone file. Decode colors in [Stroop of Light](https://auma.one/juga/stroop), translate numbers in both directions in [Nume Rush](https://auma.one/juga/nume) and pair words with their meanings in [Stela Match](https://auma.one/juga/stela).

**Stroop of Light** and **Nume Rush** each use a single 60-second clock at every level. Answer as many questions as you can. Each tap or keypress immediately reveals a new prompt. The previous answer appears below the choices. When time runs out, check your score, accuracy and longest streak, or retry missed words without a clock or points. Earlier ten-question scores remain in your total but do not count towards your sprint records. **Stela Match** still offers timed and untimed boards.

Choose a level. Open **Study first** to see that level’s vocabulary. Press 1–4 for multiple choice, use arrow keys and Enter on the matching board, or tap. Escape pauses and resumes. Sound is optional and starts off. A hidden tab or inactive Spatial pane pauses your round. Resume it while the document stays open. Reloading clears unfinished rounds. Completed V19 scores and bests persist separately from lesson credit and earlier editions. Each hit earns ten lumo plus five from the third consecutive hit onward. Retrying misses is unscored.

Local progress uses `auma.lingwa.v19.study`, the same place as 19.0, so nothing is lost. Words that changed spelling move to the new one. Moving between a downloaded file, a web origin and a host installation can give you separate progress. No browser history, conversations or earlier edition records are imported. Clearing site data can erase your progress.

## Rebuild

From the repository root with Node 24, run

```sh
node app/build.mjs
node app/build.mjs --check
```

The build reads the [release record of version 20](../v21.0/previous-current.json) and checks the hashes of the language data and readers. The [edition lock](../v20.0/LOCK.json) remains unchanged. The [reading text](content.json) is an explanatory companion. If the two differ, the edition takes precedence. For the optional DOM tests install jsdom 29 in a scratch directory.

```sh
deps="$(mktemp -d)"
npm install --prefix "$deps" --no-save jsdom@29.1.1
NODE_PATH="$deps/node_modules" node --test app/test.mjs app/*.test.mjs
```

A host can open a public screen through `window.Lingwa.openRecord(id)`. Examples include `journey`, `day-12`, `practice`, `stories`, `dictionary`, `codex`, `vision`, `media`, `tutor`, `play`, `stroop`, `nume` and `stela`. An unknown ID returns false. To start the standalone page on a specific lesson, append a fragment such as `#day-12`. The app has no account or messaging permissions.

Based on AUMA Language by Aumara / Peter Viviani. This adaptation adds the interactive journey, reading material, study controls, locally saved review and three generated landscape illustrations and an illustrated offline arcade. The trefoil comes from the project’s [original mark](../assets/trefoil.png). Distributed under [CC BY-SA 4.0](../LICENSE). External media remain with their publishers.
