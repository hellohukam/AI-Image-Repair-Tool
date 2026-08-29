# 🛠️ AI Image Forensic Repair Tool

> **Desktop Image Repair Utility for Windows**  
> Resolves corrupted, truncated, and malformed AI-generated images (Midjourney, Stable Diffusion, DALL-E, ComfyUI) that fail to import into Adobe Illustrator, Photoshop, or InDesign with the *"File format cannot be placed"* error.

[![Platform](https://img.shields.io/badge/platform-Windows%20x64-blue.svg)](https://github.com)
[![Engine](https://img.shields.io/badge/Engine-Pillow%20Forensic%20Reconstruction-orange.svg)](https://github.com)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)

---

## 🌟 The Problem & The Solution

When AI generators produce images, they often leave malformed EXIF metadata headers, missing `IEND`/`EOI` markers, or unindexed color channels. While standard web browsers can render these images, vector editors like **Adobe Illustrator** strictly reject them with:

> `Error: The file format cannot be placed.` or `The file is damaged and could not be opened.`

**AI Image Repair Tool** performs a deep, loss-free pixel buffer reconstruction, stripping corrupt header markers, normalizing color profiles, and rebuilding pristine container headers so they import seamlessly into all design software.

---

## ✨ Key Features

- **🔧 Forensic Header Reconstruction**: Rebuilds missing EOF / IEND markers and standardizes container structures.
- **🎨 Color Space Normalization**: Automatically converts CMYK/palette anomalies into standard sRGB / RGBA color spaces.
- **📁 Recursive Batch Processing**: Process nested subfolders containing hundreds of images in seconds.
- **🛡️ Multi-Tier Safety Options**:
  - **Export Mode**: Safely outputs cleaned images to a `Repaired_HQ` subfolder without altering originals.
  - **In-Place Mode**: Overwrites files with the same filename while creating an automated timestamped backup.
- **🖼️ Multi-Format Support**: `.jpg`, `.jpeg`, `.png`, `.webp`, `.bmp`, and `.tiff`.

---

## 🖥️ System Requirements

- **Operating System**: Windows 10 or Windows 11 (64-bit)
- **RAM**: 2 GB+
- **Dependencies**: None (Standalone binary)

---

## 🚀 Step-by-Step "How to Use" Guide

### 1. Download & Installation
1. Go to the [Releases](https://github.com/hellohukam/AI-Image-Repair-Tool/releases) page.
2. Download `ImageRepairTool.exe`.
3. Run `ImageRepairTool.exe` directly (no installer required).

---

### 2. Operating the Application

```
+-------------------------------------------------------------------------------+
|  🛠️ AI Image Forensic Repair Tool                                             |
+-------------------------------------------------------------------------------+
|  1. Select Target Images:                                                     |
|     (•) 📁 Entire Folder (Batch Recursive)   ( ) 📄 Single Image File         |
|     Path: [ C:/Users/Pictures/AI_Outputs                           ] [Browse] |
+-------------------------------------------------------------------------------+
|  2. Repair Strategy & Safety:                                                 |
|     (•) 📦 Export to 'Repaired_HQ' Subfolder (Safe & Recommended)             |
|     ( ) ⚡ In-Place Overwrite (Same filenames & location)                      |
|     [X] 🛡️ Create timestamped safety backup of originals before in-place repair |
+-------------------------------------------------------------------------------+
|  [                   ✨ START FORENSIC IMAGE REPAIR ✨                        ] |
+-------------------------------------------------------------------------------+
```

#### Step 1: Select Images
- Click **Browse...** and choose either an entire directory or a specific image.

#### Step 2: Choose Strategy
- **Export to `Repaired_HQ`**: Recommended for testing without modifying original files.
- **In-Place Overwrite**: Recommended for batch asset libraries when keeping folder hierarchies.

#### Step 3: Start Repair
- Click **✨ START FORENSIC IMAGE REPAIR ✨**.
- Import the cleaned files directly into Adobe Illustrator or Photoshop!

---

## 🛠️ Developer Setup & Compilation

### Running from Source
```powershell
pip install -r requirements.txt
python src/main.py
```

### Compiling Standalone Executable (.exe)
```powershell
pyinstaller ImageRepairTool.spec --clean --noconfirm
```
The resulting executable will be created at `dist/ImageRepairTool.exe`.

---

## 📜 License

This project is licensed under the MIT License.
