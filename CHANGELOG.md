# Changelog

## 1.5.0

### New

- **Calm Radio** is now supported: browse its categories, find a station by name and play it.
- **YouSee** is now supported: browse, search and play tracks, albums and playlists.
- **iHeartRadio** is now supported: browse and search its live and artist stations, and play them.
- **Rova** is now supported: browse its live radio stations, find one by name and play it.
- **Plex** is now supported: browse your music library, search it, and play tracks, albums and playlists.
- **Several accounts**: when the same music service is linked several times in the Sonos app, its page now lets you choose the account. Each Home Assistant user can set a default account.
- **Folders**: the cards can now open the folders of a music service, for services whose home page is a list of categories.
- **Start page**: each Home Assistant user can choose the page on which the player opens, home or a music service. The `start_page` option sets it for the dashboard, and a link can open a given service.
- **Home page**: the `home_sections` option chooses the sections and their order. Without any preset, the Presets section now takes a single line.
- **Service pages**: shortcuts at the top lead straight to each section, such as your playlists.
- **Search**: show only the artists, tracks, albums, playlists or stations that were found.
- **Mini player**: the `choose_music` option opens the list of music in a window, or hides the button.
- **Bar**: the `track_buttons` option shows the previous and next buttons on a narrow card.

### Fixed

- **Mini player**: with a small fixed height, the buttons no longer overlap, and the lists use the whole card.
- **Full player**: opened from another card, it now shows the speaker selected on that card.
- **Missing artwork**: recently played music takes its artwork from the music service, and a tile without artwork shows the name of the music.
- **Artwork**: when a speaker cannot provide the artwork of the current track, the cards now take it from the music service.
- **Apple Music**: the tracks of your own library now appear in your playlists.
- **Diagnostics**: the format of identifiers that contain an `@` is no longer hidden, the file shows the exact version, and it tells more about a service that is not supported yet.

## 1.4.0

### 🎵 Is your music service missing?

You can now help to add it, in 3 steps:

1. Add the service in the **Sonos app**, and check that it plays music.
2. In Home Assistant, download the file from `Settings > Devices & services > Sonos Catalogue > Configure > Diagnostics file`.
3. Drop this file in the **[music service request form](https://github.com/CharlesP44/Sonos_Catalogue/issues/new?template=music_service.yml)**.

**[Read the step-by-step guide](https://github.com/CharlesP44/Sonos_Catalogue/blob/main/docs/NEW_SERVICE.md)**: it also explains what the file contains, and what happens next.

### New

- **Your password no longer has to be stored.** Turn off **Keep the password** when you add the integration, or later with `Reconfigure`. The session keeps renewing itself, and Home Assistant asks for the password again only if the session ends.
- **Diagnostics**: `Configure > Diagnostics file` gives a file, limited to this integration, that lists the linked services, supported or not, and the structure of the answers from Sonos. For a service that is not supported, it also opens a few folders, down to something that can be played. Credentials, session, account identifiers, names and titles are left out. The models of your speakers are included, without their names.
- **Music service requests**: a [guide](https://github.com/CharlesP44/Sonos_Catalogue/blob/main/docs/NEW_SERVICE.md) and a dedicated form on GitHub to ask for a service that is not supported yet.
- **Play any playlist by name**: the `play_playlist` action now works with Apple Music, Spotify and Deezer too, and with public playlists. A new optional `service` field chooses where to look.
- **Reconfigure**: change the Sonos password without removing the integration.

### Fixed

- **User permissions**: a user limited to certain speakers in Home Assistant can no longer see or control the others through the cards and the actions. Automations work as before.
- **Updated cards**: browsers and the mobile app load the new cards right after an update, without clearing their cache.
- **Moving within a track**: when the speaker does not allow it, for example with music started by Alexa, a message says so.
- **Music started by Alexa**: when the speaker gives no title, the cards show the source, for example Alexa, and play and pause work, instead of "Nothing playing". The queue no longer shows older tracks that are not the ones playing.
- **No speaker found**: the cards now say so, and that the Sonos integration must be set up first, instead of staying empty.
- **Empty playlists**: some shared Amazon Music playlists reach Sonos without any track. The integration now plays another copy with the same name, if there is one.
- **Crossfade**: the button is hidden when the sound comes from the TV, a line-in, AirPlay or Spotify Connect. If the speaker refuses it, for example with music started by Alexa, a clear message explains why.

Nothing changes for existing installations until you use `Reconfigure`: the password stays stored as before.

## 1.3.0

**First public release.** Sonos Catalogue brings the music catalogues linked to your Sonos system into Home Assistant, with a real music player for your dashboards.

### What you can do

- Browse and search **Amazon Music**, **Apple Music**, **Spotify**, **Deezer**, **Sonos Radio** and **TuneIn**.
- Find what you played recently on every service, as in the Sonos app.
- Save presets: music, rooms and volume together, started in one tap.
- Play, queue and shuffle playlists, albums, tracks and stations on your Sonos speakers.
- See and reorder the queue, and save it as a Sonos playlist.
- Turn crossfade on or off, and adjust the sound of each speaker.
- Group speakers, save your groups and set a sleep timer.
- Start music automatically at a set time or when someone enters a room, with a gradual volume ramp.

### Five cards

- **Sonos Catalogue Player**: the complete player, for a whole page.
- **Sonos Catalogue Player Mini**: a compact player for any dashboard.
- **Sonos Catalogue System**: every room at a glance, with its music, volume and group.
- **Sonos Catalogue Bar**: a slim playback bar.
- **Sonos Catalogue**: browse and start music from a regular card.

### Also included

- Classic, Glassy and Sonos themes.
- English, French, Spanish and Italian.
- `play`, `play_playlist` and `play_station` actions for your automations.

### Requirements

- Home Assistant 2026.12 or later, with the official Sonos integration.
- A Sonos account without two-factor authentication.

See the [README](https://github.com/CharlesP44/Sonos_Catalogue#readme) for installation and options. This integration is not affiliated with Sonos, Amazon, Apple, Spotify, Deezer or TuneIn.
