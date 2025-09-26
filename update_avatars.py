import os
import subprocess
import time
import pyautogui
from pathlib import Path

# ----------------------------
# CONFIGURATION
# ----------------------------

VRCA_DIR = Path(r"D:\my-asset-site\assets\lc\vrca")
AVATAR_OUTPUT_DIR = Path(r"D:\my-asset-site\avatars")
ASSET_VIEWER = r"C:\Users\killm\OneDrive\Documents\ARC\Viewer\AssetViewer.exe"
MAIN_HTML = Path(r"D:\my-asset-site\main.html")
DELAY_RENDER = 6  # seconds to wait for VRCA to render

# Make sure output folder exists
AVATAR_OUTPUT_DIR.mkdir(exist_ok=True)

# ----------------------------
# FUNCTIONS
# ----------------------------

def capture_preview(vrca_path):
    """
    Opens VRCA in Asset Viewer, waits, takes screenshot, saves as PNG with VRCA name.
    """
    print(f"Opening {vrca_path.name} in Asset Viewer...")
    process = subprocess.Popen([str(ASSET_VIEWER), str(vrca_path)])
    time.sleep(DELAY_RENDER)  # wait for avatar to render

    # Capture the screen (entire screen)
    screenshot_name = AVATAR_OUTPUT_DIR / f"{vrca_path.stem}.png"
    screenshot = pyautogui.screenshot()
    screenshot.save(screenshot_name)
    print(f"Captured screenshot: {screenshot_name}")

    # Close Asset Viewer process
    process.terminate()
    time.sleep(1)
    return screenshot_name

def generate_cards():
    """
    Loops through all VRCA files, captures previews, and returns HTML cards.
    """
    cards_html = ""
    vrca_files = sorted(VRCA_DIR.glob("*.vrca"))

    for vrca_file in vrca_files:
        png_file = capture_preview(vrca_file)
        asset_name = vrca_file.stem
        # Use relative paths for HTML
        png_rel = os.path.relpath(png_file, MAIN_HTML.parent).replace("\\", "/")
        vrca_rel = os.path.relpath(vrca_file, MAIN_HTML.parent).replace("\\", "/")

        card = f"""
        <div class="asset-card">
          <img src="{png_rel}" alt="{asset_name}">
          <button class="download-btn" data-asset="{vrca_rel}">Download</button>
        </div>
        """
        cards_html += card
    return cards_html

def update_main_html(cards_html):
    """
    Updates main.html by replacing avatar grid content while keeping the rest intact.
    """
    with open(MAIN_HTML, "r", encoding="utf-8") as f:
        html = f.read()

    start_marker = "<div class=\"asset-grid\">"
    end_marker = "</div>"  # matches the closing div of the asset grid

    # Split existing content
    before = html.split(start_marker)[0] + start_marker
    after = html.split(end_marker)[1]  # everything after the first closing div

    # Write updated HTML
    with open(MAIN_HTML, "w", encoding="utf-8") as f:
        f.write(before + cards_html + after)

    print("main.html has been updated with new avatars!")

# ----------------------------
# MAIN SCRIPT
# ----------------------------

def main():
    print("Starting VRCA processing...")
    cards_html = generate_cards()
    update_main_html(cards_html)
    print("All VRCA files processed successfully.")

if __name__ == "__main__":
    main()
