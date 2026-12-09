<p align="center">
  <img src="docs/assets/Lumaire_Banner.png" alt="Lumaire: an Android TV media client for the provider you already use" width="100%">
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Android%20TV-8.0%2B%20(API%2026)-3DDC84?logo=android&logoColor=white" alt="Android TV 8.0 or newer">
  <img src="https://img.shields.io/badge/Kotlin-2.2-7F52FF?logo=kotlin&logoColor=white" alt="Kotlin 2.2">
  <a href="LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue.svg" alt="MIT License"></a>
</p>

# Lumaire (formerly AtlasTV)

Lumaire is an Android TV app for watching movies, TV shows, and live channels from a media service you already subscribe to. Everything is built for a TV remote: you move through rows of title cards with the arrow buttons, pick up where you left off, and keep a watchlist.

> [!IMPORTANT]
> **Lumaire does not include any content or provider.** It is only the app. You must bring your own authorized provider account, which you enter in **Settings** on the TV. Lumaire connects to providers that use the Xtream Codes API. No provider address, login, or media comes with this repository.

I built Lumaire because the TV apps I tried were slow to scroll, lost my place in a show, and fell over when a server hiccuped. It is a chance to show how I design for a remote and a slow streaming box, where every wait is noticeable.

## Table of Contents

