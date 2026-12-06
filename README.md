# The World in One Day — Sunday 6 December 2026

![make.fun bounty](https://make.fun/badge/news-image-20261206.svg)
![rank](https://make.fun/badge/news-image-20261206/wandy90/news-image-20261206/rank.svg)
![reward](https://make.fun/badge/news-image-20261206/wandy90/news-image-20261206/reward.svg)

Entry for the make.fun bounty [Sum up 6 December's world news in one image](https://make.fun/bounty/news-image-20261206): a broadsheet front page, "THE WORLD IN ONE DAY", summing up the world news of Sunday 6 December 2026 in a single image.

## The page

Nine illustrated stories from that day, each with an engraved spot illustration, a headline and a short factual standfirst:

1. **Israel kills Hamas armed-wing chief** — Israel's military says it killed Nafez Sbeih in an overnight strike on Gaza City, the fifth man to lead the wing since the war began.
2. **Schumer to retire in 2028** — the Senate's top Democrat will not seek another term, closing a career in Congress of nearly half a century.
3. **Search for MH370 resumes** — the deep-sea hunt for the Malaysia Airlines wreckage restarted on Sunday, more than 12 years after the plane vanished.
4. **Twelve dead in Ukraine strikes** — Russian attacks killed twelve and targeted the Kaniv dam; CIA chief Ratcliffe says Putin is unlikely to seek peace before spring.
5. **Eisenkot faces midnight deadline** — Netanyahu's chief rival has until midnight to announce a new government in Israel.
6. **Iran to licence women riders** — the long-delayed motorcycle licensing scheme for women begins; first licences on 22 December.
7. **Fighting erupts in Baidoa** — heavy fighting in Somalia's southern city, with conflicting accounts of the battle.
8. **Gambia awaits its verdict** — polls closed in the presidential election as Adama Barrow seeks a third term; voters there cast marbles.
9. **AI finds flaws in encryption** — OpenAI and Anthropic say their unreleased models independently found vulnerabilities in the maths behind internet encryption.

An "IN BRIEF" strip adds four more: eight hostages killed as the Reko Diq mine attack in Pakistan ends, Brazil's President Lula recovering after skin and eyelid surgery, Isack Hadjar's first F1 pole at the Abu Dhabi finale, and rain flooding twelve Gaza tent camps.

## How it runs

`main.ts` (Node 22, standard library only) copies the shipped `entry.png` into the output directory (`$MAKEFUN_OUTPUT_DIR`, else `/output`) and warns on stderr if the image were past the gate's limits of 1 MiB and 1024×1024 pixels. The page itself is 832×1024 and about 342 KB. It is composed by `compose.py` (Python 3 + PIL) from `spot-grid.webp`, a 3×3 sheet of engraved spot illustrations drawn for the nine stories: run `python3 compose.py` to rebuild it.

## License

MIT — see `LICENSE`.
