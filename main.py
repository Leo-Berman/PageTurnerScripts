#!/usr/bin/env python3
import os
import evdev
import keyboard
import subprocess
import blessed

def get_device_by_name(target_name):
    devices = [evdev.InputDevice(path) for path in evdev.list_devices()]
    for device in devices:
        if device.name == target_name:
            return device
    return None

def open_pdf(pdf_path):
    import time
    output_file = open('xournalpp_output.log', 'w')
    result = subprocess.Popen(
        ['sudo','-u', 'betty', 'xournalpp', pdf_path],
        stdout=output_file,
        stderr=subprocess.STDOUT
    )
    time.sleep(3)
    keyboard.press_and_release('f5')
    time.sleep(.5)
    keyboard.press_and_release('tab')
    time.sleep(.5)
    keyboard.press_and_release('pgDown')
    time.sleep(.5)
    keyboard.press_and_release('pgUp')
    time.sleep(.5)
    return result

def prompt_user_for_pdf_selection(directory, device):
    base_directory = directory
    term = blessed.Terminal()
    pdfs = [f for f in os.listdir(directory)]
    selected = 0

    def draw_menu():
        print(term.move_yx(0, 0) + term.clear + term.normal)
        print(term.bold('Select a PDF to open:'))
        for i, pdf in enumerate(pdfs):
            if i == selected:
                print(term.reverse(pdf))
            else:
                print(pdf)

    with term.fullscreen(), term.cbreak(), term.hidden_cursor():
        draw_menu()
        while True:
            event = device.read_one()
            key = term.inkey(timeout=0.05)
            # Controller navigation
            if event:
                if event.code == 309 and event.type == 1 and event.value == 1:
                    keyboard.press_and_release('left')
                elif event.code == 308 and event.type == 1 and event.value == 1:
                    keyboard.press_and_release('right')
                elif event.code == 306 and event.type == 1 and event.value == 1:
                    directory = base_directory
                    pdfs = [f for f in os.listdir(directory)]
                elif event.code == 1 and event.type == 3 and event.value == 0:
                    selected = (selected - 1) % len(pdfs)
                    draw_menu()
                elif event.code == 1 and event.type == 3 and event.value == 255:
                    selected = (selected + 1) % len(pdfs)
                    draw_menu()
                elif event.code == 305 and event.type == 1 and event.value == 1:
                    pdf_path = os.path.join(directory, pdfs[selected])
                    if pdf_path.endswith('.pdf'):
                        pdf = open_pdf(pdf_path)
                        print(term.normal + term.clear + term.move_yx(0, 0))
                        prompt_user_for_pdf_selection(base_directory, device)
                        for event in device.read_loop():
                            match event:
                                case evdev.InputEvent(code=309, type=1, value=1): # right bumper
                                    keyboard.press_and_release('left')
                                case evdev.InputEvent(code=308, type=1, value=1): # left bumper
                                    keyboard.press_and_release('right')
                                case evdev.InputEvent(code=306, type=1, value=1): # b
                                    pdf.terminate()
                    else:
                        directory = pdf_path
                        pdfs = [f for f in os.listdir(directory)]
                        draw_menu()
            # Keyboard navigation
            if key:
                if key.name == 'KEY_LEFT':
                    selected = (selected - 1) % len(pdfs)
                    draw_menu()
                elif key.name == 'KEY_RIGHT':
                    selected = (selected + 1) % len(pdfs)
                    draw_menu()
                elif key.name == 'KEY_ENTER' or key == '\n':
                    pdf_path = os.path.join(directory, pdfs[selected])
                    if pdf_path.endswith('.pdf'):
                        pdf = open_pdf(pdf_path)
                        print(term.normal + term.clear + term.move_yx(0, 0))
                        prompt_user_for_pdf_selection(base_directory, device)
                        for event in device.read_loop():
                            match event:
                                case evdev.InputEvent(code=309, type=1, value=1): # right bumper
                                    keyboard.press_and_release('left')
                                case evdev.InputEvent(code=308, type=1, value=1): # left bumper
                                    keyboard.press_and_release('right')
                                case evdev.InputEvent(code=306, type=1, value=1): # b
                                    pdf.terminate()
                    else:
                        directory = pdf_path
                        pdfs = [f for f in os.listdir(directory)]
                        draw_menu()

def main():

    directory = "/home/betty/SheetMusic/"
    device = get_device_by_name('Controller')

    prompt_user_for_pdf_selection(directory, device)

if __name__ == "__main__":
    main()

#Mappings for the controller
'''def monitor_device(device): 
    for event in device.read_loop():
        match event:
            case evdev.InputEvent(code=305, type=1, value=1): # a
                print("a")
                pass
            case evdev.InputEvent(code=307, type=1, value=1): # y
                print("y")
                pass
            case evdev.InputEvent(code=306, type=1, value=1): # b
                print("b")
                pass
            case evdev.InputEvent(code=304, type=1, value=1): # x
                print("x")
                pass
            case evdev.InputEvent(code=0, type=3, value=255): # right 
                print("right")
                pass
            case evdev.InputEvent(code=0, type=3, value=0): # left
                print("left")
                pass
            case evdev.InputEvent(code=1, type=3, value=0): # up
                print("up")
                keyboard.press_and_release('up')
                pass
            case evdev.InputEvent(code=1, type=3, value=255): # down
                print("down")
                keyboard.press_and_release('down')
                pass
            case evdev.InputEvent(code=313, type=1, value=1): # start
                print("start")
                pass
            case evdev.InputEvent(code=309, type=1, value=1): # right bumper
                print("right bumper")
                keyboard.press_and_release('right')
                pass
            case evdev.InputEvent(code=308, type=1, value=1): # left bumper
                print("left bumper")
                keyboard.press_and_release('left')
                pass'''