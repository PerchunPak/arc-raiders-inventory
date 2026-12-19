# arc-raiders-inventory

> [!CAUTION]
> Use https://arctracker.io instead. Right now this project only implements
> fetching data from arctracker, but there is no processing.

Track all ARC Raiders inventory items that you will ever need.

## Development

Start by installing dependencies `uv sync`, activate your virtual environment
`source .venv/bin/activate`, and then apply patches to some of the packages
`p12y apply`.

## TODO

- [x] Set up ARC API
  - [x] Fetch info about all items
  - [x] Fetch stash contents
  - [x] Fetch all quests
  - [x] Fetch all hideouts
  - [x] Fetch all projects
  - [x] Fetch loadout
  - [x] Fetch user's quests
  - [x] Fetch user's hideout
  - [x] Fetch user's projects
  - [x] Fetch user's blueprints
- [ ] Set up Google Sheets API
- [ ] Save a list of all items
- [ ] Get the maximum amount of an item that we will ever need