- [Features](#features)
- [Quick Start](#quick-start)
- [Usage](#usage)
- [Architecture](#architecture)
- [Running the Tests](#running-the-tests)
- [Performance](#performance)
- [FAQ](#faq)
- [Project Layout](#project-layout)
- [License](#license)

## Features

- **Made for the remote.** Every screen works with the arrow buttons and the select button. There is no touch screen or mouse needed.
- **Home screen.** A large featured title, a *Continue Watching* row, and genre rows such as Comedy or Drama.
- **Movies, Shows, and Live TV.** Browse by category, sort, and search inside each section. Shows list every season and episode.
- **One search box.** *Search* looks across movies and shows at once.
- **My List.** Add any movie or show to a watchlist.
- **Resume anywhere.** Lumaire saves how far you got in each title, so *Resume* starts where you stopped. *Start over* is one button away.
- **Autoplay.** The next episode can start when the current one ends (you can turn this off in Settings).
- **Audio and subtitles.** Change the audio track or subtitles while a video plays.
- **Backup servers.** If your provider gives you more than one address, Lumaire can switch to a backup when the main one fails, without losing your place.
- **Fast catalog.** The full catalog is saved on the TV, so rows and search do not wait on the internet. It refreshes once a day in the background.

## Quick Start

### Prerequisites

- [Git](https://git-scm.com/downloads)
- [Android Studio](https://developer.android.com/studio), which includes the Android SDK and a Java 17 runtime. Install **Android SDK Platform 36** from its SDK Manager.
- [Python 3](https://www.python.org/downloads/), to prepare the genre data
- An Android TV, Google TV, or streaming box (Android 8.0 or newer), or an Android TV emulator from Android Studio
- Your own provider account (see the note above)

### 1. Get the code

```shell
git clone https://github.com/Zachgille/Lumaire.git
cd Lumaire
```

### 2. Prepare the genre data

Lumaire uses public IMDb data to sort titles into genre rows on the Home screen. This data is licensed for **personal, non-commercial use only**, so it is not stored in this repository. Read the [IMDb dataset terms](https://developer.imdb.com/non-commercial-datasets/), then run the script once. It downloads the data, checks it, and saves it in a private `.local-discovery` folder on your computer.

```shell
python scripts/prepare-imdb-discovery.py
```

### 3. Build the app

**Windows (PowerShell).** This is the setup I test on.

```powershell
.\gradlew.bat assembleDebug
```

**macOS or Linux**

```shell
./gradlew assembleDebug
```

If the build says it cannot find Java or the SDK, point Android Studio at the SDK or set `ANDROID_HOME`. On Windows, `scripts\setup-windows-android-env.ps1` sets `JAVA_HOME` and `ANDROID_HOME` for your user account, and `scripts\check-windows-android-env.ps1` checks them.

### 4. Install it on your TV

1. On the TV, turn on developer options: **Settings → System → About**, then press **Android TV OS build** seven times.
2. In **Developer options**, turn on **USB debugging** (some TVs call it **Network debugging**).
3. Connect your computer to the TV with a USB cable, or over your home network:

   ```shell
   adb connect <your-tv-ip-address>
   ```

4. Install the app:

   ```shell
   ./gradlew installDebug
   ```

   On Windows, use `.\gradlew.bat installDebug`.

Lumaire now appears in the TV's app row. No provider details are needed to build or install it.

## Usage

### First-time setup

1. Open Lumaire and go to **Settings**.
2. Choose **Set up provider**.
3. Enter your provider's **Base URL**, **Username**, and **Password**.
4. Choose **Test connection**. You should see *Connection successful*.
5. Choose **Save provider**. Lumaire downloads your catalog and shows *Library ready* when it is done.
6. Go to **Home** and start watching.

You only do this once. Your details are kept in the app's private storage on the TV, and Lumaire removes your login from any web address it writes to its logs.

### Home

The featured title sits at the top with *Resume* and *Episodes* buttons. *Continue Watching* below it shows each title's progress bar and how much time is left. **Edit** lets you remove titles from that row.

<p align="center">
  <img src="docs/assets/Lumaire_Home.jpg" alt="Lumaire Home screen with a featured show and a Continue Watching row" width="85%">
</p>

### A show's page

Each show lists its seasons on the left and episodes on the right. **Play** starts the episode named on the button, and **+ Watchlist** adds the show to My List.

<p align="center">
  <img src="docs/assets/Lumaire_Series.jpg" alt="A show's page with a Play button, Watchlist button, seasons and episodes" width="85%">
</p>

*Screenshots were taken on an Onn streaming box using my own provider account. The titles and artwork come from that provider, not from Lumaire.*

### Settings you might use

- **Backup servers.** Add up to two other addresses for the same account. Lumaire tries them if the main address stops responding.
- **Autoplay.** Turn automatic next episodes on or off.
- **Refresh Library.** Download the latest catalog now instead of waiting for the daily refresh.

## Architecture

Lumaire is a single Android app with no server of its own. The TV talks directly to your provider, and everything Lumaire saves stays on the TV.

<p align="center">
  <img src="docs/assets/Lumaire_System_Overview.png" alt="Lumaire system overview diagram" width="100%">
</p>

**Main parts**

- **App screens.** Built with Jetpack Compose for TV. Each section (Home, Search, Shows, Movies, My List, Live TV, Settings) has a state holder that loads data and remembers where your focus was.
- **Catalog sync** (`data/catalog`). Downloads movie and show lists through the Xtream Codes API with OkHttp, then saves them to the database. It runs when you save your provider, and again every 24 hours with WorkManager. If a refresh fails, it retries later.
- **Room database** (`data/db`). The local copy of the catalog, plus your watchlist and watch progress. The schema has a numbered history in `app/schemas` so updates keep your data.
- **IMDb data** (`data/discovery`). The genre and rating data you prepared in Quick Start, packed into the app at build time. The build checks its fingerprint so a damaged file is not used.
- **Player** (`playback`). Uses AndroidX Media3 (ExoPlayer). It saves progress while you watch, handles autoplay, and retries on a backup server when a stream fails.
- **Artwork loading** (`ui/media`). Downloads posters for the cards you can see first, then the ones nearby. Two cards that need the same image share one download.

Lumaire saves the catalog on the TV so that browsing never waits on the provider. Scrolling a row, searching, or opening a show reads from the database, which is much faster than a network request on a slow streaming box. The provider is only contacted for the daily refresh, for show details, and for the video itself.

Live TV works a little differently. Channel lists change often, so Lumaire loads them from the provider when you open Live TV and keeps a small copy in a file to show right away next time.

> The code still uses the package name `com.atlas.atlastv`. Android treats a new package name as a different app, so keeping it means people who installed AtlasTV keep their saved provider, watchlist, and progress when they update. New build settings use the `LUMAIRE_` prefix; the older `ATLASTV_` settings still work.

The diagram is drawn from code in [`docs/assets/make_diagrams.py`](docs/assets/make_diagrams.py), and the banner in [`docs/assets/make_banner.py`](docs/assets/make_banner.py). Run either with Python and Matplotlib to redraw it.

## Running the Tests

| What it checks | Command (Windows) |
| --- | --- |
| 800+ fast tests on your computer: parsers, catalog mapping, screen state, playback rules | `.\gradlew.bat testDebugUnitTest` |
| 500+ tests that run on a connected TV or streaming box | `.\gradlew.bat connectedDebugAndroidTest` |
| The same device tests, with a check that a real device (not an emulator) is connected | `.\scripts\run-connected-debug-tests.ps1` |
| The IMDb data preparation script | `python scripts\tests\test_imdb_discovery.py` |

On macOS or Linux, use `./gradlew` instead of `.\gradlew.bat`.

The tests use made-up provider data from the `testdata` folder, so they do not need a provider account. The device tests run against the debug app on the device.

## Performance

These measurements are from a real Onn streaming box, the kind of low-cost device Lumaire is built for.

- **Home rows.** The eight genre rows for each section now share one database query instead of running their own. Across three paired runs, the rows came out in the same order and the median time to load them dropped from **1,232 ms to 745 ms**.
- **Artwork.** Posters you can see load before posters that are only queued. Requests for the same image share one download, and disk and network work have separate limits so one cannot block the other.
- **Playback recovery.** After a failure that a retry can fix, the player can switch to a backup server and keep the same episode and position. Login errors and unsupported video formats are handled separately, because retrying will not fix them.

## FAQ

**Does Lumaire come with any channels, movies, or shows?**
No. Lumaire is only the app. You need your own provider account, which you enter in Settings.

**The build fails with "Missing personal discovery snapshot."**
You need to prepare the genre data first. Run `python scripts/prepare-imdb-discovery.py`, then build again.

**The build cannot find Java, or says the Java version is wrong.**
Lumaire needs Java 17. Android Studio includes it. Set `JAVA_HOME` to that folder, or on Windows run `scripts\setup-windows-android-env.ps1`.

**`adb` says no devices are found.**
Check that developer options and USB (or network) debugging are on, and that the TV and computer are on the same network. Run `adb devices`. If the TV shows a prompt asking you to allow debugging, accept it.

**Test connection fails.**
Check that the Base URL includes `http://` or `https://` and the port number if your provider uses one, for example `http://example.com:8080`. Check your username and password for typos. If your provider has a second address, add it under **Backup servers**.

**I updated from AtlasTV. Will I lose my watchlist?**
No. Lumaire installs over AtlasTV and keeps your saved provider, watchlist, and progress.

**What is `debug-secrets.properties.example`?**
It is optional and only for development. If you copy it to `debug-secrets.properties` and fill it in, a debug build fills in the provider settings for you on first launch. That file is ignored by Git, so your login is never committed.

## Project Layout

| Folder | What is in it |
| --- | --- |
| `app/src/main/java/com/atlas/atlastv/ui` | The screens: home, movies, series, live TV, search, My List, settings |
| `app/src/main/java/com/atlas/atlastv/data` | Catalog sync, the Room database, and the IMDb genre data |
| `app/src/main/java/com/atlas/atlastv/playback` | Watch progress, autoplay, and playback recovery |
| `app/src/main/java/com/atlas/atlastv/xtream` | The provider API client and its data parsers |
| `app/src/test`, `app/src/androidTest` | Computer tests and device tests |
| `app/schemas` | The database schema history |
| `scripts` | Setup, data preparation, and device test scripts |
| `testdata` | Made-up provider responses used by the tests |
| `docs/assets` | README images and the code that draws them |

## License

The Lumaire source code is released under the [MIT License](LICENSE).

The IMDb data that `prepare-imdb-discovery.py` downloads is not part of this repository and is not covered by this license. It is for personal, non-commercial use under [IMDb's terms](https://developer.imdb.com/non-commercial-datasets/). Lumaire does not include or provide any media, and you are responsible for using it only with content you are authorized to watch.
