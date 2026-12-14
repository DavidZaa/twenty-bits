# 14 · Research behind the design

**Bottom line:** daily games spread through group chats and spoiler-free share cards, and they last when they build a habit, not just a spike. Plain "20 Questions against an AI" already exists in several apps and none of them broke out. Our bet is that bits scoring and the crowd map add what they're missing: a fair score to compare and a reason to care what everyone else did. All findings are paraphrased. Links are at the end.

## 1. Why daily games spread (Dec 2026 snapshot)
- **Krillion** (launched July 2026) is a daily trivia game where valid answers that few other players gave score more. Everyone gets the same 7 prompts with a 25-second timer each. It was partly inspired by the UK quiz show *Pointless*. Per Euronews, it grew mainly through group chats, with friends and families comparing who gave the rarest answer, and reached about 6 million daily players.
- Former Riot Games executive Brian Cho (quoted in Fortune) contrasts older social games, which proved you were better than everyone, with Krillion, which rewards being different. He also warns that going viral and lasting are different: HQ Trivia faded, while Duolingo became a daily ritual.
- **Wordle** limited play to one puzzle a day, which psychologists link to the scarcity principle. Its spoiler-free colored grid let people show off without ruining it for others.
- The **NYT** reports that its most loyal users both play its games and read its journalism in the same week. That's an idea for a later "headline secret".

## 2. The psychology we use, and where
| Idea | What the research says | Where it shows up |
|---|---|---|
| Optimal distinctiveness (Brewer, 1991) | People balance a need to belong with a need to stand out | The crowd map shows the common path (belonging) and your rarity (standing out) |
| Uniqueness theory (Snyder & Fromkin, 1980) | Feeling either identical to others or completely different is unpleasant; moderately distinct feels best | "Rarer path than 87% of players" is framed as a brag, never as "you're weird" |
| Curiosity as an information gap (Loewenstein, 1994) | Noticing a gap in what you know creates a pull to close it | The crowd map is locked until you finish, and yesterday's Question of the Day appears on the next day's home screen |
| Scarcity | Limited access makes something more wanted | One puzzle a day |
| Loss aversion and streaks | Duolingo reports learners on a 7-day streak are 2.4 times as likely to come back the next day | Play and win streaks with a free weekly freeze. No guilt messages. |
| IKEA effect (Norton, Mochon & Ariely, 2012) | People value things more when they helped make them | The player's own question can become Question of the Day, with credit. Later, friends set secrets. |
| Self-determination theory (Ryan, Rigby & Przybylski, 2006) | Feeling autonomy, competence and relatedness each predicted how much people enjoyed games and kept playing | Free-form questions (autonomy), bits feedback (competence), the crowd map and sharing (relatedness) |
| Question asking as information gain | Cognitive scientists model good questions as the ones you expect to learn the most from. A study of Akinator's questions used this framework. | Expected-bits scoring |
| False consensus effect (Ross, Greene & House, 1977) | People overestimate how many others share their choices | The surprise in the crowd map: "only 9% opened with the same question you did" |

## 3. The 20 Questions landscape
- **Akinator** (2007): a genie guesses the character you're thinking of. It learns from players who manage to stump it, and stumping it became the game within the game. Creators from Markiplier on have filmed themselves playing it.
- **AI 20 Questions apps already exist:** Inqo (a daily secret powered by ChatGPT), Questle (a daily Wordle-style word built on Gemini for a Google competition), Guesso (a daily mystery person), "20 Questions Game" (play in both directions against the AI), and web versions that pit you against a model. As far as we found, none has a crowd layer or a comparable skill score. That's our opening.
- **Math variants for later specials:** Ulam's game (searching when some answers can be lies, which becomes Liar Friday), and a variant where the answerer never commits to an object and only keeps answers consistent (Devil Sunday).

## 4. Ideas parked from the brainstorm (Dec 13, 2026)
- **Inside Joke:** your answer scores for being rare worldwide and for matching your friends ("shared distinctiveness").
- **Off Script:** score by how unlikely an AI found your answer.
- **Underrated:** score answers that turn out more popular than the crowd predicted (Prelec's "surprisingly popular" method, Nature 2017).
- **20 Questions twists not chosen for v1:** friend-set secrets, tap-or-type suggestions, Stump the AI, Liar Friday, Devil Sunday, headline secret.

## 5. Sources
- Euronews, "Krillion: Who's playing the online trivia game that's blowing up the internet" (Dec 5, 2026): https://www.euronews.com/2026/12/05/krillion-whos-playing-the-online-trivia-game-thats-blowing-up-the-internet
- Fortune, daily brain games and Krillion (Dec 6, 2026): https://fortune.com/2026/12/06/krillion-wordle-daily-brain-games/
- Optimal distinctiveness theory: https://en.wikipedia.org/wiki/Optimal_distinctiveness_theory
- Uniqueness theory overview (Cornell eCommons PDF): https://ecommons.cornell.edu/server/api/core/bitstreams/24afb5cf-eb03-4a4c-9ed3-56a9d8a1c686/content
- Loewenstein's information-gap theory (PBS NOVA): https://www.pbs.org/wgbh/nova/article/how-to-stimulate-curiosity/
- Psychology of Wordle and scarcity (SNHU): https://www.snhu.edu/about-us/newsroom/hot-topics/psychology-of-wordle
- Why Wordle went viral (Smithsonian): https://www.smithsonianmag.com/smart-news/heres-why-the-word-game-wordle-went-viral-180979439/
- Duolingo on streaks: https://blog.duolingo.com/improving-the-streak
- IKEA effect: https://en.wikipedia.org/wiki/IKEA_effect
- Ryan, Rigby & Przybylski (2006), The Motivational Pull of Video Games: https://www.rochester.edu/warner/lida/wp-content/uploads/2022/11/02bfe513dd59366750000000.pdf
- False consensus effect: https://en.wikipedia.org/wiki/False_consensus_effect
- Question asking and Akinator (MDPI, 2023): https://www.mdpi.com/2504-2289/7/1/26
- Akinator (Know Your Meme): https://knowyourmeme.com/memes/6117
- Akinator and YouTube creators (Tubefilter): https://www.tubefilter.com/2025/04/25/akinator-guessing-genie-ai-algorithm-elokence/amp/
- Twenty questions, including Ulam's game and the adversarial variant: https://wikipedia.com/wiki/20_Questions
- Inqo (App Store): https://apps.apple.com/us/app/-/id6449199548
- Questle (Google AI competition): https://ai.google.dev/competition/projects/questle
- Guesso (App Store): https://apps.apple.com/us/app/-/id6752221007
- 20 Questions Game (App Store): https://apps.apple.com/us/app/id6475321661
- "Surprisingly popular" method (MIT News, 2017): https://news.mit.edu/2017/algorithm-better-wisdom-crowds-0125
