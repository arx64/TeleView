# Telegram Media Library

## Advanced Local Media Gallery, Player, Downloader & File Manager

> **Project goal:** Build a fully functional Windows application that
> browses, previews, plays, downloads, and manages photos and videos
> stored in Telegram's Android app directory. The Android device is
> accessed through ADB over USB or Wi-Fi. The application must not
> require root and must never modify or delete source files on the
> phone.

------------------------------------------------------------------------

## 1. Project Overview

Build **Telegram Media Library**, a local web-based media library
inspired by Google Photos, Plex, Jellyfin, and Windows Media Library.

The application must provide four main capabilities:

1.  **Media Gallery** --- browse photos, videos, and documents from
    Telegram storage.
2.  **Media Player** --- view full-resolution photos and play videos.
3.  **Media Downloader** --- download one file, selected files, folders,
    or all indexed media to Windows.
4.  **File Manager** --- manage downloaded files and temporary cache on
    the PC.

Primary requirements:

-   No Android root required.
-   Read media from the Android device through ADB.
-   Support USB ADB and Wireless ADB.
-   Show thumbnails and metadata.
-   Automatically refresh the media index.
-   Download original files without compression or quality loss.
-   Keep source files on Android unchanged.
-   Do not permanently copy the entire media collection to the PC unless
    the user requests it.

## 2. Target Environment

### Android device

-   Android 12.
-   Xiaomi device.
-   Not rooted.
-   USB debugging enabled.
-   Wireless debugging / ADB TCP/IP supported when available.
-   Telegram Messenger installed.

### Windows PC

-   Windows 10 or Windows 11.
-   Python 3.12 or newer.
-   Android SDK Platform Tools (ADB).
-   FFmpeg and FFprobe.

### Telegram source directory

Primary directory:

``` text
/sdcard/Android/data/org.telegram.messenger/files/Telegram/
```

Support available folders such as:

-   `Telegram Video`
-   `Telegram Images`
-   `Telegram Documents`
-   Other discovered subfolders

Do not assume every folder exists. Detect folders dynamically and report
inaccessible or missing directories clearly.

**Important:** Android 12 storage restrictions and device firmware
behavior may affect ADB access. Validate access to the exact source path
before building the rest of the application. Do not claim access is
guaranteed.

## 3. Technology Stack

### Backend

-   Python 3.12+
-   Flask
-   ADB invoked through Python `subprocess`
-   Pillow for image thumbnails and metadata
-   FFmpeg / FFprobe for video thumbnails and metadata
-   SQLite for indexed file metadata, download jobs, and settings

### Frontend

-   HTML5
-   CSS3
-   Vanilla JavaScript
-   Fetch API
-   HTML5 Video

### Storage

-   SQLite database for metadata and job state.
-   Thumbnail cache on Windows.
-   Temporary media cache on Windows.
-   User-selected download destination for permanent downloads.

Avoid heavy frameworks unless there is a demonstrated need.

## 4. ADB Connection Manager

Support USB and wireless connections.

### 4.1 USB ADB

Implement:

-   Detect connected Android devices using `adb devices`.
-   Show device serial, model, and Android version.
-   Show `device`, `unauthorized`, `offline`, and disconnected states.
-   Connect, disconnect, and reconnect controls where applicable.
-   Detect cable removal and reconnection.
-   Display actionable troubleshooting messages.

### 4.2 Wireless ADB

Support both methods where available:

1.  Android Wireless Debugging pairing using pairing code and pairing
    port.
2.  ADB TCP/IP connection using device IP and connection port, when
    supported.

Implement:

-   IP address and port input.
-   Separate pairing port and connection port fields.
-   Pair and connect actions.
-   Disconnect action.
-   Previously paired device discovery where possible.
-   Reachability checks.
-   Reconnection with bounded exponential backoff.
-   Clear error handling for wrong pairing codes, expired pairing
    sessions, changed IP addresses, and unavailable devices.

Never assume the pairing port and connection port are the same.

### 4.3 Connection Selection

-   Prefer USB when the same device is available through USB and Wi-Fi.
-   Allow manual connection selection.
-   Avoid conflicting concurrent sessions.
-   Display active connection type.
-   Preserve application state when a device disconnects.
-   Do not repeatedly retry forever.

### 4.4 Connection Dashboard

Display:

-   Connection type: USB / Wi-Fi.
-   Connection status.
-   Device model and serial.
-   Android version.
-   IP address when applicable.
-   Last connected time.
-   Last successful synchronization.
-   Reconnect control.

Do not store pairing codes or other sensitive credentials permanently.

## 5. Media Browser and Indexing

