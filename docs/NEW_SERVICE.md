# 🎵 How to request a music service

Is your music service missing from Sonos Catalogue? You can help to add it, even if you know nothing about programming.

A small **diagnostics file** does most of the work: it shows how Sonos answers for your service. Without it, a service cannot be studied.

**[➡️ Open a music service request](https://github.com/CharlesP44/Sonos_Catalogue/issues/new?template=music_service.yml)** once you have the file.

## Before you start

-   Check the [services already supported](https://github.com/CharlesP44/Sonos_Catalogue#music-services).
-   Check the [existing requests](https://github.com/CharlesP44/Sonos_Catalogue/issues?q=is%3Aissue+label%3A%22new+service%22). If someone has already asked for your service, add a 👍 to that request and offer your help to test it, instead of opening a new one.
-   You need Sonos Catalogue **1.4.0 or later**, connected to your Sonos account.

## 1. Add the service in the Sonos app

1.  In the **Sonos app**, add the music service to your system.
2.  Play some music from it, to check that it works.

If the service does not exist in the Sonos app, Sonos Catalogue cannot add it.

## 2. Download the diagnostics file

1.  In Home Assistant, open `Settings > Devices & services > Sonos Catalogue`.
2.  Select `Configure` (⚙️), then `Diagnostics file`.
3.  Click the file to download it. It can take a few seconds to prepare.

Always download the file **after** adding the service in the Sonos app.

## 3. Check the file

Open the file with any text editor and look for `"supported": false`. Your service should appear just above, with its technical name:

```json
"service": "com.example.sonos",
"service_id": 12345,
"speaker_service_id": 48,
"supported": false,
```

If it does not, check that the service works in the Sonos app, then download the file again.

| The file contains | It never contains |
| :--- | :--- |
| The services linked to your Sonos system | Your email address, password or session |
| The structure of the answers from Sonos: field names and types | Your account identifiers |
| The models and software versions of your speakers | The names of your speakers and rooms |
| Your Home Assistant and Sonos Catalogue versions | Titles, artists and playlist names |
| The dates of the connections to Sonos | Your other integrations |

## 4. Send your request

1.  Open the **[music service request form](https://github.com/CharlesP44/Sonos_Catalogue/issues/new?template=music_service.yml)**. You need a free GitHub account.
2.  Write the name of the service. Make one request per service.
3.  Drop the file in the **Diagnostics** box. Do not paste its content.
4.  Say whether you could test the service, then submit the form.

### If the file cannot be downloaded

Say so in the **Diagnostics** box, and copy the lines about Sonos Catalogue into the **Logs** box. You find them in `Settings > System > Logs`, by searching for `sonos_catalogue`. Read them first, and remove anything private. Logs are not needed otherwise.

## What happens next

1.  **Study**: the file shows whether the service can be browsed, searched and played.
2.  **Test version**: if it looks possible, a test version is prepared.
3.  **Your test**: you try it on your own speakers. The file cannot prove that the music really starts, so this step matters.
4.  **Release**: if everything works, the service is added to a next version.

A request does not guarantee that the service can be added, nor when. It depends on what Sonos makes available: some services, for example, offer no search or only radio stations.

Thank you for your help! 🙏
