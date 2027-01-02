# <img src="custom_components/sonos_catalogue/brand/icon.png" alt="Sonos Catalogue" width="28" height="28"/> Sonos Catalogue - Home Assistant Integration

Unofficial integration that brings the music catalogues linked to your Sonos system into Home Assistant, with a real music player for your dashboards.

Browse your playlists, search for a track or a station and play it on your speakers without leaving Home Assistant.

[![GitHub Sponsors](https://img.shields.io/badge/GitHub-Sponsor-ea4aaa?logo=githubsponsors&logoColor=white)](https://github.com/sponsors/CharlesP44) [![Ko-fi](https://img.shields.io/badge/Ko--fi-Support-FF5E5B?logo=ko-fi&logoColor=white)](https://ko-fi.com/CharlesP44) [![Version](https://img.shields.io/github/v/release/CharlesP44/Sonos_Catalogue)](https://github.com/CharlesP44/Sonos_Catalogue/releases) [![Downloads](https://img.shields.io/github/downloads/CharlesP44/Sonos_Catalogue/total?label=downloads)](https://github.com/CharlesP44/Sonos_Catalogue/releases) [![HACS Validation](https://github.com/CharlesP44/Sonos_Catalogue/actions/workflows/hacs.yml/badge.svg)](https://github.com/CharlesP44/Sonos_Catalogue/actions/workflows/hacs.yml) [![HassFest Validation](https://github.com/CharlesP44/Sonos_Catalogue/actions/workflows/hassfest.yml/badge.svg)](https://github.com/CharlesP44/Sonos_Catalogue/actions/workflows/hassfest.yml)

![Sonos Catalogue Player, Glassy theme](images/player-glassy.png)

## 💡 Why this integration?

I use Sonos speakers at home, and I could not add Amazon Music to Music Assistant. So I decided to build my own solution, at first only for personal use.

It then grew beyond that first need: the main music services are now supported (**Amazon Music, Apple Music, Spotify, Deezer, YouSee, Plex, TuneIn, Calm Radio, iHeartRadio and Rova**, along with Sonos Radio), and I am sharing it with everyone who has Sonos speakers and Home Assistant.

## ✨ What you can do

**Browse and search**

-   Open the playlists, albums, artists and stations of each music service.
-   Search for a track, an album, an artist, a playlist or a radio station, and show only the kind of result you want.
-   Choose the page on which the player opens: home, or your favourite service.
-   Pin your favourites to the home page and find what you played recently, on every service.
-   From the current track, go to its artist or album, or start its radio.

**Play**

-   Save presets: music, rooms and volume together, started in one tap.
-   Play now, play next or add to the queue; shuffle, or start at a given track.
-   Send a whole playlist or album to the speaker at once, so it starts quickly.
-   See the queue with its artwork, drag tracks to reorder them, remove some, or save it all as a Sonos playlist.
-   Turn crossfade on or off.
-   Set a sleep timer from 15 minutes to 2 hours.

**Control your speakers**

-   Play and pause, skip, seek, shuffle and repeat.
-   Set the volume of each speaker, or of the group.
-   Adjust the sound of each speaker: bass, treble, balance, loudness and, on home theatre speakers, night sound and speech enhancement.
-   Group and ungroup speakers, and save your groups to use them again in one tap.

**Automate**

-   Play music at a set time, or the first time someone enters a room, with a volume that rises gently. These are ordinary Home Assistant automations, created from the player.
-   Use the actions in your own automations and scripts.

**Make it yours**

-   Three themes: Classic, Sonos (both light or dark, like Home Assistant) and Glassy.
-   Four languages: English, French, Spanish and Italian. The cards follow the language of each Home Assistant user.
-   Made for phones, tablets and wall panels as well as computers.

| Automatic music | Search |
| :---: | :---: |
| ![Automatic music page](images/automatic.png) | ![Search page](images/search.png) |
| **Now playing and queue** | **Speaker groups** |
| ![Now playing page with the queue](images/player-classic.png) | ![Choosing the speakers](images/speakers.png) |
| **Sonos theme** | **Options of the current track** |
| ![Player with the Sonos theme](images/player-sonos.png) | ![Options of the current track](images/track-options.png) |

### Music services

| Service | Your library | Search | Playback |
| :--- | :---: | :---: | :---: |
| **Amazon Music** | ✅ | ✅ | ✅ |
| **Apple Music** | ✅ | ✅ | ✅ |
| **Spotify** | ✅ | ✅ | ✅ |
| **Deezer** | ✅ | ✅ | ✅ |
| **YouSee** | ✅ | ✅ | ✅ |
| **Plex** | ✅ | ✅ | ✅ |
| **Sonos Radio** | – | ✅ | ✅ |
| **TuneIn** | – | ✅ | ✅ |
| **Calm Radio** | – | ✅ | ✅ |
| **iHeartRadio** | – | ✅ | ✅ |
| **Rova** | – | ✅ | ✅ |

Only the services **already linked in the Sonos app** are shown. A service linked later appears by itself within 6 hours, or as soon as you reload the integration. In Apple Music, Sonos only searches artists and tracks: open an artist to see the albums. TuneIn shows live radio stations only, not podcasts or genre folders. Calm Radio stations are arranged by category; the search looks at the names of the stations and categories. Stations with a small padlock on their artwork are reserved for Calm Radio Premium members: without a subscription, they do not start. iHeartRadio and Rova show radio stations only, not podcasts. Plex shows the music of your own server, which must be reachable by Sonos; its radio stations are not available.

When the same service is linked several times in the Sonos app, for example one Apple Music account per person, its page lets you choose the account. Changing it does not touch the music that is playing. **Use by default** keeps the displayed account for your Home Assistant user.

Is your music service missing? **[Read how to request it](https://github.com/CharlesP44/Sonos_Catalogue/blob/main/docs/NEW_SERVICE.md)**: no technical knowledge is needed.

---

## 🛠️ Installation

<!-- ha-marketplace:exclude-start -->
**Requirements**

-   Home Assistant **2026.12** or later.
-   The official [Sonos](https://www.home-assistant.io/integrations/sonos/) integration, already set up.
-   A Sonos account (email address and password).

### From the Marketplace

Since Home Assistant 2026.11, the built-in Marketplace (`Settings > Marketplace`) replaces HACS.

[![Open in the Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=CharlesP44&repository=Sonos_Catalogue&category=integration)

1.  Click the button above, or search for `Sonos Catalogue` in the Marketplace.
2.  Click `Install`, then restart Home Assistant if it asks you to.
3.  In `Settings > Devices & services`, add `Sonos Catalogue` and enter your Sonos account.
<!-- ha-marketplace:exclude-end -->

### ⚙️ Options

In `Settings > Devices & services > Sonos Catalogue > Configure`, clear the services you do not want to see.

## 🎵 The cards

Five cards are included. They load by themselves: there is no resource to declare. In your dashboard, choose `Add card`, then search for `Sonos Catalogue`.

> [!NOTE]
> The tile of the **Sonos Catalogue device** is not the player: it only shows the state of the connection and your playlists. If you see a small tile with the logo and no controls, add one of the cards below instead. You can also choose `Manual` and paste its type, for example `type: custom:sonos-catalogue-player`.

The cards find your speakers through the official [Sonos](https://www.home-assistant.io/integrations/sonos/) integration, which must be set up first.

| Card | Type | Best for |
| :--- | :--- | :--- |
| **Sonos Catalogue Player** | `custom:sonos-catalogue-player` | A whole page: the complete music player. |
| **Sonos Catalogue Player Mini** | `custom:sonos-catalogue-mini` | A small spot in any dashboard. |
| **Sonos Catalogue System** | `custom:sonos-catalogue-system` | Every room at a glance: music, volume and groups. |
| **Sonos Catalogue Bar** | `custom:sonos-catalogue-bar` | A slim playback bar, at the top or bottom of a page. |
| **Sonos Catalogue** | `custom:sonos-catalogue-card` | Browsing and starting music, in a regular card. |

All of them work without any option: they then show all your Sonos speakers.

### Sonos Catalogue Player

Everything is here: home page, search, now playing, queue, speaker groups, sleep timer and automatic music. Use it in a **Panel** view, so that it fills the whole page.

```yaml
type: custom:sonos-catalogue-player
speakers:
  - entity: media_player.living_room
    name: Living room
  - entity: media_player.kitchen
    name: Kitchen
groups:
  - name: Downstairs
    speakers:
      - entity: media_player.living_room
        volume: 25
      - entity: media_player.kitchen
        volume: 20
```

| Option | Default | Purpose |
| :--- | :--- | :--- |
| `speakers` | All | Speakers to show, each with an optional name. |
| `theme` | User's choice | `classic`, `glassy` or `sonos`. Without this option, the theme is chosen in the player. |
| `title` | Your sound system | Title of the home page. |
| `groups` | None | Ready-made groups: `name`, then `speakers` (with `entity` and `volume`). |
| `animated_background` | `true` | Animated background based on the artwork. |
| `start_page` | `home` | Page shown when the player opens: `home`, or the name of a service, for example `Apple Music`. |
| `home_sections` | All | Sections of the home page, in the order you want. The ones you leave out are hidden. |

The sections are `presets`, `recently_played`, `services`, `pinned`, `sonos_favourites`, `sonos_playlists` and `sources`. For example, to start with the music and hide the presets:

```yaml
type: custom:sonos-catalogue-player
home_sections:
  - recently_played
  - services
  - pinned
```

Each Home Assistant user can choose their own start page in the player: open the track being played, then `More options > Open the player on`. This choice comes before `start_page`. A link can also open a given page: `/my-dashboard/player?sonos_start=apple-music`.

Only Home Assistant administrators can create schedules on the automatic music page.

### One player per room

To give a room its own player, for example a child's bedroom, list only its speaker:

```yaml
type: custom:sonos-catalogue-player
speakers:
  - entity: media_player.kids_room
    name: Emma's room
```

Put each player in its own view, then choose who sees it in the **Visibility** tab of the view settings. Pinned items, presets, saved groups, the start page and the default account of each service belong to each Home Assistant user. The music services and the recently played list are shared, as they come from the same Sonos account.

This only changes what is shown: it is not a parental control.

### Sonos Catalogue Player Mini

<img src="images/mini-player.png" alt="Sonos Catalogue Player Mini" width="300"/>

Artwork, playback, volume, choice of speakers and of music, in a compact card. It can also open the full player.

```yaml
type: custom:sonos-catalogue-mini
link: /my-dashboard/player
speakers:
  - entity: media_player.living_room
    name: Living room
```

| Option | Default | Purpose |
| :--- | :--- | :--- |
| `link` | None | View of the full player, opened by the button at the top left. It opens with the speaker selected on this card. |
| `theme` | `glassy` | `classic`, `glassy` or `sonos`. |
| `height` | Automatic | Fixed height, in pixels. |
| `choose_music` | `inline` | **Choose music** button: `inline` opens the list in the card, `popup` in a window, `hidden` removes the button. |
| `start` | Last used | Speaker selected when the card opens. |
| `speakers`, `groups` | | Same as the full player. |

For a small space, for example a tablet, set a low `height` and open the list of music in a window:

```yaml
type: custom:sonos-catalogue-mini
theme: sonos
height: 292
choose_music: popup
link: /my-dashboard/player
```

### Sonos Catalogue System

<img src="images/system-card.png" alt="Sonos Catalogue System card" width="640"/>

One tile per room or group: what is playing, play and pause, volume. The speaker button adds or removes rooms and sets the volume of each one.

```yaml
type: custom:sonos-catalogue-system
link: /my-dashboard/player
```

### Sonos Catalogue Bar

<img src="images/playback-bar.png" alt="Sonos Catalogue Bar" width="820"/>

Playback in a single strip, colored after the artwork. It takes two rows on a narrow screen, or three with the previous and next buttons (`track_buttons`).

```yaml
type: custom:sonos-catalogue-bar
link: /my-dashboard/player
track_buttons: true
```

Options of these two cards:

| Option | Default | Purpose |
| :--- | :--- | :--- |
| `link` | None | View of the full player, opened by tapping the room or the track. It opens with the speaker selected on this card. |
| `theme` | `sonos` | `classic`, `glassy` or `sonos`. |
| `title` | Your sound system | Title of the System card. Leave it empty (`""`) to hide it. |
| `track_buttons` | `false` | Bar card only: `true` also shows the previous and next buttons on a narrow card, on their own row. |
| `start` | Last used | Speaker selected when the card opens. |
| `speakers` | All | Speakers to show, each with an optional name. |

### Sonos Catalogue

<img src="images/catalogue-card.png" alt="Sonos Catalogue card" width="420"/>

Choose the speakers, browse or search, and play. This card uses the colors of your Home Assistant theme.

```yaml
type: custom:sonos-catalogue-card
speakers:
  - entity: media_player.living_room
    name: Living room
```

| Option | Default | Purpose |
| :--- | :--- | :--- |
| `speakers` | All | Speakers to show, each with an optional name. |

## 🧰 Actions

| Action | Purpose |
| :--- | :--- |
| `sonos_catalogue.play_playlist` | Plays a playlist by name: one of yours, or a public one. |
| `sonos_catalogue.play_station` | Finds a Sonos Radio, TuneIn, Calm Radio, iHeartRadio or Rova station by name and plays it. |
| `sonos_catalogue.play` | Plays one specific item (used by automatic music). |

`volume` (in %) and `ramp` (in seconds) are optional everywhere. The ramp stops if someone changes the volume.

```yaml
action: sonos_catalogue.play_playlist
data:
  entity_id: media_player.kitchen
  playlist: Jazz Classics
  shuffle: true
  volume: 20
  ramp: 300
```

`play_playlist` works with Amazon Music, Apple Music, Spotify, Deezer, YouSee and Plex. It looks in your own playlists first, then for a public playlist with exactly the same name. If two services have a playlist with that name, choose one with `service`: `amazon_music`, `apple_music`, `spotify`, `deezer`, `yousee` or `plex`.

Some shared Amazon Music playlists reach Sonos without any track, although they play in the Amazon Music app. When you start one, from an action or from the cards, the integration plays a public copy with exactly the same name. Its tracks can differ a little.

```yaml
action: sonos_catalogue.play_station
data:
  entity_id:
    - media_player.living_room
    - media_player.kitchen
  station: Jazz
  volume: 15
```

Several speakers in `entity_id` are grouped automatically.

## 📊 Entities

| Entity | Purpose |
| :--- | :--- |
| **Connection** | Whether the Sonos account is connected, with the last check, the last error and the version. |
| **Session end** | When the current session expires. It is renewed automatically. |
| **Playlists** | Number of Amazon Music playlists, with their list as an attribute. |
| **Test connection** (button) | Signs in again to check the account, or renews the session if the password is not kept. |

## 🔒 Stored data

The credentials are only sent to Sonos. You choose what happens to the password with **Keep the password**, when you add the integration:

| Keep the password | What is stored | If the Sonos session ends |
| :--- | :--- | :--- |
| **On** (default) | Email address, session and password. | Home Assistant signs in again by itself. |
| **Off** | Email address and session only. | Home Assistant asks you for the password again. |

The session is renewed automatically 4 times a day. It can still end, for example if Home Assistant stays off for more than 10 days.

To change your choice later: `Settings > Devices & services > Sonos Catalogue`, then `Reconfigure` in the ⋮ menu. Backups made before that may still contain the password.

Everything is stored in the Home Assistant configuration (`/config/.storage`), **which is not encrypted**. Protect access to that folder and to your backups: even without the password, the session gives access to the Sonos web player.

## 🩺 Diagnostics

To report a problem or an unsupported service, download the diagnostics file: `Settings > Devices & services > Sonos Catalogue`, then `Configure` (⚙️) and `Diagnostics file`.

The file only concerns Sonos Catalogue. It lists the services linked to your Sonos system, supported or not, and the **structure** of the answers from Sonos: field names and types, without titles, names or addresses. Your email address, password, session and account identifiers are never included. It also contains your Home Assistant version, and the models and software versions of your speakers, without their names.

To ask for a new music service, follow the **[step-by-step guide](https://github.com/CharlesP44/Sonos_Catalogue/blob/main/docs/NEW_SERVICE.md)**, then use the **[music service request form](https://github.com/CharlesP44/Sonos_Catalogue/issues/new?template=music_service.yml)**.

## ⚠️ Good to know

-   The catalogue comes from the play.sonos.com website, which has no documented public interface for this use. **A change at Sonos can break the integration** until an update is released.
-   Sonos does not currently offer two-factor authentication for its accounts, so there is nothing to set up. If Sonos adds it one day, the integration will have to be updated.
-   Service logos and artwork are loaded from the servers of Sonos and of the music services.
-   Playback is controlled directly on your speakers, over your local network.
-   A Home Assistant user who may only control certain speakers sees and controls only those in the cards.

---

### 👨‍💻 Contributing and support

🧑‍💻 Author: @CharlesP44

This integration is a personal project maintained in my free time. If you find a bug or have a suggestion, please **[open an issue on GitHub](https://github.com/CharlesP44/Sonos_Catalogue/issues/new/choose)**. Translation fixes are welcome too.

---

## ☕ Support

I develop this integration in my free time. If you find it useful, you can support me:

- [Ko-fi](https://ko-fi.com/CharlesP44): no GitHub account needed
- [GitHub Sponsors](https://github.com/sponsors/CharlesP44): with a GitHub account

Thank you! 🙏

---

## 📄 License

This project is released under the MIT license. See the [LICENSE](LICENSE) file for details.

**Disclaimer:** this integration is not affiliated with, maintained by or sponsored by Sonos, Amazon, Apple, Spotify, Deezer, YouSee, Plex, TuneIn, Calm Radio, iHeartRadio or Rova. All names and trademarks belong to their respective owners.
