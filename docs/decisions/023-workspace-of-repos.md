# 023. A command reads other repos from disk, side by side

Agreed: 24 December 2026, as part of the document reviews of that day.

## Choice

The programme's repos are checked out in one folder under the names the catalogue gives them. A paper names a paper in another repo as `<repo>:<path>`. A command that needs a repo that is not there refuses.

## Options tested

- Fetch the other repo over the network.
- Copy the papers a repo needs into it.
- Read the checkout beside it.

## Evidence

No command may open a network connection, and a copied paper is a second home for it. People already keep a programme this way: peela's seven repos sit in one folder. The GitHub check does the checkouts itself before it calls the command.
