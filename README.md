# CS546 Group 24: Understanding Users from Real Conversations

Course project (UIUC CS546). Team: Agam, Lechen, Michelle, Yijun, Yuchen.
Proposal: [`docs/CS546_Project_Proposal_Group_24.pdf`](docs/CS546_Project_Proposal_Group_24.pdf).

The plan: extract "memories" (durable facts and preferences about a user) from real WildChat histories,
have people refine them, and measure agreement (Krippendorff's α). Before scaling to 100 histories we
are pinning down **what makes a good memory** with a small pilot annotation.

## Where things stand

| Step | Status |
|---|---|
| Pilot v0 data: 17 WildChat users, 402 memories from the old extraction pipeline | done |
| Annotation site and guidelines (definition v0 of a good memory) | done, deployed |
| Pilot v0 annotation (2 shared + 3 own histories per person) | in progress: Yijun and Yuchen done, others pending |
| Analyse disagreements, revise the definition | not started |

Details and per-person progress: [`annotation/README.md`](annotation/README.md).

## Layout

```
docs/                          proposal
annotation/
  README.md                    pilot v0: data, selection, rubric, progress, data format
  scripts/
    build_pilot_data.py        rebuilds site/data/items.json from the old personalization project
    merge_annotations.py       merges annotation folders from several deployments (newest record wins)
  site/                        Flask annotation website (see site/README.md)
    data/items.json            the 17 histories + extracted memories + extractor evidence
    data/annotations/          collected annotations, one <Annotator>.json each
```
