# How much detail belongs in a support letter?

All people, organizations, dates, records and numbers here are invented. The long example assumes the writer confirmed the interview details and reviewed the listed materials. No one signed this teaching draft. Never transfer facts or proposed memories into a real letter.

This example continues the [offline maps exercise](../Practice/05_GATHER_AND_ORGANIZE.md). The narrow issue is who designed a specific change, how the writer knows it and why later users relied on it. Our [search example](SEARCH_TO_PACKET.md) shows how to find and test the outside evidence.

## An earlier account worth keeping

> As director of engineering I supervised Rowan Ellis on offline maps. When a connection dropped during an update, the dispatcher could see the new route and the old stops together. Rowan’s design kept the last complete map in service until its replacement was ready. I approved the design and asked the tablet team to use it.

Keep the failure, the remedy and the writer’s approval. The next reader still cannot tell when it happened, what the writer saw, which choices Rowan made, whether it worked or how the later team used it.

## What to find before revising

| Record in this exercise | What it can settle | What needs a person |
|---|---|---|
| R1 • organization chart and review calendar, 2021–23 | Dates, roles, review meetings | What the director inspected and decided |
| R2 • May 18, 2022 incident replay and annotated printout | The mismatch and which records were current | Who recognized why it happened |
| R3 • June 2, 2022 design decision, sections 2–4 | Authorship, alternatives, version checks, fallback | Why one proposal was rejected and who owned each decision |
| R4 • July 21 test log, runs 1–24, with attendance notes | Same interruption points, two runs per point, old and revised behavior | What the team considered a failure and what the test left unmeasured |
| R5 • February 2023 integration minutes and June handover | Later team’s responsibilities and the interface it retained | How the director verified dependence |
| R6 • September 2023 release note and November agency training guide | Release and one reported use | Whether this use involved the exact component, who observed it, what changed |
| R7 • January 2024 implementation checklist reviewed by the director | Version and component installed at one agency | Live events the director did not witness |

## A full proposed letter from the supervising director

Dear Reviewing Officer,

I directed the field systems engineering group at Alder Transit Tools from March 2021 through June 2023. Rowan Ellis reported to me from August 2021 until I left. I chaired our fortnightly design reviews, approved the release tests for the dispatch system and decided which components our tablet team could reuse. I am writing about a decision Rowan made in 2022 that changed the conditions under which our dispatchers could trust an offline route map.

### The problem I saw

On May 18, 2022, I joined a replay of a disrupted route update at our training depot. The route line showed a bus diverting along the east side of a bridge. The same screen still marked a pickup on the west side. The two instructions looked perfectly reasonable when viewed separately. A dispatcher reading one to a driver and the other to a waiting passenger would have sent them to opposite ends of the diversion.

Our first explanation was that the tablet had lost its connection. That was common at the depot. We had worked around interruptions by retrying whichever file had failed. I asked Rowan to determine why that safeguard had left an apparently usable map on the screen.

Rowan brought two printouts to the review. Beside each route and stop list, Rowan had written the number of the update that produced it. The route had finished downloading before the connection failed. The stops still belonged to the previous update. The retry could eventually complete the download, but a dispatcher had no way to see that the two lists disagreed in the meantime. That distinction changed what I asked the team to fix.

### What Rowan decided

At the June 2 design review, our mobile lead proposed blocking the map until the device had refreshed every file. That would have prevented the combination I saw in May. It also meant that a driver losing reception could be left with a blank screen for the rest of a trip.

Rowan proposed keeping the last complete route available while the tablet assembled the next one separately. Rowan defined which items had to carry the same update number, wrote the rule for rejecting an incomplete set and specified the exact point at which the application could replace the displayed map. If the new set failed, the dispatcher would still see one consistent route and the time it had last been confirmed. A dispatcher could then decide whether to consult the depot about a recent change.

I approved that proposal. Rowan chaired the follow-up review and wrote the acceptance cases I used in deciding whether to release the change. Our mobile engineers implemented the display and storage changes. Our operations liaison wrote the instruction telling dispatchers when to call the depot. Those were substantial parts of the project. Rowan’s particular contribution was defining what constituted a usable update and how the system could keep one available during a failed refresh.

### How we checked it

