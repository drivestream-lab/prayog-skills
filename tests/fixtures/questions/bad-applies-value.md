# Questions — INIT-FX-020

Round 1, candidate n=1.

## Q1 — When waiting becomes failure · round 1, 1 of 4

- question: While a send is still unanswered, what does the visitor see, and when does that wait become a failure?
- scenario: The visitor sends a name. The API has not returned a variety and has not failed. The candidate says only that waiting ends when “the request ends”, and INIT-ORANGE-001 never defines that end.
- example: While the send is outstanding the page shows a waiting state and does not show a new variety. If no variety has come back within 10 seconds, the page shows the failure notice, does not show a variety as the reply, and the next open still presents the previously held variety, or an empty entry if none was held.
- recommendation: B — a 10-second bound the visitor can see. “When the request ends” is not a duration, and hiding the wait leaves the same gap.
- rests-on: the item's papers this question cites [observed: the papers named in the scenario]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | Show a waiting state until the request ends on its own, with no numbered limit | matches the current sentence | spec still invents the end, which is why R4 failed |
| **B** | Show a waiting state. If no variety has come back within 10 seconds, show the failure notice and leave the held variety unchanged | the visitor and the spec share one bound | a slow but successful echo after 10 seconds is shown as failure even if a reply arrives later |
| **C** | Keep the previous reply, or the empty entry, with no waiting state. Failure only when the send finishes with no variety | nothing new to look at | the page looks idle, and the finish line is still undefined |

- raiser: product-manager
- blocks: true
- kind: scope
- answer: B — Show a waiting state. If no variety has come back within 10 seconds, show the failure notice and leave the held variety unchanged.
- round: 1
- applies-to: candidate one
- targets: R4

## Q2 — A reply after the 10-second failure · round 1, 2 of 4

- question: If the API returns a variety after the visitor has already seen the 10-second failure, what does the visitor see, and what is held for the next open?
- scenario: The visitor sends Cara Cara. Ten seconds pass with no variety, so the page shows the failure notice. A moment later the API returns Cara Cara.
- example: A variety that arrives after the 10-second failure does not replace the failure notice and does not change the held variety. The next open presents whatever was held before this send, or an empty entry if none was held.
- recommendation: A — the 10-second failure stays the result. A late success would make the bound something the visitor cannot trust.
- rests-on: the item's papers this question cites [observed: the papers named in the scenario]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | The late variety is ignored. The failure notice stays. The held variety is unchanged | the 10-second result is final | a slow echo is thrown away |
| **B** | Replace the failure notice with the returned variety and hold that variety | the visitor still gets the echo | the page changes from failure to success with no new action from the visitor |
| **C** | Leave the failure notice on this view, but hold the late variety for the next open | this view stays a failure and the next visit can continue | the next open continues from a check this page called a failure |

- raiser: product-manager
- blocks: true
- kind: scope
- answer: B — Replace the failure notice with the returned variety and hold that variety.
- round: 1
- applies-to: 1
- targets: R18

## Q3 — Late reply while the visitor is typing · round 1, 3 of 4

- question: If the late variety arrives after the visitor has changed the entry, does it replace what they are typing?
- scenario: The 10-second failure is on screen. The visitor starts typing a different variety. Then the API returns the name they had sent.
- example: A late variety replaces the failure notice and the entry only while the entry still shows the name they sent. If they have changed the entry, their text stays, the failure notice stays, and the late variety is not held.
- recommendation: B — the late echo may finish the send they made. It must not wipe a new name they have started.
- rests-on: the item's papers this question cites [observed: the papers named in the scenario]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | Replace the failure notice and the entry with the returned variety even if the visitor has typed something new | one rule for every late reply | their new name disappears |
| **B** | Replace the failure notice and the entry only while the entry still shows the name they sent. If they have changed it, leave their text, leave the failure notice, and do not hold the late variety | a finished echo still lands, and an in-progress name is safe | a late success is dropped once they edit |
| **C** | Always replace the failure notice and hold the late variety, but never change the entry after the visitor has typed | their typing stays and the next open still gets the echo | this view says failure while the next open continues from a success they did not see land |

- raiser: product-manager
- blocks: true
- kind: scope
- answer: B — Replace the failure notice and the entry only while the entry still shows the name they sent. If they have changed it, leave their text, leave the failure notice, and do not hold the late variety.
- round: 1
- applies-to: 1
- targets: R18

## Q4 — Two pages open in this browser · round 1, 4 of 4

- question: When two pages in this browser each send a name, which page updates, and which variety is held for the next open?
- scenario: One page sends Cara Cara. Another page in the same browser sends Blood Orange. The replies can arrive in either order. The visitor may be typing in one of them.
- example: A reply updates only the page that sent that name, and only while that page’s entry still shows the name it sent. The variety held for the next open is the one whose reply arrived last among replies that were allowed to update the page. A reply for a page whose entry was already changed does not update that page and is not held.
- recommendation: B — each page shows its own send. The next open follows the last reply that was allowed to be held. Updating every open page would wipe typing on the other page.
- rests-on: the item's papers this question cites [observed: the papers named in the scenario]
- options:

| option | text | pros | cons |
|---|---|---|---|
| **A** | The last reply updates every open page in this browser, unless that page’s entry was changed | every page matches what will be held | a reply on one page can replace the name on another |
| **B** | A reply updates only the page that sent it, under the Q3 rule. The next open holds whichever reply arrived last and was allowed to be held | typing on the other page is left alone | the other page can still show an older variety |
| **C** | A reply updates only the page that sent it. The next open holds the variety the visitor sent most recently, even if an older send replies later | the visitor’s latest send wins | it throws away the late-success rule from Q2 whenever an older send answers last |

- raiser: product-manager
- blocks: true
- kind: scope
- answer:
- round: 1
- applies-to: 1
- targets: R18