Read the Telegram directory through ADB.

Features:

-   Discover available folders and nested directories.
-   List photos, videos, and documents.
-   Show filename, extension, size, and modification time when
    available.
-   Sort by name, size, and date.
-   Search by filename.
-   Filter by category and folder.
-   Use pagination or lazy loading for large collections.
-   Handle inaccessible files and folders gracefully.
-   Avoid loading every file's contents into memory.

Use a stable media identifier based on the canonical relative path and
appropriate metadata. Validate every requested path against the
configured Telegram root to prevent path traversal.

Store indexed metadata in SQLite. Reconcile the index with the device
during synchronization.

## 6. Thumbnail Generator

### Photos

Use Pillow to:

-   Generate resized thumbnails while preserving aspect ratio.
-   Support JPEG, PNG, WebP, GIF, and BMP where practical.
-   Handle EXIF orientation.
-   Avoid loading full-resolution images unnecessarily.
-   Cache thumbnails on the PC.

### Videos

Use FFmpeg to:

-   Extract representative preview frames.
-   Generate thumbnails in the background.
-   Read duration, dimensions, and codec information using FFprobe.
-   Cache generated thumbnails.
-   Avoid regenerating thumbnails when the source metadata has not
    changed.

Show a placeholder if a thumbnail cannot be generated.

## 7. Photo Viewer

Implement:

-   Full-resolution photo viewing.
-   Zoom in and zoom out.
-   Fit-to-screen.
-   Previous and next navigation.
-   Keyboard navigation.
-   Fullscreen mode.
-   Filename and available metadata display.
-   Optional download-original action.

Do not reduce the quality of downloaded originals.

## 8. Video Player and Streaming

Use the HTML5 video element.

Player features:

-   Play and pause.
-   Seek and progress bar.
-   Volume control.
-   Fullscreen.
-   Duration display.
-   Playback speed.
-   Previous and next media.
-   Keyboard shortcuts.
-   Buffering and transfer status.

### Streaming architecture

ADB is not a directly mountable Windows filesystem and does not
inherently provide a random-access HTTP media stream.

Implement a safe bridge:

1.  Read media metadata through ADB.
2.  When a video is opened, transfer it to a temporary PC cache when
    necessary.
3.  Serve the cached file through Flask.
4.  Implement correct HTTP Range Requests against the cached file so
    browser seeking works.
5.  Clean temporary files according to cache policy.

If a reliable partial-read method is not available, use a complete
temporary transfer and state this honestly in the UI. Do not claim true
direct streaming if the entire file is transferred first.

## 9. Automatic Synchronization

Implement:

-   Configurable periodic scan; default 10 seconds.
-   Manual "Sync Now" action.
-   Detect newly discovered files.
-   Detect changed files using available metadata.
-   Detect files no longer present.
-   Update the UI without a full page reload.
-   Do not download all media during metadata synchronization.
-   Avoid overlapping scans.
-   Stop or safely cancel operations when the device disconnects.
-   Resume synchronization after reconnection.
-   Display last sync time and current sync status.

A periodic directory scan is acceptable for the initial implementation.
Use more efficient change detection only if it is supported reliably by
the device.

## 10. Download Manager and File Management

The application must be a real downloader, not only a viewer.

### 10.1 Single-file downloads

Support downloading:

-   One photo.
-   One video.
-   One document.
-   Any supported media file.

Requirements:

-   Download the original file.
-   Preserve the original filename and extension.
-   Let the user select the Windows destination folder.
-   Do not compress, transcode, or reduce quality.
-   Never delete or move the Android source file.

### 10.2 Bulk downloads

Support:

-   Multi-select files.
-   Download selected files.
-   Download all indexed media.
-   Download an entire Telegram folder.
-   Download by category: photos, videos, or documents.
-   Download by date when reliable metadata is available.
-   Preserve the source folder structure when requested.

Show a confirmation with file count, estimated total size when
available, and destination before starting large bulk downloads.

### 10.3 Download queue

Implement:

-   Queue management.
-   Per-file progress.
-   Overall progress.
-   Transfer speed.
-   Estimated remaining time when measurable.
-   Pause where technically supported.
-   Resume where technically supported.
-   Cancel.
-   Retry failed downloads.
-   Download history.
-   Clear completed history without deleting downloaded files.

Do not present pause or resume as supported if the underlying ADB
transfer cannot safely provide it. In that case, implement a safe
restart from a temporary file and explain the limitation.

### 10.4 Automatic downloads

-   Default setting must be OFF.
-   When enabled, newly discovered files may be added to the download
    queue.