On July 21, I sat with the test lead while she ran the same diversion through the existing and revised applications. She interrupted the download at each of twelve predetermined points, once per application at each point. Our test counted a failure whenever the route and stop list on screen came from different updates. In the twelve trials on the earlier application, four produced a mixed display. In the twelve corresponding trials on the revised application, none did.

I checked the run log again while preparing this letter. Those figures describe one controlled exercise on our training route. They tell me the design handled the precise failure that had concerned me in May. We did not measure passenger delays or the frequency of interruptions across a city. My decision after the exercise was to permit the revised component to move into field testing while retaining the visible time of the last complete update.

### How a second team used the work

In February 2023, I reviewed the tablet team’s proposal for a map that could be used away from the depot. Its lead had budgeted time to write a second update process. I asked the team to demonstrate how its proposed process would handle a partially downloaded detour. At that review Rowan showed the team how to submit a complete set to the existing component and how to read its rejection message. We agreed that the new application would use that component and supply its own maps and operator controls. I recorded the decision in the integration minutes.

That decision mattered because our depot and mobile teams would otherwise have been responsible for separate rules about when the same route was safe to display. I had seen the operational consequence of inconsistent instructions in the training depot. I wanted both groups to run the July interruption cases whenever either changed the format of a route. The test list in my June handover assigned that responsibility to the mobile lead.

I left the company before version 4 shipped in September 2023. To check what eventually reached users, I reviewed the release note, a transit agency’s November training guide and the installation checklist supplied to me in January 2024. The release note identifies offline maps. The checklist identifies the update component the mobile team agreed to retain. The training guide describes dispatchers using the map during a service disruption. I can connect the installed component to the design I approved because the checklist names its version and the acceptance cases. I was not present in the agency’s control room and cannot say whether that particular disruption interrupted a download.

### My assessment

In my time directing the group, I routinely asked senior engineers to recover interrupted transfers. The usual test was whether a device eventually received all its files. Rowan identified the interval that our test missed, when every item on the screen could be readable while the directions taken together were wrong. Rowan then gave two teams a way to test that risk against the same examples.

That is the judgment I relied on when I approved reuse of the component. I would have expected a capable engineer to correct the failed download. I placed unusual weight on Rowan’s ability to recognize the decision a dispatcher would make before the repair completed and to translate that risk into an operating rule we could verify in front of the people affected.

Sincerely,

Morgan Dale  
Former Director of Field Systems Engineering  
Alder Transit Tools

## How to check this draft before signature

- **Challenge the most vivid details first.** The two printouts, conversation, assigned responsibilities, attendance and sequence require explicit witness confirmation. Meeting minutes alone cannot supply memories. If the writer was absent, say which record they read and what it shows.
- **Reproduce the numbers.** Twelve paired conditions produced twenty-four runs. Four failures occurred among the twelve earlier trials. Do not convert this into a claim that field incidents fell by a third or that all future errors were eliminated.
- **Respect the end of the witness’s tenure.** The witness approved reuse. The later team shipped the product. The agency described a use. Without R7 or equivalent support, remove the assertion about which component the agency installed.
- **Ask the right second witness.** An agency dispatcher could describe a real interruption and what the screen showed. That dispatcher may know nothing about authorship. A second engineering director repeating the first letter would leave the same hole.
- **Preserve strength while shortening.** If asked for a shorter version, combine the first two incident paragraphs and compress the test protocol. Preserve the mismatch, dates, decision, role allocation, result, knowledge boundary and professional comparison. Inspect the returned text again.
- **Keep the conclusion bounded.** This letter explains attribution, a concrete consequence and reuse. Wider significance, organizational reputation and recognition of the person require their own analysis.

## A different writer with a smaller but precise contribution

Assume the following is a separate, confirmed interview with an agency trainer. These are new fictional facts. The director cannot adopt them as firsthand observations.

> On November 8, 2023, I was the duty trainer for the evening dispatch shift at Birch Line Transit. I helped prepare our November guide. I watched the dispatcher open the offline map when the depot connection failed. The map showed its last update at 16:10. A detour had been announced at 16:25, so she called the depot for that change before giving the driver the remaining stops. I added that example to our guide because it explains when an older map is useful and when the operator still needs confirmation. I learned who designed the update process only when I was asked about the incident.

This writer supplies an actual decision and a limitation. Do not turn that episode into evidence that the trainer knew the designer at the time or that the designer prevented a measurable loss. Compare the [three other witness voices](LETTERS.md) before assigning the next letter.
