# Milestone 4 handoffs and reviewers

This schedule supplements the [team contract in issue #29](https://github.com/UBC-MDS-2026-27/predicting-student-outcomes-at-enrollment/issues/29). The internal dates below are proposed for team review. The course submission is due Monday, December 14, 2026 at 18:00 Pacific time. All times in the table are Vancouver time (PST, UTC−08:00).

| Handoff due | Owner | Deliverable | Recipient | Reviewer |
| --- | --- | --- | --- | --- |
| Fri, Dec 11 at 18:00 | Colby | Hand off the tested ZIP download helper and any remaining pipeline fixes. Include the test results and any changes to Make prerequisites. | Bodie | Bodie |
| Sat, Dec 12 at 12:00 | Bodie | Hand off the README and EDA fixes, any reproduction notes, and the revised team contract. | Abbie and Rupesh | Abbie |
| Sat, Dec 12 at 15:00 | Abbie | Hand off the final report changes and publication instructions. Share where to verify the HTML report and PDF link. | Rupesh | Rupesh |
| Sat, Dec 12 at 16:00 | Rupesh | Hand off the preparation test evidence and the remaining team agreement fixes, with links to their pull requests. | Colby and the team | Colby |
| Sun, Dec 13 at 12:00 | Rupesh | Share the proposed release commit and its pinned Docker image once the required changes are approved and merged. | Bodie and the team | Colby |
| Sun, Dec 13 at 18:00 | Bodie | Run the README from a fresh Windows checkout of the release commit and record the results. | Rupesh | Abbie |
| Mon, Dec 14 at 10:00 | Rupesh | Record the macOS fresh-clone result and confirm that the published report matches the render. Use the same commit and image as the Windows check. | Colby and the team | Colby |
| Mon, Dec 14 at 15:00 | Rupesh | Verify the release, repository and Pages links, then submit all three on Gradescope. | Team | Colby |

## How to hand off work

1. Post the pull request or deliverable link in the tracking issue, name the recipient and request the review from the person in the table. Include what changed, the exact checks run and their results, and any open questions or files the next person needs.
2. Reviewers aim to respond within **eight hours of agreed availability**, as in the existing contract. Overnight and stated unavailable hours are excluded. At least one teammate approves a pull request before merging. The reviewer records the tests or checks they performed in the review.
3. If a handoff is going to slip, the owner updates the tracking issue before the due time. The recipient and reviewer confirm an updated deadline or split the work. If the release commit changes after verification, rerun the affected release checks on the new commit before tagging `3.0.0`.