-   Allow category selection.
-   Allow destination folder selection.
-   Allow maximum file-size limits.
-   Avoid duplicate downloads.
-   Make the behavior visible and configurable.

### 10.5 Download integrity

-   Download into a temporary `.part` file.
-   Rename to the final filename only after successful transfer and
    validation.
-   Compare source and destination size when source size is available.
-   Verify SHA-256 when feasible and when the source can be read
    consistently.
-   Handle duplicate filenames without silently overwriting existing
    files.
-   If the source changes during transfer, mark the download as needing
    verification.
-   Never mark a failed or incomplete transfer as completed.

### 10.6 Local file manager

Show files downloaded to the PC and provide:

-   Open file.
-   Open containing folder in Windows Explorer.
-   Delete local downloaded file with confirmation.
-   Move local downloaded file.
-   Show file size and local path.
-   Distinguish permanent downloads from temporary cache.

Deleting a local download or cache file must never affect the Android
source.

## 11. User Interface and UX

Create a polished, modern dark dashboard inspired by Plex, Jellyfin,
Google Photos, and Windows Media Library.

### Sidebar

-   Dashboard
-   All Media
-   Photos
-   Videos
-   Documents
-   Telegram Folders
-   Downloads
-   Connection Manager
-   Cache Manager
-   Settings

### Main gallery

-   Device connection indicator.
-   Search bar.
-   Category filters.
-   Sorting controls.
-   Responsive thumbnail grid.
-   Lazy loading or pagination.
-   Multi-select checkboxes.
-   Per-item Preview, Download, and More Options actions.

### Dashboard

Display:

-   Total photos.
-   Total videos.
-   Total documents.
-   Total indexed size, if known.
-   Total folders.
-   Device connection status.
-   Last synchronization.
-   Active download count.

### Download Manager screen

Organize jobs into:

-   Active Downloads
-   Queued Downloads
-   Completed Downloads
-   Failed Downloads
-   Download History

Each job should display:

-   Filename.
-   File size.
-   Progress.
-   Transfer speed.
-   ETA when measurable.
-   Status.
-   Pause/resume/cancel/retry actions as supported.

### UI quality

Include:

-   Responsive layout.
-   Loading skeletons.
-   Empty states.
-   Error states.
-   Toast notifications.
-   Confirmation dialogs.
-   Accessible controls.
-   Keyboard shortcuts.
-   Clear connection and transfer indicators.

## 12. REST API

Implement and document endpoints. Adapt response schemas consistently.

### Device

-   `GET /api/device/status`
-   `GET /api/device/list`
-   `POST /api/device/connect`
-   `POST /api/device/pair`
-   `POST /api/device/disconnect`
-   `POST /api/device/reconnect`

### Media

-   `GET /api/media`
-   `GET /api/media/folders`
-   `GET /api/media/thumbnail/<id>`
-   `GET /api/media/stream/<id>`
-   `GET /api/media/info/<id>`

### Synchronization

-   `POST /api/sync`
-   `GET /api/sync/status`

### Downloads

-   `POST /api/download`
-   `POST /api/download/bulk`
-   `GET /api/download/queue`
-   `GET /api/download/progress/<id>`
-   `POST /api/download/pause/<id>`
-   `POST /api/download/resume/<id>`
-   `POST /api/download/cancel/<id>`
-   `POST /api/download/retry/<id>`
-   `GET /api/download/history`
-   `GET /api/download/settings`
-   `PUT /api/download/settings`

### Cache

-   `GET /api/cache/info`
-   `DELETE /api/cache`

### Settings

-   `GET /api/settings`
-   `PUT /api/settings`

Use consistent JSON responses, validation, appropriate HTTP status
codes, and useful error messages. Do not expose arbitrary command
execution through API endpoints.

## 13. Security and Reliability

-   Bind to `127.0.0.1` by default.
-   Do not expose the server to the internet by default.
-   Treat Wireless ADB as privileged access and use only on trusted
    networks.
-   Do not persist pairing codes.
-   Restrict file access to the configured Telegram root and approved
    local download/cache directories.
-   Prevent path traversal.
-   Use subprocess argument lists; avoid shell command construction from
    user input.
-   Apply timeouts to ADB and FFmpeg operations.
-   Limit concurrent transfers and thumbnail jobs.
-   Use safe temporary filenames.
-   Handle device disconnection and process termination gracefully.
-   Never modify or delete Android source files.
-   Do not expose arbitrary local PC paths to unauthenticated frontend
    requests.

## 14. Performance

