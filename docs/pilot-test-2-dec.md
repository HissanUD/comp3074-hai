# Pilot usability test: self-test conversation (2 Dec 2026)

A full conversation with the bot as a new user, before the fixes in decision 38 of `design-decisions.md`.
The second test session repeated the first one and carried on, so the first transcript covers both; session 3 (a returning user) is further down.
Each clunky moment is marked **[#n]**, matching the problem numbers in decision 38.

## Transcript

```
Bot: Hello! What's your name?
You: Hi mate im Hissan
Bot: Nice to meet you, Hi mate im Hissan!                                   [#1] whole reply saved as the name
Bot: Would you like to plan an outfit today?
You: thats not my name
Bot: Sorry, I didn't catch your name. What should I call you?
You: My name is Hissan
Bot: Nice to meet you, Hissan!
You: how are you
Bot: I'm great, thanks, Hissan! Ready to help whenever you are. How are you?
Bot: Would you like to plan an outfit today?                                [#12] two questions in a row
You: what can you do
Bot: Here's what I can do, Hissan:
  - Plan an outfit, e.g. "I need an outfit for work"
  - See your saved outfits, e.g. "show my outfits"
  - Delete a saved outfit, e.g. "delete an outfit"
  - Answer questions, e.g. "What are stocks and bonds?"
  - Remember your name, e.g. "call me Sam"
  - Tell you your name, e.g. "What is my name?"
  - Have a chat, e.g. "How are you?"
  - Type "help" at any time to see this again, or "exit" to leave.
You: show my outfits
Bot: You haven't saved any outfits yet. Would you like to plan one?
You: no
Bot: No problem, can I help you with anything else?
You: what is the weather like
Bot: I can't check the weather, but tell me what it's like and I'll plan an outfit for it, e.g. "an outfit for a cold day".
You: call me hissy
Bot: Nice to meet you, hissy!                                               [#6] name not capitalised
You: why did you not capitilise it
Bot: Sorry, I don't know the answer to that. Try rephrasing it, or type "help" to see what I can do.   [#7] question about the bot itself
Bot: Would you like to plan an outfit today?
You: yes
Bot: First, do you like to wear menswear, womenswear, or a mix?
You: menswear
Bot: Got it, menswear.
Bot: What kind of occasion do you want to dress up for, it could be for work or a date?
You: just going outside
Bot: Sorry, I didn't catch that.                                            [#4] "going outside" not an occasion
Bot: What kind of occasion do you want to dress up for, it could be for work or a date?
You: going outside
Bot: Sorry, I still didn't catch that. You can say everyday, work, job interview, gym, date night, wedding, funeral or graduation.
You: everyday
Bot: Got it, everyday.
Bot: Should it be casual or sporty casual?
You: casual
Bot: Got it, casual.
Bot: Last question: what's the weather like today, is it warm or cold?
You: warmish
Bot: Sorry, I didn't catch that.                                            [#5] "warmish" not a weather word
Bot: What's the weather like today, is it warm or cold?
You: kind of warm
Bot: Got it, warm weather.
Bot: So that's a casual outfit for everyday in warm weather (menswear), is that right?
You: yes
Bot: Here's your outfit:
  Top: black graphic t-shirt
  Bottom: blue jeans
  Shoes: white trainers
Bot: Happy with this, or want to swap something?
You: looks good
Bot: Sorry, I didn't catch that. Happy with this outfit? Say yes, or tell me what to swap, e.g. the shoes.   [#3] "looks good" not a yes
You: yes
Bot: Great, I've saved this outfit for you. Can I help you with anything else?
You: no that is all
Bot: Here are your saved outfits:                                           [#2] "no that is all" read as "show all"
  1. For everyday in warm weather: black graphic t-shirt, blue jeans and white trainers.
You: what else can you do
Bot: Here's what I can do, hissy:                                           [#6] lowercase name reused
  ...
You: i want to leave
Bot: First, what kind of occasion do you want to dress up for, it could be for work or a date?   [#8] leaving started an outfit
You: no
Bot: Sorry, I didn't catch that.                                            [#11] no way out mentioned
Bot: What kind of occasion do you want to dress up for, it could be for work or a date?
You: stop
Bot: No problem, I've stopped planning the outfit. What else can I help with?
You: go awaY
Bot: Is this what you mean? 'what is go daddy.com?'                          [#10] QA confirm tier on junk
You: no go away
Bot: Sorry about that. Could you try rewording your question?
You: leave me
Bot: Sorry, I didn't catch your name. What should I call you?               [#9] "leave me" read as a name change
You: exit
Bot: Goodbye!
```

## Session 3: a returning user

```
Bot: Hello again, hissy!                                                    [#6] lowercase name reused
Bot: Would you like to plan an outfit today?
You: I am bored
Bot: Sorry to hear that, hissy. I'm here if you need anything.
You: what can you help me with then to make me less bored
Bot: Sorry, I don't know the answer to that. Try rephrasing it, or type "help" to see what I can do.   [#13] help request with extra words went to QA
You: do someting
Bot: Here's what I can do, hissy:
  ...
Bot: Would you like to plan an outfit today?
You: plan an outfit
Bot: First, what kind of occasion do you want to dress up for, it could be for work or a date?
You: i dont know
Bot: You can say everyday, work, job interview, gym, date night, wedding, funeral or graduation.
Bot: What kind of occasion do you want to dress up for, it could be for work or a date?
You: gym
Bot: Got it, gym.
Bot: Last question: what's the weather like today, is it warm or cold?
You: cold
Bot: Got it, cold weather.
Bot: So that's a sporty outfit for the gym in cold weather (menswear), is that right?
You: sure
Bot: Here's your outfit:
  Top: black sports shirt
  Outer layer: black puffer jacket
  Bottom: grey joggers
  Shoes: black running trainers
Bot: Happy with this, or want to swap something?
You: looks good I guess
Bot: Sorry, I didn't catch that. Happy with this outfit? Say yes, or tell me what to swap, e.g. the shoes.   [#14] [#3] not read as a yes
You: yes man
Bot: Sorry, I didn't catch that. Happy with this outfit? Say yes, or tell me what to swap, e.g. the shoes.   [#14] yes + extra word not read as a yes
You: YES
Bot: Great, I've saved this outfit for you. Can I help you with anything else?
You: no
Bot: Sorry, I don't know the answer to that. Try rephrasing it, or type "help" to see what I can do.   [#2] plain "no" in normal chat
```

Worked well in session 3: "i dont know" counted as help and listed the occasions; "do someting" (typo) still reached help; "sure" was accepted at the confirmation; the returning user was greeted by name and the saved preference skipped the clothing question.

## Session 4: a returning user, after the first fixes

Problem numbers #15–#19 continue the list in decision 38.

```
Bot: Hello again, hissy!                                                    (old saved name, from before capitalisation)
Bot: Would you like to plan an outfit today?
You: nah
Bot: No problem, can I help you with anything else?
You: what you doing
Bot: Here's what I can do, hissy: ...
You: call me something else
Bot: Nice to meet you, Something else!
You: call me nate
Bot: Nice to meet you, Nate!
Bot: Would you like to plan an outfit today?                                (offer again soon after a no)
You: call me usiles
Bot: Nice to meet you, Usiles!
You: call me odysseus
Bot: Nice to meet you, Odysseus!
You: call me bob
Bot: Nice to meet you, Bob!
Bot: Would you like to plan an outfit today?                                (offer again)
You: no
Bot: No problem, can I help you with anything else?
You: how is the weather
Bot: I can't check the weather, but tell me what it's like and I'll plan an outfit for it, e.g. "an outfit for a cold day".
You: how are you
Bot: I'm doing well, thanks for asking, Bob! How about you?
You: im alrightr
Bot: Thanks for telling me, Bob!
Bot: Would you like to plan an outfit today?
You: how are you
Bot: All good here, thanks, Bob! How are you doing?
You: bad
Bot: Sorry to hear that, Bob. I hope your day gets better.
You: help me
Bot: Here's what I can do, Bob: ...
Bot: Would you like to plan an outfit today?
You: i want mental help
Bot: Here's what I can do, Bob: ...                                         [#15] mental-health request got the outfit help list
You: well i have a question
Bot: Great to hear, Bob!                                                    [#19] "well" read as a positive mood
You: can you asnwer my question
Bot: First, what kind of occasion do you want to dress up for, it could be for work or a date?   [#16] started an outfit
You: no
Bot: Sorry, I didn't catch that. (Say "stop" to cancel.)                    (the new cancel hint working)
Bot: What kind of occasion do you want to dress up for, it could be for work or a date?
You: stop
Bot: No problem, I've stopped planning the outfit. What else can I help with?
You: who is a singer
Bot: Your name is Bob.                                                      [#17] matched "who am i"
You: who is charli xcx
Bot: Sorry, I don't know the answer to that. Try rephrasing it, or type "help" to see what I can do.
You: what is an apple
Bot: I'm a chatbot that helps you plan what to wear, Bob. Type "help" to see everything I can do.   [#18] matched "what are you"
Bot: Would you like to plan an outfit today?
You: i want an apple
Bot: First, what kind of occasion do you want to dress up for, it could be for work or a date?   [#16] started an outfit
You: stop
Bot: No problem, I've stopped planning the outfit. What else can I help with?
```

Worked well in session 4: the first round of fixes (capitalised names, the closing "no", the cancel hint); weather small talk; the mood replies to "bad" and "im alrightr" (typo); "stop" cancelling cleanly.

## What worked well (also worth reporting)
- The help list, the empty saved-outfits reply with an offer, and the weather small talk all behaved as designed.
- The outfit task, once the answers were understood: acknowledgements ("Got it, …"), progress markers ("First," / "Last question:"), the dress-code follow-up, the explicit confirmation, the outfit and the save.
- Escalating reprompts: the 2nd miss listed every occasion, and the user picked "everyday" from it.
- "kind of warm" was understood (warm found inside the sentence).
- "stop" cancelled the task cleanly.

## Summary
- After 4 sessions: 19 problems (#2 and #6 seen more than once). Sessions 1–3 were before any fixes; session 4 was after the first round, and found #15–#19 plus a naggy offer. Most come from inputs the word lists and intent phrases don't cover (#3, #4, #5, #8, #9), and from two prompt-design slips (#11, #12).
- The fixes are planned in decision 38; once made, the same conversation can be rerun to show the before and after.
