import pyautogui
import time
import os
from datetime import datetime

def take_screenshot():
    # Create screenshots directory if it doesn't exist
    if not os.path.exists('screenshots'):
        os.makedirs('screenshots')
    
    # Generate timestamp for filename
    timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
    filename = f'screenshots/screenshot_{timestamp}.png'
    
    # Take and save screenshot
    screenshot = pyautogui.screenshot()
    screenshot.save(filename)
    print(f'Screenshot saved as {filename}')

def main():
    print('Starting screenshot capture. Press Ctrl+C to stop.')
    try:
        while True:
            take_screenshot()
            time.sleep(10)  # Wait for 10 seconds
    except KeyboardInterrupt:
        print('\nScreenshot capture stopped.')

if __name__ == '__main__':
    main()