-   Use pagination and lazy loading.
-   Keep metadata in SQLite.
-   Generate thumbnails in background workers.
-   Cache thumbnails.
-   Transfer media only when needed for preview, playback, or download.
-   Avoid repeated scans and duplicate jobs.
-   Limit concurrent ADB operations.
-   Provide configurable cache limits and cleanup.
-   Ensure large files do not cause excessive memory use.

## 15. Project Structure

Create this structure:

``` text
TelegramMediaLibrary/
├── app.py
├── config.py
├── requirements.txt
├── README.md
├── start.bat
├── stop.bat
├── backend/
│   ├── adb_manager.py
│   ├── device_manager.py
│   ├── wireless_manager.py
│   ├── media_scanner.py
│   ├── thumbnail.py
│   ├── streaming.py
│   ├── cache_manager.py
│   ├── sync_manager.py
│   ├── download_manager.py
│   └── database.py
├── templates/
│   └── index.html
├── static/
│   ├── css/
│   │   └── style.css
│   ├── js/
│   │   ├── app.js
│   │   ├── gallery.js
│   │   ├── player.js
│   │   ├── connection.js
│   │   └── downloads.js
│   └── assets/
├── cache/
│   ├── thumbnails/
│   └── media/
└── tests/
```

You may adjust the structure if there is a clear technical reason. Keep
modules maintainable and responsibilities separated.

## 16. Testing

Add automated tests for:

-   ADB device detection.
-   USB connection and disconnection.
-   Wireless pairing and connection.
-   Reconnection behavior.
-   Unauthorized and offline states.
-   Telegram folder access.
-   Missing and empty folders.
-   Nested directories.
-   Large media files.
-   Thumbnail generation.
-   Photo viewing.
-   Video playback and seeking.
-   HTTP Range behavior.
-   Download integrity.
-   Duplicate filenames.
-   Failed and interrupted downloads.
-   Download queue state.
-   Cache cleanup.
-   Auto synchronization.
-   Path traversal protection.

Use mocked ADB responses for unit tests where physical hardware is not
available. Clearly identify tests that require a real Android device.

## 17. Development Phases

Implement in this order:

1.  Environment setup and ADB access validation.
2.  USB ADB connection manager.
3.  Wireless ADB pairing and connection.
4.  Auto reconnect and connection selection.
5.  Media scanner and SQLite indexing.
6.  Thumbnail generation.
7.  Gallery frontend.
8.  Photo viewer.
9.  Video player and HTTP Range support.
10. Download manager and bulk downloads.
11. Automatic synchronization.
12. Cache manager and local file manager.
13. Testing, bug fixing, and documentation.

At the end of every phase:

-   Run relevant tests.
-   Fix errors before proceeding.
-   Verify previous features still work.
-   Update README with actual setup and behavior.
-   Do not claim a feature is complete unless it has been implemented
    and tested.

## 18. Final Deliverables

Provide:

1.  Complete source code.
2.  `requirements.txt`.
3.  Complete `README.md`.
4.  Windows setup instructions.
5.  USB ADB instructions.
6.  Wireless ADB instructions.
7.  Troubleshooting guide.
8.  Automated tests.
9.  `start.bat`.
10. `stop.bat`.

The user should be able to start the application by double-clicking
`start.bat`.

Default local URL:

``` text
http://localhost:8080
```

## 19. Acceptance Criteria

The project is complete only when:

-   The Android device can be accessed without root, subject to actual
    device permissions.
-   USB ADB works.
-   Wireless ADB works when supported and paired.
-   Reconnection works after temporary disconnection.
-   Telegram folders can be indexed.
-   Photos and videos appear as thumbnails.
-   Photos can be opened at full resolution.
-   Videos can be played and seeked.
-   Individual files can be downloaded.
-   Multiple files and entire folders can be downloaded.
-   Download progress and failures are visible.
-   Downloaded files retain original content and filename where
    possible.
-   Automatic synchronization works.
-   Cache can be managed independently of permanent downloads.
-   Android source files remain unchanged.
-   The app runs on Windows 10/11.

## 20. Instructions to the AI Coding Agent

Act as a Senior Python Developer, Backend Engineer, and UI/UX Engineer.

Build a real, working application---not a static UI prototype and not
pseudocode.

Work directly in the project directory when filesystem and terminal
tools are available.

Start by inspecting the development environment and validating ADB
access to the exact Telegram source directory. If access is denied, stop
and explain the observed limitation. Do not silently substitute another
source directory or claim success.

Implement the project phase by phase. Do not generate an untested large
codebase in one step. Run tests, inspect errors, and fix regressions
after each phase.

Do not invent successful test results. Clearly distinguish implemented,
tested, partially supported, and unavailable features.

Prioritize safe read-only access to Android media. All download and
cache operations must preserve the original files on the phone.
